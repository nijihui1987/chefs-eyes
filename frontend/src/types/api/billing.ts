/**
 * Billing related types
 */

/**
 * Balance info
 */
export interface Balance {
  balance: number
  user_id: number
}

/**
 * Transaction types
 */
export type TransactionType = 'recharge' | 'transfer_in' | 'transfer_out' | 'consume'

/**
 * Transaction record
 */
export interface Transaction {
  id: string
  type: TransactionType
  amount: number
  balance_after: number
  description: string
  created_at: string
}

/**
 * Recharge request
 */
export interface RechargeRequest {
  amount: number
}

/**
 * Recharge response
 */
export interface RechargeResponse {
  balance: number
  coins: number
  transaction_id: string
}

/**
 * Transfer request
 */
export interface TransferRequest {
  target_user_id: number
  amount: number
}

/**
 * Transfer response
 */
export interface TransferResponse {
  success: boolean
  balance: number
  transaction_id: string
}

/**
 * Consume request
 */
export interface ConsumeRequest {
  amount: number
  description: string
  feature: string
}

/**
 * Consume response
 */
export interface ConsumeResponse {
  success: boolean
  balance: number
  transaction_id: string
}

/**
 * Billing user (for admin views)
 */
export interface BillingUser {
  id: number
  username: string
  role: string
  vip_id?: number
  vip_name?: string
  balance?: number
}

/**
 * Transaction records response
 */
export interface TransactionRecordsResponse {
  records: Transaction[]
  total: number
  page: number
  page_size: number
}

/**
 * User list response
 */
export interface UserListResponse {
  users: BillingUser[]
  total: number
  page: number
  page_size: number
}

/**
 * Transaction type names mapping
 */
export const TransactionTypeNames: Record<TransactionType, string> = {
  recharge: '充值',
  transfer_in: '划拨收入',
  transfer_out: '划拨支出',
  consume: '消费'
}

/**
 * Transaction type icons mapping
 */
export const TransactionTypeIcons: Record<TransactionType, string> = {
  recharge: 'Wallet',
  transfer_in: 'Download',
  transfer_out: 'Upload',
  consume: 'ShoppingCart'
}