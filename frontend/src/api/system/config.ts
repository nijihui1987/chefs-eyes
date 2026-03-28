import api from '@/api/auth/token'

export interface ConfigItem {
  group_key: string
  config_key: string
  config_value: string
  description?: string
}

export interface AnnouncementConfig {
  content: string
  enabled: boolean
  type: 'banner' | 'popup' | 'inline'
  platforms: ('pc' | 'mobile')[]
}

// 获取配置项
export async function getConfig(groupKey: string, configKey: string): Promise<string | null> {
  try {
    const res = await api.get<ConfigItem>(`/config/${groupKey}/${configKey}`)
    return res.data.config_value
  } catch (error: any) {
    // 404 表示配置不存在，不是错误，不需要打印
    if (error?.response?.status === 404) {
      return null
    }
    console.error(`Failed to get config ${groupKey}/${configKey}:`, error)
    return null
  }
}

// 保存配置项
export async function saveConfig(groupKey: string, configKey: string, value: string): Promise<boolean> {
  try {
    await api.put(`/config/${groupKey}/${configKey}`, {
      config_value: value
    })
    return true
  } catch (error) {
    console.error(`Failed to save config ${groupKey}/${configKey}:`, error)
    return false
  }
}

// 获取公告配置
export async function getAnnouncement(): Promise<AnnouncementConfig | null> {
  try {
    const value = await getConfig('system', 'announcement')
    if (!value) return null
    return JSON.parse(value) as AnnouncementConfig
  } catch (error) {
    console.error('Failed to get announcement:', error)
    return null
  }
}

// 保存公告配置
export async function saveAnnouncement(config: AnnouncementConfig): Promise<boolean> {
  return saveConfig('system', 'announcement', JSON.stringify(config))
}

// 获取教程内容
export async function getTutorial(): Promise<string | null> {
  return getConfig('system', 'tutorial')
}

// 保存教程内容
export async function saveTutorial(content: string): Promise<boolean> {
  return saveConfig('system', 'tutorial', content)
}

// Logo 配置项
export interface LogoConfig {
  pc_logo: string  // PC 端 logo URL
  mobile_logo: string  // 移动端 logo URL
  login_logo: string  // 登录页 logo URL
  logo_text: string  // 备用文字
}

// 获取 Logo 配置
export async function getLogoConfig(): Promise<LogoConfig | null> {
  try {
    const value = await getConfig('system', 'logo')
    if (!value) return null
    return JSON.parse(value)
  } catch (error) {
    console.error('Failed to get logo config:', error)
    return null
  }
}

// 保存 Logo 配置
export async function saveLogoConfig(config: LogoConfig): Promise<boolean> {
  return saveConfig('system', 'logo', JSON.stringify(config))
}

// 功能选项卡接口
export interface FeatureItem {
  id: string
  path: string
  title: string
  desc: string
  image: string
  status: 'enabled' | 'blocked' | 'hidden'
  order: number
  showInUserList: boolean  // 是否在用户功能列表显示
  blockedText?: string  // 遮挡时显示的文字
  actionText?: string  // 按钮文字，默认"进入"
  coinCost?: number  // 消耗积分数
}

// 默认功能列表
export const defaultFeatures: FeatureItem[] = [
  {
    id: 'masterpiece',
    path: '/masterpiece',
    title: '主厨相机',
    desc: '有手就会，后厨摆盘手机拍摄，5分钟直出专业摄影师级照片',
    image: 'https://picsum.photos/seed/masterpiece/600/300',
    status: 'enabled',
    order: 1,
    showInUserList: true,
    blockedText: '即将上线',
    actionText: '进入'
  }
]

// 获取首页功能配置
export async function getFeatures(): Promise<FeatureItem[]> {
  try {
    const value = await getConfig('home', 'features')
    if (!value) return defaultFeatures
    const parsed = JSON.parse(value)
    const features = parsed.features || defaultFeatures
    // 确保按 order 字段排序
    return features.sort((a: FeatureItem, b: FeatureItem) => (a.order || 0) - (b.order || 0))
  } catch (error) {
    console.error('Failed to get features:', error)
    return defaultFeatures
  }
}

// 保存首页功能配置
export async function saveFeatures(features: FeatureItem[]): Promise<boolean> {
  return saveConfig('home', 'features', JSON.stringify({ features }))
}

// ============ 速率限制配置 ============

export interface RateLimitConfig {
  window_seconds: number  // 时间窗口（秒）
  max_attempts: number     // 最大尝试次数
  block_seconds: number    // 阻止时间（秒）
}

// 获取速率限制配置
export async function getRateLimitConfig(): Promise<RateLimitConfig | null> {
  try {
    const res = await api.get<RateLimitConfig>('/config/rate_limit')
    return res.data
  } catch (error) {
    console.error('Failed to get rate limit config:', error)
    return null
  }
}

// 更新速率限制配置
export async function updateRateLimitConfig(config: Partial<RateLimitConfig>): Promise<RateLimitConfig | null> {
  try {
    const res = await api.put<RateLimitConfig>('/config/rate_limit', config)
    return res.data
  } catch (error) {
    console.error('Failed to update rate limit config:', error)
    return null
  }
}

// ============ 移动端浮窗广告配置 ============

export interface FloatingAdConfig {
  image_url: string   // 广告图片 URL
  link_url?: string   // 点击跳转链接（可选）
  enabled: boolean     // 是否启用
}

// 获取移动端浮窗广告配置
export async function getMobileFloatingAd(): Promise<FloatingAdConfig | null> {
  try {
    const res = await api.get<any>('/config/mobile/floating-ad')
    if (!res.data?.config_value) return null
    return JSON.parse(res.data.config_value)
  } catch (error) {
    console.error('Failed to get mobile floating ad:', error)
    return null
  }
}

// 保存移动端浮窗广告配置
export async function saveMobileFloatingAd(config: FloatingAdConfig): Promise<boolean> {
  try {
    await api.put('/config/mobile/floating-ad', {
      config_value: JSON.stringify(config)
    })
    return true
  } catch (error) {
    console.error('Failed to save mobile floating ad:', error)
    return false
  }
}

// ============ 关于信息配置 ============
export interface AboutConfig {
  version: string
  company_name: string
  description: string
  website: string
}

// ============ 联系方式配置 ============
export interface ContactConfig {
  email: string
  phone: string
  wechat: string
  address: string
  business_hours: string
}

// ============ 充值配置 ============
export interface RechargeConfig {
  enabled: boolean
  min_amount: number
  max_amount: number
  coin_exchange_rate: number
  bulk_discount_enabled: boolean
  bulk_discount_threshold: number
  bulk_discount_rate: number
}

// ============ 充值权限配置 ============
export interface RechargePermission {
  allow_user: boolean
}

// ============ 划拨权限配置 ============
export interface AllocationPermission {
  enabled: boolean
  allowed_roles: string[]
}

// ============ 功能全局开关配置 ============
export interface FeatureGlobalConfig {
  plugin_enabled: boolean
  masterpiece_enabled: boolean
  batch_enabled: boolean
  enhance_enabled: boolean
}

// ============ 关于信息配置 API ============

export async function getAboutConfig(): Promise<AboutConfig | null> {
  try {
    const res = await api.get<any>('/config/about')
    if (!res.data?.config_value) return null
    return JSON.parse(res.data.config_value)
  } catch (error) {
    console.error('Failed to get about config:', error)
    return null
  }
}

export async function updateAboutConfig(config: AboutConfig): Promise<boolean> {
  try {
    await api.put('/config/about', config)
    return true
  } catch (error) {
    console.error('Failed to update about config:', error)
    return false
  }
}

// ============ 联系方式配置 API ============

export async function getContactConfig(): Promise<ContactConfig | null> {
  try {
    const res = await api.get<any>('/config/contact')
    if (!res.data?.config_value) return null
    return JSON.parse(res.data.config_value)
  } catch (error) {
    console.error('Failed to get contact config:', error)
    return null
  }
}

export async function updateContactConfig(config: ContactConfig): Promise<boolean> {
  try {
    await api.put('/config/contact', config)
    return true
  } catch (error) {
    console.error('Failed to update contact config:', error)
    return false
  }
}

// ============ 充值配置 API ============

export async function getRechargeConfig(): Promise<RechargeConfig | null> {
  try {
    const res = await api.get<any>('/config/recharge')
    if (!res.data?.config_value) return null
    return JSON.parse(res.data.config_value)
  } catch (error) {
    console.error('Failed to get recharge config:', error)
    return null
  }
}

export async function updateRechargeConfig(config: RechargeConfig): Promise<boolean> {
  try {
    await api.put('/config/recharge', config)
    return true
  } catch (error) {
    console.error('Failed to update recharge config:', error)
    return false
  }
}

// ============ 充值权限配置 API ============

export async function getRechargePermission(): Promise<RechargePermission | null> {
  try {
    const res = await api.get<any>('/config/recharge/permission')
    if (!res.data?.config_value) return null
    return JSON.parse(res.data.config_value)
  } catch (error) {
    console.error('Failed to get recharge permission:', error)
    return null
  }
}

export async function updateRechargePermission(config: RechargePermission): Promise<boolean> {
  try {
    await api.put('/config/recharge/permission', config)
    return true
  } catch (error) {
    console.error('Failed to update recharge permission:', error)
    return false
  }
}

// ============ 划拨权限配置 API ============

export async function getAllocationPermission(): Promise<AllocationPermission | null> {
  try {
    const res = await api.get<any>('/config/allocation/permission')
    if (!res.data?.config_value) return null
    return JSON.parse(res.data.config_value)
  } catch (error) {
    console.error('Failed to get allocation permission:', error)
    return null
  }
}

export async function updateAllocationPermission(config: AllocationPermission): Promise<boolean> {
  try {
    await api.put('/config/allocation/permission', config)
    return true
  } catch (error) {
    console.error('Failed to update allocation permission:', error)
    return false
  }
}

// ============ 功能全局开关配置 API ============

export async function getFeatureGlobalConfig(): Promise<FeatureGlobalConfig | null> {
  try {
    const res = await api.get<any>('/config/feature/global')
    if (!res.data?.config_value) return null
    return JSON.parse(res.data.config_value)
  } catch (error) {
    console.error('Failed to get feature global config:', error)
    return null
  }
}

export async function updateFeatureGlobalConfig(config: FeatureGlobalConfig): Promise<boolean> {
  try {
    await api.put('/config/feature/global', config)
    return true
  } catch (error) {
    console.error('Failed to update feature global config:', error)
    return false
  }
}

// ============ 模型配置 API ============

export interface VisionProviderConfig {
  provider: string
  api_key: string
  api_secret?: string
  endpoint?: string
  enabled: boolean
}

export interface LLMProviderConfig {
  provider: string
  api_key: string
  api_secret?: string
  endpoint?: string
  model_id: string
  enabled: boolean
}

export interface ModelConfigResponse {
  vision: VisionProviderConfig
  llm?: LLMProviderConfig
}

// 获取模型配置
export async function getModelConfig(): Promise<ModelConfigResponse | null> {
  try {
    const res = await api.get<any>('/config/model')
    if (!res.data?.config_value) return null
    return JSON.parse(res.data.config_value)
  } catch (error) {
    console.error('Failed to get model config:', error)
    return null
  }
}

// 更新视觉模型配置
export async function updateVisionConfig(config: VisionProviderConfig): Promise<boolean> {
  try {
    await api.put('/config/model/vision', config)
    return true
  } catch (error) {
    console.error('Failed to update vision config:', error)
    return false
  }
}

// 更新 LLM 模型配置
export async function updateLLMConfig(config: LLMProviderConfig): Promise<boolean> {
  try {
    await api.put('/config/model/llm', config)
    return true
  } catch (error) {
    console.error('Failed to update LLM config:', error)
    return false
  }
}
