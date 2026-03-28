import api from '@/api/auth/token'

export interface HealthResponse {
  status: 'ok' | 'error'
  timestamp: string
  version?: string
}

/**
 * 健康检查接口
 */
export async function healthCheck(): Promise<HealthResponse> {
  const res = await api.get<HealthResponse>('/health')
  return res.data
}
