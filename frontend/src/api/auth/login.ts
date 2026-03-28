import api from './token'
import type { LoginRequest, LoginResponse } from './types'

export interface RegisterRequest extends LoginRequest {
  phone?: string
}

/**
 * 用户登录
 */
export async function login(data: LoginRequest): Promise<LoginResponse> {
  const res = await api.post<LoginResponse>('/auth/login', data)
  return res.data
}

/**
 * 用户注册
 */
export async function register(data: RegisterRequest): Promise<LoginResponse> {
  const res = await api.post<LoginResponse>('/auth/register', data)
  return res.data
}

/**
 * 刷新 Token
 */
export async function refreshToken(refresh_token: string): Promise<LoginResponse> {
  const res = await api.post<LoginResponse>('/auth/refresh', { refresh_token })
  return res.data
}

/**
 * 用户登出
 */
export async function logout(): Promise<void> {
  await api.post('/auth/logout')
}
