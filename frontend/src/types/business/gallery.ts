/**
 * Gallery related types
 */

/**
 * Image type enum
 */
export type ImageType = 'original' | 'generated'

/**
 * Image item
 */
export interface ImageItem {
  id: string
  url: string
  type: ImageType
  task_id: string
  dish_name: string
  deleted: boolean
  created_at: string
  // Extension fields
  source_feature?: string
  tags?: string[]
  metadata?: Record<string, any>
}

/**
 * Gallery response structure
 */
export interface GalleryResponse {
  original_images: ImageItem[]
  generated_images: ImageItem[]
}

/**
 * Delete image response
 */
export interface DeleteImageResponse {
  success: boolean
  message: string
}