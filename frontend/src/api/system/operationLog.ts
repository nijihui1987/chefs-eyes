import api from '@/api/auth/token'

// 操作日志项
export interface OperationLogItem {
  id: number
  user_id: number
  action: string
  target: string
  description?: string
  created_at: string
}

// 操作日志列表响应
export interface OperationLogListResponse {
  logs: OperationLogItem[]
  total: number
  page: number
  page_size: number
}

// 获取操作日志列表
export async function getOperationLogs(params?: {
  user_id?: number
  action_type?: string
  start_date?: string
  end_date?: string
  page?: number
  page_size?: number
}): Promise<OperationLogListResponse> {
  const res = await api.get<OperationLogListResponse>('/system/operation-logs', { params })
  return res.data
}