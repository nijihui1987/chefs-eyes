import axios from 'axios'
import { useUserStore } from '@/stores/user'

const api = axios.create({
  baseURL: '/api/core',
  timeout: 60000,
  maxRedirects: 0,
  withCredentials: true  // 允许发送 Cookie
})

// 请求拦截器 - 添加 token 和修复路径
api.interceptors.request.use(
  config => {
    // 从 Cookie 读取 access_token（httpOnly Cookie 由后端自动管理）
    const tokenMatch = document.cookie.match(/access_token=([^;]+)/)
    const token = tokenMatch ? tokenMatch[1] : ''
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    // 修复：FastAPI 对 /users 和 /vips 会重定向到带斜杠版本
    // 直接在请求时添加斜杠避免 307 重定向丢失 Authorization 头
    if (config.url === '/users' || config.url === '/vips') {
      config.url += '/'
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器 - 处理 307 重定向和 401
api.interceptors.response.use(
  response => response,
  async error => {
    const originalRequest = error.config

    // 处理 307/308 重定向，手动跟随并保留认证头
    if (error.response?.status === 307 || error.response?.status === 308) {
      const redirectUrl = error.response.headers.location
      if (redirectUrl && !originalRequest._retry) {
        originalRequest._retry = true
        originalRequest.url = redirectUrl
        originalRequest.baseURL = ''
        return api(originalRequest)
      }
    }

    if (error.response?.status === 401) {
      // 清除 Pinia store 中的用户信息（Cookie 由后端自动清除）
      const userStore = useUserStore()
      userStore.token = ''
      userStore.userInfo = null
      // 如果当前不在登录/注册页，跳转到登录页
      if (!window.location.pathname.includes('/login') && !window.location.pathname.includes('/register')) {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export default api

// 类型导出
export type { UserRole } from './types'
