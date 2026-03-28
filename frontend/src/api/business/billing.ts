import api from '@/api/auth/token'

// ==================== 类型定义 ====================

export interface Balance {
  balance: number
  user_id: number
}

export interface Transaction {
  id: string
  type: 'recharge' | 'transfer_in' | 'transfer_out' | 'consume'
  amount: number
  balance_after: number
  description: string
  created_at: string
}

export interface RechargeRequest {
  amount: number
}

export interface RechargeResponse {
  balance: number
  coins: number
  transaction_id: string
}

export interface TransferRequest {
  target_user_id: number
  amount: number
}

export interface TransferResponse {
  success: boolean
  balance: number
  transaction_id: string
}

export interface ConsumeRequest {
  amount: number
  description: string
  feature: string
}

export interface ConsumeResponse {
  success: boolean
  balance: number
  transaction_id: string
}

export interface BillingUser {
  id: number
  username: string
  role: string
  balance?: number
}

export interface TransactionRecordsResponse {
  records: Transaction[]
  total: number
  page: number
  page_size: number
}

export interface UserListResponse {
  users: BillingUser[]
  total: number
  page: number
  page_size: number
}

// ==================== 管理后台类型定义 ====================

export interface UserBalance {
  user_id: number
  username: string
  balance: number
  created_at: string
}

export interface UserBalanceListResponse {
  users: UserBalance[]
  total: number
  page: number
  page_size: number
}

export interface BalanceAdjustRequest {
  user_id: number
  amount: number
  type: 'add' | 'subtract'
  reason: string
}

export interface BalanceAdjustResponse {
  success: boolean
  new_balance: number
  transaction_id: string
}

export interface TransactionQueryParams {
  page?: number
  page_size?: number
  user_id?: number
  type?: string
  start_date?: string
  end_date?: string
}

// ==================== API 函数 ====================

/**
 * 获取当前用户积分余额
 */
export async function getBalance(): Promise<Balance | null> {
  try {
    const res = await api.get<Balance>('/billing/balance')
    return res.data
  } catch (error) {
    console.error('获取余额失败:', error)
    return null
  }
}

/**
 * 用户充值（模拟）
 * @param amount 充值金额（人民币，元）
 */
export async function recharge(amount: number): Promise<RechargeResponse | null> {
  try {
    const res = await api.post<RechargeResponse>('/billing/recharge', { amount })
    return res.data
  } catch (error) {
    console.error('充值失败:', error)
    throw error
  }
}

/**
 * 积分划拨（管理员/VIP）
 * @param targetUserId 目标用户 ID
 * @param amount 划拨积分数量
 */
export async function transfer(targetUserId: number, amount: number): Promise<TransferResponse | null> {
  try {
    const res = await api.post<TransferResponse>('/billing/transfer', {
      target_user_id: targetUserId,
      amount
    })
    return res.data
  } catch (error) {
    console.error('划拨失败:', error)
    throw error
  }
}

/**
 * 获取交易记录
 * @param page 页码
 * @param pageSize 每页数量
 * @param type 交易类型过滤
 */
export async function getTransactionRecords(
  page = 1,
  pageSize = 20,
  type?: string
): Promise<TransactionRecordsResponse | null> {
  try {
    const params: Record<string, any> = { page, page_size: pageSize }
    if (type) params.type = type

    const res = await api.get<TransactionRecordsResponse>('/billing/records', { params })
    return res.data
  } catch (error) {
    console.error('获取交易记录失败:', error)
    return null
  }
}

/**
 * 获取用户列表（仅 Admin）
 * @param keyword 关键词搜索
 * @param page 页码
 * @param pageSize 每页数量
 */
export async function getBillingUsers(
  keyword?: string,
  page = 1,
  pageSize = 20
): Promise<UserListResponse | null> {
  try {
    const params: Record<string, any> = { page, page_size: pageSize }
    if (keyword) params.keyword = keyword

    const res = await api.get<UserListResponse>('/billing/users', { params })
    return res.data
  } catch (error) {
    console.error('获取用户列表失败:', error)
    return null
  }
}

/**
 * 消费扣费（内部接口）
 * @param amount 消费积分数量
 * @param description 消费描述
 * @param feature 功能标识
 */
export async function consume(
  amount: number,
  description: string,
  feature: string
): Promise<ConsumeResponse | null> {
  try {
    const res = await api.post<ConsumeResponse>('/billing/consume', {
      amount,
      description,
      feature
    })
    return res.data
  } catch (error: any) {
    // 余额不足时返回错误
    if (error.response?.status === 400) {
      throw new Error('余额不足')
    }
    throw error
  }
}

// ==================== 管理后台 API 函数 ====================

/**
 * 获取所有用户余额列表（管理员）
 * @param page 页码
 * @param pageSize 每页数量
 * @param keyword 关键词搜索（可选）
 */
export async function getAllUserBalances(
  page = 1,
  pageSize = 20,
  keyword?: string
): Promise<UserBalanceListResponse | null> {
  try {
    const params: Record<string, any> = { page, page_size: pageSize }
    if (keyword) params.keyword = keyword

    const res = await api.get<UserBalanceListResponse>('/billing/admin/balances', { params })
    return res.data
  } catch (error) {
    console.error('获取用户余额列表失败:', error)
    return null
  }
}

/**
 * 调整用户余额（管理员）
 * @param userId 用户 ID
 * @param amount 调整金额
 * @param type 调整类型：add | subtract
 * @param reason 调整原因
 */
export async function adjustUserBalance(
  userId: number,
  amount: number,
  type: 'add' | 'subtract',
  reason: string
): Promise<BalanceAdjustResponse | null> {
  try {
    const res = await api.post<BalanceAdjustResponse>('/billing/admin/adjust', {
      user_id: userId,
      amount,
      type,
      reason
    })
    return res.data
  } catch (error) {
    console.error('调整用户余额失败:', error)
    throw error
  }
}

/**
 * 获取所有交易记录（管理员）
 * @param params 查询参数
 */
export async function getAllTransactions(
  params: TransactionQueryParams = {}
): Promise<TransactionRecordsResponse | null> {
  try {
    const queryParams: Record<string, any> = {
      page: params.page || 1,
      page_size: params.page_size || 20
    }
    if (params.user_id) queryParams.user_id = params.user_id
    if (params.type) queryParams.type = params.type
    if (params.start_date) queryParams.start_date = params.start_date
    if (params.end_date) queryParams.end_date = params.end_date

    const res = await api.get<TransactionRecordsResponse>('/billing/admin/transactions', { params: queryParams })
    return res.data
  } catch (error) {
    console.error('获取交易记录失败:', error)
    return null
  }
}

// ==================== 工具函数 ====================

/**
 * 获取交易类型的中文描述
 */
export function getTransactionTypeName(type: string): string {
  const typeMap: Record<string, string> = {
    recharge: '充值',
    transfer_in: '划拨收入',
    transfer_out: '划拨支出',
    consume: '消费'
  }
  return typeMap[type] || type
}

/**
 * 获取交易类型的图标
 */
export function getTransactionTypeIcon(type: string): string {
  const iconMap: Record<string, string> = {
    recharge: 'Wallet',
    transfer_in: 'Download',
    transfer_out: 'Upload',
    consume: 'ShoppingCart'
  }
  return iconMap[type] || 'Coin'
}
