/**
 * Auth related types
 */

/**
 * User roles
 */
export type UserRole = 'admin' | 'user'

/**
 * User entity
 */
export interface User {
  id: number
  username: string
  email?: string
  phone?: string
  role: UserRole
  avatar?: string
  company_name?: string
  is_active: boolean
  created_at: string
  updated_at: string
  anonymous_name?: string  // Display name
  real_name?: string  // Real name
  position?: string  // Position
}

/**
 * Login request
 */
export interface LoginRequest {
  username: string
  password: string
}

/**
 * Login response
 */
export interface LoginResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

/**
 * Token refresh response
 */
export interface RefreshTokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

/**
 * Role names mapping
 */
export const RoleNames: Record<UserRole, string> = {
  admin: '管理员',
  user: '用户'
}