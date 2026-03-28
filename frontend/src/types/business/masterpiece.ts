/**
 * SmartSlice task related types
 */

/**
 * SmartSlice task status
 */
export type SmartSliceTaskStatus =
  | 'pending'
  | 'recognizing'
  | 'matching'
  | 'generating'
  | 'pending_select'
  | 'pending_consume'
  | 'enhancing'
  | 'pending_audit'
  | 'done'
  | 'failed'

/**
 * Rate limit status
 */
export interface RateLimitStatus {
  is_blocked: boolean
  remaining_seconds: number
  window_seconds: number
  max_attempts: number
  block_seconds: number
}

/**
 * Generated image item
 */
export interface GeneratedImageItem {
  index: number
  url: string | null
  status: 'success' | 'failed' | 'pending'
  error?: string
}

/**
 * Generation progress
 */
export interface GenerationProgress {
  current: number
  total: number
  message: string
}

/**
 * Background image
 */
export interface BackgroundImage {
  id: string
  url: string
  name?: string
  score?: number
}

/**
 * SmartSlice task
 */
export interface SmartSliceTask {
  id: string
  image_url: string
  dish_name: string
  status: SmartSliceTaskStatus
  recognized_items: string[]
  recognized_data?: any
  generated_images: GeneratedImageItem[]
  generated_images_detail?: GeneratedImageItem[]  // Detailed status from backend
  selected_images: string[]
  hd_images: string[]
  backgrounds?: BackgroundImage[]  // Matched background images
  generation_progress?: GenerationProgress
  success_count?: number
  failed_count?: number
  created_at: string
  completed_at?: string
  error_message?: string
}

/**
 * Recognition result
 */
export interface RecognizeResult {
  dish_name: string
  business_type: string
  cuisine_type: string
  main_ingredients: string[]
  cooking_method: string
  description: string
  photo_tips: string
  search_text: string
}

/**
 * Recognition response
 */
export interface RecognizeResponse {
  status: 'success' | 'error'
  task_id?: string
  data?: RecognizeResult
  error_code?: 'VIOLATION_IMAGE' | 'NON_DISH_IMAGE' | 'MULTIPLE_DISHES' | 'UNSUPPORTED_IMAGE_FORMAT' | 'disabled'
  error_message?: string
  disable_until?: string
}

/**
 * Create task request
 */
export interface CreateTaskRequest {
  image_url: string
  dish_name: string
  recognized_items?: string[]
}

/**
 * Create task response
 */
export interface CreateTaskResponse {
  task_id: string
  status: SmartSliceTaskStatus
  backgrounds: BackgroundImage[]
  created_at: string
}

/**
 * Update task request
 */
export interface UpdateTaskRequest {
  dish_name: string
  recognized_items?: string[]
}

/**
 * Update task response
 */
export interface UpdateTaskResponse {
  task_id: string
  status: SmartSliceTaskStatus
  backgrounds: BackgroundImage[]
}

/**
 * Generate images request
 */
export interface GenerateImagesRequest {
  selected_background_indices: number[]
}

/**
 * Generate images response
 */
export interface GenerateImagesResponse {
  task_id: string
  status: string
  message: string
  total_images: number
}

/**
 * Consume request
 */
export interface ConsumeRequest {
  selected_indices: number[]
}

/**
 * Consume response
 */
export interface ConsumeResponse {
  success: boolean
  task_id: string
  coin_cost: number
  balance: number
  selected_images: string[]
}

/**
 * Task status text mapping
 */
export const TaskStatusText: Record<SmartSliceTaskStatus, string> = {
  pending: '等待中',
  recognizing: '识别中',
  matching: '匹配风格',
  generating: '生成中',
  pending_select: '待选择',
  pending_consume: '待确认',
  enhancing: '优化中',
  pending_audit: '待审核',
  done: '已完成',
  failed: '失败'
}

/**
 * Task status CSS class mapping
 */
export const TaskStatusClass: Record<SmartSliceTaskStatus, string> = {
  pending: 'status-pending',
  recognizing: 'status-processing',
  matching: 'status-processing',
  generating: 'status-processing',
  pending_select: 'status-pending',
  pending_consume: 'status-warning',
  enhancing: 'status-processing',
  pending_audit: 'status-warning',
  done: 'status-success',
  failed: 'status-error'
}