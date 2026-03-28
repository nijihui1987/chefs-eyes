/**
 * Unified API response types
 */

/**
 * Standard API response wrapper
 */
export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
}

/**
 * Paginated response structure
 */
export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

/**
 * Simple success response
 */
export interface SuccessResponse {
  success: boolean
  message?: string
}

/**
 * Error response structure
 */
export interface ErrorResponse {
  code: number
  message: string
  detail?: string
}