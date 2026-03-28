/**
 * Pagination types
 */

/**
 * Pagination request parameters
 */
export interface PaginationParams {
  page?: number
  page_size?: number
}

/**
 * Pagination metadata
 */
export interface PaginationMeta {
  total: number
  page: number
  page_size: number
  total_pages?: number
}

/**
 * Sort parameters
 */
export interface SortParams {
  sort_by?: string
  order?: 'asc' | 'desc'
}