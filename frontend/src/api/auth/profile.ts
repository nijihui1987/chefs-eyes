import api from './token'
import type { User } from './types'

/**
 * 获取当前用户信息
 */
export async function getUserInfo(): Promise<User> {
  const res = await api.get<User>('/users/me')
  return res.data
}
