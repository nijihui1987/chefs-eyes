// 智能成片任务状态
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

// 任务步骤
export type TaskStep = 'upload' | 'recognizing' | 'matching' | 'selecting' | 'generating' | 'consuming' | 'done'

// 生成图片项
export interface GeneratedImageItem {
  index: number
  url: string | null
  status: 'success' | 'failed' | 'pending'
  error?: string
}

// 生成进度
export interface GenerationProgress {
  current: number
  total: number
  message: string
}

// 背景图
export interface BackgroundImage {
  id: string
  url: string
  name?: string
  score?: number
}

// 识别结果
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

// 智能成片任务
export interface SmartSliceTask {
  id: string
  image_url: string
  dish_name: string
  status: SmartSliceTaskStatus
  step?: TaskStep
  recognized_items: string[]
  recognized_data?: RecognizeResult
  generated_images: GeneratedImageItem[]
  generated_images_detail?: GeneratedImageItem[]
  selected_images: string[]
  hd_images: string[]
  backgrounds?: BackgroundImage[]
  generation_progress?: GenerationProgress
  success_count?: number
  failed_count?: number
  created_at: string
  completed_at?: string
  error_message?: string
}

// 创建任务请求
export interface CreateTaskRequest {
  image_url: string
  dish_name: string
  recognized_items?: string[]
}

// 确认步骤数据
export interface ConfirmStepData {
  selected_background_indices?: number[]
  selected_image_indices?: number[]
}
