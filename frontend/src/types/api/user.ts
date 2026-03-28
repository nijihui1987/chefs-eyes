/**
 * User related types
 */

/**
 * User profile update request
 */
export interface ProfileUpdateRequest {
  email?: string
  phone?: string
  avatar?: string
  company_name?: string
  anonymous_name?: string
  real_name?: string
  position?: string
}

/**
 * User profile response
 */
export interface ProfileResponse {
  id: number
  username: string
  email?: string
  phone?: string
  role: string
  avatar?: string
  company_name?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

/**
 * User list item (for admin)
 */
export interface UserListItem {
  id: number
  username: string
  email?: string
  phone?: string
  role: string
  avatar?: string
  company_name?: string
  is_active: boolean
  created_at: string
}