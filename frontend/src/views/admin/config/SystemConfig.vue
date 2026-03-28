<template>
  <div class="system-config">
    <el-tabs v-model="activeTab" type="border-card" class="config-tabs">
      <!-- Tab 1: 基础配置 -->
      <el-tab-pane label="基础配置" name="basic">
        <div class="config-section">
          <h3 class="section-title">Logo 设置</h3>
          <el-form label-width="140px">
            <el-form-item label="PC 端 Logo">
              <el-input
                v-model="logoConfig.pc_logo"
                placeholder="输入 PC 端 logo 图片 URL"
              >
                <template #append>
                  <el-button @click="triggerLogoUpload('pc')">上传</el-button>
                </template>
              </el-input>
              <div class="logo-preview" v-if="logoConfig.pc_logo">
                <img :src="logoConfig.pc_logo" alt="PC Logo" />
              </div>
            </el-form-item>

            <el-form-item label="移动端 Logo">
              <el-input
                v-model="logoConfig.mobile_logo"
                placeholder="输入移动端 logo 图片 URL"
              >
                <template #append>
                  <el-button @click="triggerLogoUpload('mobile')">上传</el-button>
                </template>
              </el-input>
              <div class="logo-preview" v-if="logoConfig.mobile_logo">
                <img :src="logoConfig.mobile_logo" alt="Mobile Logo" />
              </div>
            </el-form-item>

            <el-form-item label="登录页 Logo">
              <el-input
                v-model="logoConfig.login_logo"
                placeholder="输入登录页 logo 图片 URL"
              >
                <template #append>
                  <el-button @click="triggerLogoUpload('login')">上传</el-button>
                </template>
              </el-input>
              <div class="logo-preview" v-if="logoConfig.login_logo">
                <img :src="logoConfig.login_logo" alt="Login Logo" />
              </div>
            </el-form-item>

            <el-form-item>
              <el-button type="primary" :loading="savingBasic" @click="saveBasicConfig">
                保存配置
              </el-button>
            </el-form-item>
          </el-form>
        </div>

        <div class="config-section">
          <h3 class="section-title">联系信息</h3>
          <el-form label-width="140px">
            <el-form-item label="公司名称">
              <el-input v-model="aboutConfig.company_name" placeholder="输入公司名称" />
            </el-form-item>
            <el-form-item label="网站地址">
              <el-input v-model="aboutConfig.website" placeholder="输入网站地址" />
            </el-form-item>
            <el-form-item label="版本号">
              <el-input v-model="aboutConfig.version" placeholder="输入版本号" />
            </el-form-item>
            <el-form-item label="关于我们">
              <el-input
                v-model="aboutConfig.description"
                type="textarea"
                :rows="3"
                placeholder="输入关于我们描述"
              />
            </el-form-item>

            <el-form-item label="邮箱">
              <el-input v-model="contactConfig.email" placeholder="输入邮箱" />
            </el-form-item>
            <el-form-item label="电话">
              <el-input v-model="contactConfig.phone" placeholder="输入电话" />
            </el-form-item>
            <el-form-item label="微信">
              <el-input v-model="contactConfig.wechat" placeholder="输入微信号" />
            </el-form-item>
            <el-form-item label="地址">
              <el-input v-model="contactConfig.address" placeholder="输入地址" />
            </el-form-item>
            <el-form-item label="营业时间">
              <el-input v-model="contactConfig.business_hours" placeholder="输入营业时间" />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" :loading="savingBasic" @click="saveAboutConfig">
                保存联系信息
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

      <!-- Tab 2: 公告配置 -->
      <el-tab-pane label="公告配置" name="announcement">
        <div class="config-section">
          <h3 class="section-title">顶通公告</h3>
          <el-form label-width="140px">
            <el-form-item label="开启公告">
              <el-switch v-model="announcementConfig.enabled" />
            </el-form-item>
            <el-form-item label="公告类型">
              <el-select v-model="announcementConfig.type">
                <el-option label="顶部横幅" value="banner" />
                <el-option label="弹窗" value="popup" />
                <el-option label="内嵌" value="inline" />
              </el-select>
            </el-form-item>
            <el-form-item label="显示平台">
              <el-checkbox-group v-model="announcementConfig.platforms">
                <el-checkbox label="pc">PC端</el-checkbox>
                <el-checkbox label="mobile">移动端</el-checkbox>
              </el-checkbox-group>
            </el-form-item>
            <el-form-item label="公告内容">
              <el-input
                v-model="announcementConfig.content"
                type="textarea"
                :rows="6"
                placeholder="请输入公告内容"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="savingAnnouncement" @click="saveAnnouncementConfig">
                保存公告
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

      <!-- Tab 3: 使用教程 -->
      <el-tab-pane label="使用教程" name="tutorial">
        <div class="config-section">
          <h3 class="section-title">教程内容</h3>
          <el-form label-width="100px">
            <el-form-item label="教程内容">
              <el-input
                v-model="tutorialContent"
                type="textarea"
                :rows="12"
                placeholder="请输入 Markdown 格式的教程内容"
              />
            </el-form-item>
            <el-form-item>
              <span class="form-tip">支持 Markdown 语法，将在移动端教程页面美化呈现</span>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="savingTutorial" @click="saveTutorialContent">
                保存教程
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

      <!-- Tab 4: 财务配置 -->
      <el-tab-pane label="财务配置" name="billing">
        <div class="config-section">
          <h3 class="section-title">充值设置</h3>
          <el-form label-width="160px">
            <el-form-item label="启用充值功能">
              <el-switch v-model="rechargeConfig.enabled" />
            </el-form-item>
            <el-form-item label="积分兑换比例">
              <el-input-number
                v-model="rechargeConfig.coin_exchange_rate"
                :min="1"
                :max="100"
                :precision="1"
              />
              <span class="form-tip">1 元人民币 = ? 积分</span>
            </el-form-item>
            <el-form-item label="最小充值金额">
              <el-input-number
                v-model="rechargeConfig.min_amount"
                :min="1"
                :max="10000"
                :precision="2"
              />
            </el-form-item>
            <el-form-item label="最大充值金额">
              <el-input-number
                v-model="rechargeConfig.max_amount"
                :min="1"
                :max="100000"
                :precision="2"
              />
            </el-form-item>
            <el-form-item label="批量优惠">
              <el-switch v-model="rechargeConfig.bulk_discount_enabled" />
            </el-form-item>
            <el-form-item v-if="rechargeConfig.bulk_discount_enabled" label="优惠门槛">
              <el-input-number
                v-model="rechargeConfig.bulk_discount_threshold"
                :min="0"
                :max="10000"
                :precision="2"
              />
              <span class="form-tip">满 ? 元享额外赠送</span>
            </el-form-item>
            <el-form-item v-if="rechargeConfig.bulk_discount_enabled" label="优惠比例">
              <el-input-number
                v-model="rechargeConfig.bulk_discount_rate"
                :min="1"
                :max="50"
                :precision="1"
              />
              <span class="form-tip">额外赠送 ?% 积分</span>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="savingBilling" @click="saveRechargeConfig">
                保存充值配置
              </el-button>
            </el-form-item>
          </el-form>
        </div>

        <div class="config-section">
          <h3 class="section-title">充值权限</h3>
          <el-form label-width="160px">
            <el-form-item label="允许普通用户充值">
              <el-switch v-model="rechargePermission.allow_user" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="savingBilling" @click="saveRechargePermission">
                保存充值权限
              </el-button>
            </el-form-item>
          </el-form>
        </div>

        <div class="config-section">
          <h3 class="section-title">划拨设置</h3>
          <el-form label-width="160px">
            <el-form-item label="启用划拨功能">
              <el-switch v-model="allocationPermission.enabled" />
            </el-form-item>
            <el-form-item label="允许划拨角色">
              <el-select v-model="allocationPermission.allowed_roles" multiple>
                <el-option label="管理员" value="admin" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="savingBilling" @click="saveAllocationPermission">
                保存划拨配置
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

      <!-- Tab 4: 功能开关 -->
      <el-tab-pane label="功能开关" name="features">
        <div class="config-section">
          <h3 class="section-title">功能全局开关</h3>
          <el-form label-width="160px">
            <el-form-item label="插件总开关">
              <el-switch v-model="featureConfig.plugin_enabled" />
            </el-form-item>
            <el-form-item label="主厨相机">
              <el-switch v-model="featureConfig.masterpiece_enabled" />
            </el-form-item>
            <el-form-item label="批量套图">
              <el-switch v-model="featureConfig.batch_enabled" />
            </el-form-item>
            <el-form-item label="智能高清">
              <el-switch v-model="featureConfig.enhance_enabled" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="savingFeatures" @click="saveFeatureConfig">
                保存功能开关
              </el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 功能显示管理 -->
        <div class="config-section">
          <div class="card-header">
            <h3 class="section-title">功能显示管理</h3>
            <el-button type="primary" size="small" :loading="savingFeaturesAll" @click="saveAllFeatures">
              保存全部
            </el-button>
          </div>
          <p class="config-desc">拖拽排序调整顺序，点击保存全部</p>

          <!-- 表头 -->
          <div class="feature-table-header">
            <div class="col-drag"></div>
            <div class="col-preview">预览</div>
            <div class="col-title">标题 / 描述 / 路径 / 图片链接</div>
            <div class="col-action-btn">按钮文字</div>
            <div class="col-status">状态</div>
            <div class="col-blocked">遮挡文字</div>
            <div class="col-user">用户</div>
            <div class="col-coin">积分</div>
            <div class="col-action">操作</div>
          </div>

          <!-- 功能列表 -->
          <draggable
            v-model="featureStore.features"
            item-key="id"
            handle=".feature-drag"
            @end="onDragEnd"
            class="feature-table-body"
          >
            <template #item="{ element: feature }">
              <div class="feature-row">
                <div class="col-drag">
                  <el-icon class="drag-icon feature-drag" :size="16"><Rank /></el-icon>
                </div>
                <div class="col-preview">
                  <img :src="feature.image" :alt="feature.title" class="preview-img" />
                </div>
                <div class="col-title">
                  <el-input v-model="feature.title" size="small" placeholder="功能名称" />
                  <el-input v-model="feature.desc" size="small" placeholder="功能描述" class="desc-input" />
                  <el-input v-model="feature.path" size="small" placeholder="路由路径，如 /masterpiece" class="path-input" />
                  <el-input v-model="feature.image" size="small" placeholder="图片链接" class="image-url-input" />
                </div>
                <div class="col-action-btn">
                  <el-input v-model="feature.actionText" size="small" placeholder="进入" />
                </div>
                <div class="col-status">
                  <el-select v-model="feature.status" size="small">
                    <el-option label="正常" value="enabled" />
                    <el-option label="遮挡" value="blocked" />
                    <el-option label="隐藏" value="hidden" />
                  </el-select>
                </div>
                <div class="col-blocked">
                  <el-input
                    v-model="feature.blockedText"
                    size="small"
                    placeholder="即将上线"
                    :disabled="feature.status !== 'blocked'"
                  />
                </div>
                <div class="col-user">
                  <el-switch v-model="feature.showInUserList" size="small" />
                </div>
                <div class="col-coin">
                  <el-input-number v-model="feature.coinCost" size="small" :min="0" :controls="false" placeholder="0" />
                </div>
                <div class="col-action">
                  <el-button type="danger" size="small" circle @click="removeFeature(feature.id)">
                    <el-icon><Delete /></el-icon>
                  </el-button>
                </div>
              </div>
            </template>
          </draggable>

          <div class="add-feature">
            <el-button type="primary" plain @click="showAddDialog">
              <el-icon><Plus /></el-icon>
              添加功能
            </el-button>
          </div>
        </div>

        <!-- 添加功能弹窗 -->
        <el-dialog
          v-model="addDialogVisible"
          title="添加功能"
          width="500px"
          :close-on-click-modal="false"
        >
          <el-form :model="newFeatureForm" label-width="100px">
            <el-form-item label="功能标题" required>
              <el-input v-model="newFeatureForm.title" placeholder="如：手机随拍成片" />
            </el-form-item>
            <el-form-item label="功能描述">
              <el-input v-model="newFeatureForm.desc" type="textarea" :rows="2" placeholder="功能简短描述" />
            </el-form-item>
            <el-form-item label="路由路径" required>
              <el-input v-model="newFeatureForm.path" placeholder="如：/masterpiece" />
              <div class="path-tips">
                <span class="path-tips-title">已有路由：</span>
                <span class="path-tag" v-for="route in availableRoutes" :key="route.path" @click="newFeatureForm.path = route.path">
                  {{ route.path }}
                </span>
              </div>
            </el-form-item>
            <el-form-item label="图片链接">
              <el-input v-model="newFeatureForm.image" placeholder="https://..." />
            </el-form-item>
          </el-form>
          <template #footer>
            <el-button @click="addDialogVisible = false">取消</el-button>
            <el-button type="primary" @click="confirmAddFeature">确定添加</el-button>
          </template>
        </el-dialog>
      </el-tab-pane>

      <!-- Tab 5: 速率限制 -->
      <el-tab-pane label="安全设置" name="security">
        <div class="config-section">
          <h3 class="section-title">防恶意提交（速率限制）</h3>
          <el-form label-width="160px">
            <el-form-item label="时间窗口">
              <el-input-number
                v-model="rateLimit.window_seconds"
                :min="60"
                :max="3600"
                :step="60"
                controls-position="right"
              />
              <span class="form-tip">单位：秒，范围 60-3600</span>
            </el-form-item>
            <el-form-item label="最大尝试次数">
              <el-input-number
                v-model="rateLimit.max_attempts"
                :min="1"
                :max="10"
                controls-position="right"
              />
              <span class="form-tip">范围 1-10</span>
            </el-form-item>
            <el-form-item label="阻止时间">
              <el-input-number
                v-model="rateLimit.block_seconds"
                :min="60"
                :max="7200"
                :step="60"
                controls-position="right"
              />
              <span class="form-tip">单位：秒，范围 60-7200</span>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="savingSecurity" @click="saveRateLimitConfig">
                保存安全配置
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import draggable from 'vuedraggable'
import {
  type LogoConfig,
  type AnnouncementConfig,
  type AboutConfig,
  type ContactConfig,
  type RechargeConfig,
  type RechargePermission,
  type AllocationPermission,
  type FeatureGlobalConfig,
  type RateLimitConfig,
  getLogoConfig,
  saveLogoConfig,
  getAnnouncement,
  saveAnnouncement,
  getAboutConfig,
  updateAboutConfig,
  getContactConfig,
  updateContactConfig,
  getRechargeConfig,
  updateRechargeConfig,
  getRechargePermission,
  updateRechargePermission,
  getAllocationPermission,
  updateAllocationPermission,
  getFeatureGlobalConfig,
  updateFeatureGlobalConfig,
  getRateLimitConfig,
  updateRateLimitConfig,
  getTutorial,
  saveTutorial,
} from '@/api/system/config'
import { useFeatureStore } from '@/stores/feature'
import { uploadFile } from '@/api/storage/oss'
import { Rank, Delete, Plus } from '@element-plus/icons-vue'

const activeTab = ref('basic')
const savingBasic = ref(false)
const savingAnnouncement = ref(false)
const savingTutorial = ref(false)
const savingBilling = ref(false)
const savingFeatures = ref(false)
const savingFeaturesAll = ref(false)
const savingSecurity = ref(false)
const featureStore = useFeatureStore()

// 教程内容
const tutorialContent = ref('')

// Logo 配置
const logoConfig = reactive<LogoConfig>({
  pc_logo: '',
  mobile_logo: '',
  login_logo: '',
  logo_text: ''
})

// 公告配置
const announcementConfig = reactive<AnnouncementConfig>({
  enabled: false,
  content: '',
  type: 'banner',
  platforms: ['pc', 'mobile']
})

// 关于配置
const aboutConfig = reactive<AboutConfig>({
  version: '1.0.0',
  company_name: '',
  description: '',
  website: ''
})

// 联系配置
const contactConfig = reactive<ContactConfig>({
  email: '',
  phone: '',
  wechat: '',
  address: '',
  business_hours: ''
})

// 充值配置
const rechargeConfig = reactive<RechargeConfig>({
  enabled: true,
  min_amount: 1,
  max_amount: 10000,
  coin_exchange_rate: 10,
  bulk_discount_enabled: true,
  bulk_discount_threshold: 100,
  bulk_discount_rate: 10
})

// 充值权限
const rechargePermission = reactive<RechargePermission>({
  allow_user: true
})

// 划拨权限
const allocationPermission = reactive<AllocationPermission>({
  enabled: true,
  allowed_roles: ['admin']
})

// 功能全局开关
const featureConfig = reactive<FeatureGlobalConfig>({
  plugin_enabled: true,
  masterpiece_enabled: true,
  batch_enabled: true,
  enhance_enabled: true
})

// 速率限制配置
const rateLimit = ref<RateLimitConfig>({
  window_seconds: 300,
  max_attempts: 3,
  block_seconds: 900
})

// 添加功能弹窗
const addDialogVisible = ref(false)
const newFeatureForm = ref({
  title: '',
  desc: '',
  path: '',
  image: 'https://picsum.photos/seed/new/600/300'
})

// 可用的路由列表（供管理员参考）
const availableRoutes = [
  { path: '/masterpiece', name: '手机随拍成片' },
  { path: '/batch', name: '批量套图成片' },
  { path: '/enhance', name: '智能高清优化' }
]

let logoUploadTarget: 'pc' | 'mobile' | 'login' = 'pc'

// 功能管理
function showAddDialog() {
  newFeatureForm.value = {
    title: '',
    desc: '',
    path: '',
    image: 'https://picsum.photos/seed/new/600/300'
  }
  addDialogVisible.value = true
}

function confirmAddFeature() {
  if (!newFeatureForm.value.title.trim()) {
    ElMessage.warning('请输入功能标题')
    return
  }
  if (!newFeatureForm.value.path.trim()) {
    ElMessage.warning('请输入路由路径')
    return
  }
  if (!newFeatureForm.value.path.startsWith('/')) {
    ElMessage.warning('路由路径必须以 / 开头')
    return
  }
  const newId = `feature_${Date.now()}`
  featureStore.addFeature({
    id: newId,
    path: newFeatureForm.value.path,
    title: newFeatureForm.value.title,
    desc: newFeatureForm.value.desc || '功能描述',
    image: newFeatureForm.value.image,
    status: 'enabled',
    order: featureStore.features.length + 1,
    showInUserList: true,
    blockedText: '即将上线'
  })
  addDialogVisible.value = false
  ElMessage.success('功能添加成功，请点击"保存全部"提交')
}

function onDragEnd() {
  featureStore.features.forEach((feature, index) => {
    feature.order = index + 1
  })
}

function removeFeature(id: string) {
  featureStore.removeFeature(id)
}

async function saveAllFeatures() {
  savingFeaturesAll.value = true
  try {
    const result = await featureStore.saveFeatureConfig()
    if (!result) {
      throw new Error('保存失败')
    }
    ElMessage.success('功能配置保存成功')
  } catch (error: any) {
    ElMessage.error(error.message || '保存失败')
  } finally {
    savingFeaturesAll.value = false
  }
}

// 加载所有配置
async function loadAllConfigs() {
  try {
    const [
      logoData,
      announcementData,
      aboutData,
      contactData,
      rechargeData,
      rechargePermData,
      allocationPermData,
      featureData,
      rateLimitData,
      tutorial
    ] = await Promise.all([
      getLogoConfig(),
      getAnnouncement(),
      getAboutConfig(),
      getContactConfig(),
      getRechargeConfig(),
      getRechargePermission(),
      getAllocationPermission(),
      getFeatureGlobalConfig(),
      getRateLimitConfig(),
      getTutorial()
    ])

    if (logoData) {
      Object.assign(logoConfig, logoData)
    }
    if (announcementData) {
      Object.assign(announcementConfig, announcementData)
    }
    if (aboutData) {
      Object.assign(aboutConfig, aboutData)
    }
    if (contactData) {
      Object.assign(contactConfig, contactData)
    }
    if (rechargeData) {
      Object.assign(rechargeConfig, rechargeData)
    }
    if (tutorial) {
      tutorialContent.value = tutorial
    }
    if (rechargePermData) {
      Object.assign(rechargePermission, rechargePermData)
    }
    if (allocationPermData) {
      Object.assign(allocationPermission, allocationPermData)
    }
    if (featureData) {
      Object.assign(featureConfig, featureData)
    }
    if (rateLimitData) {
      rateLimit.value = rateLimitData
    }

    // 加载功能配置
    await featureStore.loadFeatures()
  } catch (error) {
    console.error('加载配置失败', error)
  }
}

// 保存基础配置
async function saveBasicConfig() {
  savingBasic.value = true
  try {
    await Promise.all([
      saveLogoConfig(logoConfig),
      updateAboutConfig(aboutConfig),
      updateContactConfig(contactConfig)
    ])
    ElMessage.success('基础配置已保存')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    savingBasic.value = false
  }
}

// 保存关于配置
async function saveAboutConfig() {
  savingBasic.value = true
  try {
    await updateAboutConfig(aboutConfig)
    ElMessage.success('关于信息已保存')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    savingBasic.value = false
  }
}

// 保存公告配置
async function saveAnnouncementConfig() {
  savingAnnouncement.value = true
  try {
    await saveAnnouncement(announcementConfig)
    ElMessage.success('公告配置已保存')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    savingAnnouncement.value = false
  }
}

// 保存教程内容
async function saveTutorialContent() {
  savingTutorial.value = true
  try {
    await saveTutorial(tutorialContent.value)
    ElMessage.success('教程内容已保存')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    savingTutorial.value = false
  }
}

// 保存充值配置
async function saveRechargeConfig() {
  savingBilling.value = true
  try {
    await updateRechargeConfig(rechargeConfig)
    ElMessage.success('充值配置已保存')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    savingBilling.value = false
  }
}

// 保存充值权限
async function saveRechargePermission() {
  savingBilling.value = true
  try {
    await updateRechargePermission(rechargePermission)
    ElMessage.success('充值权限已保存')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    savingBilling.value = false
  }
}

// 保存划拨权限
async function saveAllocationPermission() {
  savingBilling.value = true
  try {
    await updateAllocationPermission(allocationPermission)
    ElMessage.success('划拨权限已保存')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    savingBilling.value = false
  }
}

// 保存功能开关
async function saveFeatureConfig() {
  savingFeatures.value = true
  try {
    await updateFeatureGlobalConfig(featureConfig)
    ElMessage.success('功能开关已保存')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    savingFeatures.value = false
  }
}

// 保存速率限制配置
async function saveRateLimitConfig() {
  savingSecurity.value = true
  try {
    await updateRateLimitConfig(rateLimit.value)
    ElMessage.success('安全配置已保存')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    savingSecurity.value = false
  }
}

// Logo 上传
function triggerLogoUpload(target: 'pc' | 'mobile' | 'login') {
  logoUploadTarget = target
  const input = document.createElement('input')
  input.type = 'file'
  input.accept = 'image/*'
  input.onchange = async (e) => {
    const file = (e.target as HTMLInputElement).files?.[0]
    if (file) {
      try {
        const res = await uploadFile(file, 'logos')
        if (logoUploadTarget === 'pc') {
          logoConfig.pc_logo = res.url
        } else if (logoUploadTarget === 'mobile') {
          logoConfig.mobile_logo = res.url
        } else {
          logoConfig.login_logo = res.url
        }
        await saveLogoConfig(logoConfig)
        ElMessage.success('Logo 上传成功')
      } catch (error) {
        ElMessage.error('上传失败')
      }
    }
  }
  input.click()
}

onMounted(() => {
  loadAllConfigs()
})
</script>

<style scoped>
.system-config {
  padding: 0;
}

.config-tabs {
  min-height: 500px;
}

.config-section {
  background: var(--bg-surface);
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
  border: 1px solid var(--border-light);
}

.section-title {
  margin: 0 0 20px;
  font-size: 15px;
  font-weight: 600;
  color: var(--color-text-primary);
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border-light);
}

.logo-preview {
  margin-top: 12px;
  padding: 12px;
  background: var(--bg-page);
  border-radius: 8px;
  display: inline-block;
}

.logo-preview img {
  max-height: 60px;
  max-width: 200px;
  object-fit: contain;
}

.form-tip {
  margin-left: 8px;
  color: var(--color-text-secondary);
  font-size: 13px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.config-desc {
  margin: 0 0 16px;
  color: var(--color-text-secondary);
  font-size: 13px;
}

.feature-table-header {
  display: flex;
  align-items: center;
  padding: 12px;
  background: var(--bg-page);
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  color: var(--color-text-secondary);
  margin-bottom: 8px;
}

.feature-table-body {
  border-radius: 8px;
}

.feature-row {
  display: flex;
  align-items: center;
  padding: 12px;
  border-bottom: 1px solid var(--border-light);
  background: var(--bg-surface);
}

.feature-row:hover {
  background: var(--bg-page);
}

.col-drag {
  width: 40px;
  flex-shrink: 0;
}

.col-preview {
  width: 80px;
  flex-shrink: 0;
  text-align: center;
}

.col-title {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}

.col-action-btn {
  width: 80px;
  flex-shrink: 0;
  padding: 0 8px;
}

.col-status {
  width: 100px;
  flex-shrink: 0;
  padding: 0 8px;
}

.col-blocked {
  width: 120px;
  flex-shrink: 0;
  padding: 0 8px;
}

.col-user {
  width: 60px;
  flex-shrink: 0;
  text-align: center;
}

.col-coin {
  width: 80px;
  flex-shrink: 0;
  padding: 0 8px;
}

.col-action {
  width: 60px;
  flex-shrink: 0;
  text-align: center;
}

.preview-img {
  width: 60px;
  height: 40px;
  object-fit: cover;
  border-radius: 4px;
}

.drag-icon {
  cursor: grab;
  color: var(--color-text-secondary);
}

.drag-icon:active {
  cursor: grabbing;
}

.desc-input {
  margin-top: 4px;
}

.path-input,
.image-url-input {
  margin-top: 4px;
}

.add-feature {
  margin-top: 16px;
  text-align: center;
}

.path-tips {
  margin-top: 8px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.path-tips-title {
  font-size: 12px;
  color: var(--color-text-secondary);
}

.path-tag {
  padding: 2px 8px;
  background: var(--bg-page);
  border-radius: 4px;
  font-size: 12px;
  cursor: pointer;
  color: var(--color-primary);
}

.path-tag:hover {
  background: var(--color-primary-light-9);
}
</style>
