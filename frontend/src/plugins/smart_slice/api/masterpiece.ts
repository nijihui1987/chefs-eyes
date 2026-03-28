import api from '@/api/auth/token'
import type {
  SmartSliceTask,
  CreateTaskRequest,
  ConfirmStepData,
  BackgroundImage,
  RecognizeResult
} from '../types'

// ========== 识别相关 ==========

// 识别响应
export interface RecognizeResponse {
  status: 'success' | 'error'
  task_id?: string
  data?: RecognizeResult
  error_code?: 'VIOLATION_IMAGE' | 'NON_DISH_IMAGE' | 'MULTIPLE_DISHES' | 'UNSUPPORTED_IMAGE_FORMAT' | 'disabled'
  error_message?: string
  disable_until?: string
}

// 识别图片（第一步）
export async function recognizeImage(imageUrl: string): Promise<RecognizeResponse> {
  const res = await api.post<RecognizeResponse>('/masterpiece/recognize', {
    image_url: imageUrl
  })
  return res.data
}

// ========== 任务相关 ==========

// 创建任务响应
export interface CreateTaskResponse {
  task_id: string
  status: string
  backgrounds: BackgroundImage[]
  created_at: string
}

// 创建任务（提交识别结果）
export async function createSmartSliceTask(data: CreateTaskRequest): Promise<CreateTaskResponse> {
  const res = await api.post<CreateTaskResponse>('/masterpiece/tasks', data)
  return res.data
}

// 更新任务请求
export interface UpdateTaskRequest {
  dish_name: string
  recognized_items?: string[]
}

// 更新任务响应
export interface UpdateTaskResponse {
  task_id: string
  status: string
  backgrounds: BackgroundImage[]
}

// 更新任务（修改识别结果后提交）
export async function updateSmartSliceTask(taskId: string, data: UpdateTaskRequest): Promise<UpdateTaskResponse> {
  const res = await api.put<UpdateTaskResponse>(`/masterpiece/tasks/${taskId}`, data)
  return res.data
}

// 获取任务详情
export async function getSmartSliceTask(taskId: string): Promise<SmartSliceTask> {
  const res = await api.get<SmartSliceTask>(`/masterpiece/tasks/${taskId}`)
  return res.data
}

// 获取任务列表
export async function getSmartSliceTasks(status?: string): Promise<any> {
  const params = status ? { status } : {}
  const res = await api.get('/masterpiece/tasks', { params })
  return res.data
}

// ========== 生成图片（第二步） ==========

// 触发生成请求
export interface GenerateImagesRequest {
  selected_background_indices: number[]
}

// 触发生成响应
export interface GenerateImagesResponse {
  task_id: string
  status: string
  message: string
  total_images: number
}

// 触发生成图片
export async function generateImages(
  taskId: string,
  data: GenerateImagesRequest
): Promise<GenerateImagesResponse> {
  const res = await api.post<GenerateImagesResponse>(
    `/masterpiece/tasks/${taskId}/generate`,
    data
  )
  return res.data
}

// ========== 消费确认（第三步） ==========

// 消费确认请求
export interface ConsumeRequest {
  selected_indices: number[]
}

// 消费确认响应
export interface ConsumeResponse {
  success: boolean
  task_id: string
  coin_cost: number
  balance: number
  selected_images: string[]
}

// 消费确认
export async function consumeTask(
  taskId: string,
  data: ConsumeRequest
): Promise<ConsumeResponse> {
  const res = await api.post<ConsumeResponse>(
    `/masterpiece/tasks/${taskId}/consume`,
    data
  )
  return res.data
}

// 确认步骤（选择背景后确认）
export async function confirmSmartSliceStep(
  taskId: string,
  data: ConfirmStepData
): Promise<any> {
  const res = await api.post(`/masterpiece/tasks/${taskId}/confirm`, data)
  return res.data
}

// 取消任务
export async function cancelSmartSliceTask(taskId: string): Promise<any> {
  const res = await api.delete(`/masterpiece/tasks/${taskId}`)
  return res.data
}

// ========== 配置相关 ==========

// 获取配置
export async function getSmartSliceConfig(): Promise<any> {
  const res = await api.get('/masterpiece/config')
  return res.data
}

// 更新配置
export async function updateSmartSliceConfig(data: any): Promise<any> {
  const res = await api.put('/masterpiece/config', data)
  return res.data
}
