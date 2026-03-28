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
