<template>
  <div class="masterpiece-page">
    <div class="page-container">
      <!-- 步骤进度条 -->
      <div class="step-progress">
        <div
          v-for="(step, index) in steps"
          :key="step.key"
          class="step-item"
          :class="{
            active: currentStepIndex >= index,
            current: currentStepIndex === index
          }"
        >
          <div class="step-indicator">
            <el-icon v-if="currentStepIndex > index"><Check /></el-icon>
            <span v-else>{{ index + 1 }}</span>
          </div>
          <span class="step-label">{{ step.label }}</span>
        </div>
      </div>

      <!-- 主内容区 -->
      <div class="main-content">
        <!-- 步骤1: 上传图片 -->
        <div v-if="currentStep === 'upload'" class="step-panel">
          <div class="step-inner">
            <div class="upload-section">
              <Upload
                ref="uploadRef"
                placeholder-text="请拍摄/上传您的菜品出餐照片"
                @uploaded="handleImageUploaded"
                @reset="handleUploadReset"
              />
              <div class="upload-action">
                <el-button
                  type="primary"
                  size="large"
                  :loading="isRecognizing"
                  :disabled="!uploadedImageUrl"
                  @click="handleRecognize"
                >
                  {{ isRecognizing ? '识别中...' : '开始识别' }}
                </el-button>
              </div>
            </div>
            <div class="result-section">
              <RecognitionResult
                v-if="recognitionData"
                :data="recognitionData"
                :editable-fields="editableFields"
                @confirm="handleRecognitionConfirm"
                @reset="handleRecognitionReset"
              />
              <div v-else class="result-empty">
                <el-empty description="请先上传并识别图片" />
              </div>
            </div>
          </div>
        </div>

        <!-- 步骤2: 选择背景 -->
        <div v-else-if="currentStep === 'selecting'" class="step-panel">
          <BackgroundSelector
            ref="backgroundSelectorRef"
            :backgrounds="backgroundImages"
            :max-select="maxSelectBackground"
            :show-name="showBackgroundName"
            @confirm="handleBackgroundConfirm"
          />
        </div>

        <!-- 步骤3: 生成中 -->
        <div v-else-if="currentStep === 'generating'" class="step-panel">
          <GenerationResult
            ref="generationResultRef"
            :images="generatedImages"
            :progress="generationProgress"
            :show-watermark="watermarkEnabled"
            @select="handleImageSelect"
            @confirm="handleGenerationConfirm"
            @regenerate="handleRegenerate"
          />
        </div>

        <!-- 步骤4: 完成 -->
        <div v-else-if="currentStep === 'done'" class="step-panel done-panel">
          <div class="done-content">
            <div class="done-icon">
              <el-icon color="#67c23a" :size="64"><CircleCheckFilled /></el-icon>
            </div>
            <h2 class="done-title">生成完成</h2>
            <p class="done-desc">图片已存入您的图库，可随时查看和下载</p>
            <div class="done-actions">
              <el-button type="primary" size="large" @click="handleViewGallery">
                查看图库
              </el-button>
              <el-button size="large" @click="handleCreateNew">
                继续创建
              </el-button>
            </div>
          </div>
        </div>

        <!-- 错误状态 -->
        <div v-if="errorMessage" class="error-card">
          <div class="error-icon">
            <el-icon color="#f56c6c" :size="48"><CircleCloseFilled /></el-icon>
          </div>
          <h3 class="error-title">{{ errorTitle }}</h3>
          <p class="error-message">{{ errorMessage }}</p>
          <el-button type="primary" @click="handleErrorRetry">
            {{ errorRetryText }}
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Check, CircleCheckFilled, CircleCloseFilled } from '@element-plus/icons-vue'
import Upload from '../components/Upload.vue'
import RecognitionResult from '../components/RecognitionResult.vue'
import BackgroundSelector from '../components/BackgroundSelector.vue'
import GenerationResult from '../components/GenerationResult.vue'
import { useTask } from '../composables/useTask'
import {
  recognizeImage,
  updateSmartSliceTask,
  generateImages,
  consumeTask,
  getSmartSliceConfig
} from '../api/masterpiece'
import type { RecognizeResult, BackgroundImage, GeneratedImageItem, GenerationProgress, TaskStep } from '../types'

// 可编辑字段类型
type EditableFieldKey = keyof RecognizeResult

const router = useRouter()

// 步骤配置
const steps = [
  { key: 'upload', label: '上传图片' },
  { key: 'recognizing', label: 'AI识别中' },
  { key: 'selecting', label: '选择背景' },
  { key: 'generating', label: '生成中' },
  { key: 'done', label: '完成' }
]

// Refs
const uploadRef = ref<InstanceType<typeof Upload> | null>(null)
const backgroundSelectorRef = ref<InstanceType<typeof BackgroundSelector> | null>(null)
const generationResultRef = ref<InstanceType<typeof GenerationResult> | null>(null)

// 状态
const currentStep = ref<TaskStep>('upload')
const uploadedImageUrl = ref<string>('')
const uploadedTaskId = ref<string | null>(null)
const recognitionData = ref<RecognizeResult | null>(null)
const backgroundImages = ref<BackgroundImage[]>([])
const generatedImages = ref<GeneratedImageItem[]>([])
const generationProgress = ref<GenerationProgress | null>(null)
const isRecognizing = ref(false)
const errorMessage = ref<string>('')
const errorTitle = ref<string>('')

// 配置
const editableFields = ref<EditableFieldKey[]>(['dish_name', 'business_type', 'cuisine_type'])
const maxSelectBackground = ref(6)
const showBackgroundName = ref(true)
const watermarkEnabled = ref(true)

// 任务轮询
const taskId = computed(() => uploadedTaskId.value)
const { task, startPolling, stopPolling } = useTask(taskId, {
  pollingInterval: 3000,
  onStatusChange: handleTaskStatusChange,
  onSuccess: handleTaskComplete,
  onError: handleTaskError
})

// 计算属性
const currentStepIndex = computed(() => {
  return steps.findIndex(s => s.key === currentStep.value)
})

const errorRetryText = computed(() => {
  if (currentStep.value === 'upload') return '重新上传'
  if (currentStep.value === 'selecting') return '重新选择'
  return '重试'
})

// 处理图片上传完成
function handleImageUploaded(url: string): void {
  uploadedImageUrl.value = url
  errorMessage.value = ''
}

// 处理上传重置
function handleUploadReset(): void {
  uploadedImageUrl.value = ''
  recognitionData.value = null
  uploadedTaskId.value = null
  currentStep.value = 'upload'
}

// 处理识别
async function handleRecognize(): Promise<void> {
  if (!uploadedImageUrl.value) {
    ElMessage.warning('请先上传图片')
    return
  }

  isRecognizing.value = true
  errorMessage.value = ''

  try {
    const res = await recognizeImage(uploadedImageUrl.value)

    if (res.status === 'success' && res.data) {
      recognitionData.value = res.data
      if (res.task_id) {
        uploadedTaskId.value = res.task_id
      }
      currentStep.value = 'recognizing'
      ElMessage.success('识别完成')
    } else if (res.status === 'error') {
      errorTitle.value = '识别失败'
      errorMessage.value = res.error_message || '图片识别失败，请重试'
    }
  } catch (error: any) {
    errorTitle.value = '识别失败'
    errorMessage.value = error?.response?.data?.detail || error?.message || '识别请求失败'
  } finally {
    isRecognizing.value = false
  }
}

// 处理识别结果确认
async function handleRecognitionConfirm(data: RecognizeResult): Promise<void> {
  if (!uploadedTaskId.value) return

  try {
    const res = await updateSmartSliceTask(uploadedTaskId.value, {
      dish_name: data.dish_name,
      recognized_items: data.main_ingredients
    })

    backgroundImages.value = res.backgrounds || []
    currentStep.value = 'selecting'
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '提交失败')
  }
}

// 处理识别重置
function handleRecognitionReset(): void {
  recognitionData.value = null
  uploadedTaskId.value = null
  currentStep.value = 'upload'
}

// 处理背景确认
async function handleBackgroundConfirm(selectedIndices: number[]): Promise<void> {
  if (!uploadedTaskId.value || selectedIndices.length === 0) return

  try {
    const res = await generateImages(uploadedTaskId.value, {
      selected_background_indices: selectedIndices
    })

    // 初始化生成图片数组
    generatedImages.value = Array.from({ length: res.total_images }, (_, i) => ({
      index: i,
      url: null,
      status: 'pending' as const
    }))

    generationProgress.value = {
      current: 0,
      total: res.total_images,
      message: res.message || '正在生成...'
    }

    currentStep.value = 'generating'
    startPolling()
    ElMessage.success('已提交生成任务')
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '生成失败')
  }
}

// 处理图片选择
function handleImageSelect(_indices: number[]): void {
  // 暂不处理，图片选择状态由 GenerationResult 组件内部管理
}

// 处理生成确认（消费）
async function handleGenerationConfirm(indices: number[]): Promise<void> {
  if (!uploadedTaskId.value || indices.length === 0) return

  try {
    await consumeTask(uploadedTaskId.value, {
      selected_indices: indices
    })
    ElMessage.success('购买成功，图片已存入图库')
    currentStep.value = 'done'
    stopPolling()
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '购买失败')
  }
}

// 处理重新生成
function handleRegenerate(): void {
  generatedImages.value = []
  currentStep.value = 'selecting'
}

// 任务状态变化处理
function handleTaskStatusChange(status: string): void {
  if (task.value) {
    // 更新生成进度
    if (task.value.generation_progress) {
      generationProgress.value = task.value.generation_progress
    }

    // 更新生成图片状态
    if (task.value.generated_images_detail) {
      generatedImages.value = task.value.generated_images_detail
    }
  }

  // 根据状态更新步骤
  if (status === 'pending_select') {
    currentStep.value = 'selecting'
  } else if (status === 'generating') {
    currentStep.value = 'generating'
  } else if (status === 'pending_consume') {
    currentStep.value = 'generating'
  }
}

// 任务完成处理
function handleTaskComplete(t: any): void {
  if (t.status === 'done' || t.status === 'completed') {
    currentStep.value = 'done'
  } else if (t.status === 'failed') {
    errorTitle.value = '任务失败'
    errorMessage.value = t.error_message || '生成失败，请重试'
  }
}

// 任务错误处理
function handleTaskError(error: Error): void {
  errorTitle.value = '轮询错误'
  errorMessage.value = error.message
}

// 错误重试
function handleErrorRetry(): void {
  errorMessage.value = ''
  if (currentStep.value === 'upload') {
    handleUploadReset()
  }
}

// 查看图库
function handleViewGallery(): void {
  router.push('/gallery')
}

// 继续创建
function handleCreateNew(): void {
  handleUploadReset()
  uploadRef.value?.reset()
}

// 加载配置
async function loadConfig(): Promise<void> {
  try {
    const data = await getSmartSliceConfig()
    editableFields.value = data.editable_fields || ['dish_name', 'business_type', 'cuisine_type']
    maxSelectBackground.value = data.select_count_max ?? 6
    showBackgroundName.value = data.show_background_name ?? true
    watermarkEnabled.value = data.watermark_enabled ?? true
  } catch (error) {
    console.error('加载配置失败', error)
  }
}

onMounted(() => {
  loadConfig()
})

// 暴露模板 refs 供父组件访问（TypeScript 需要明确引用）
defineExpose({
  backgroundSelectorRef,
  generationResultRef
})
</script>

<style scoped>
.masterpiece-page {
  min-height: 100vh;
  background: var(--bg-page, #f5f5f5);
  padding: 24px;
}

.page-container {
  max-width: 1200px;
  margin: 0 auto;
}

/* 步骤进度条 */
.step-progress {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 0;
  margin-bottom: 32px;
  padding: 24px;
  background: var(--bg-card, #ffffff);
  border-radius: 12px;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 8px;
  position: relative;
}

.step-item:not(:last-child)::after {
  content: '';
  position: absolute;
  left: calc(50% + 24px);
  top: 50%;
  width: calc(100% - 48px);
  height: 2px;
  background: var(--border-light, #ebeef5);
  transform: translateY(-50%);
}

.step-item.active:not(:last-child)::after {
  background: var(--color-accent, #c4956a);
}

.step-indicator {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  background: var(--bg-surface, #f5f7fa);
  color: var(--color-text-placeholder, #909399);
  border: 2px solid var(--border-light, #ebeef5);
  transition: all 0.3s ease;
  z-index: 1;
}

.step-item.active .step-indicator {
  background: var(--color-accent, #c4956a);
  border-color: var(--color-accent, #c4956a);
  color: #ffffff;
}

.step-item.current .step-indicator {
  background: var(--color-accent, #c4956a);
  border-color: var(--color-accent, #c4956a);
  color: #ffffff;
  box-shadow: 0 0 0 4px rgba(196, 149, 106, 0.2);
}

.step-label {
  font-size: 14px;
  color: var(--color-text-placeholder, #909399);
  transition: color 0.3s ease;
}

.step-item.active .step-label,
.step-item.current .step-label {
  color: var(--color-text-primary, #303133);
  font-weight: 500;
}

/* 主内容区 */
.main-content {
  background: var(--bg-card, #ffffff);
  border-radius: 12px;
  padding: 24px;
  min-height: 500px;
}

.step-panel {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.step-inner {
  display: flex;
  gap: 32px;
}

.upload-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.upload-action {
  display: flex;
  justify-content: center;
}

.result-section {
  flex: 1;
}

.result-empty {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 400px;
}

/* 完成状态 */
.done-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 400px;
}

.done-content {
  text-align: center;
}

.done-icon {
  margin-bottom: 24px;
}

.done-title {
  font-size: 24px;
  font-weight: 600;
  color: var(--color-text-primary, #303133);
  margin: 0 0 12px 0;
}

.done-desc {
  font-size: 14px;
  color: var(--color-text-secondary, #606266);
  margin: 0 0 32px 0;
}

.done-actions {
  display: flex;
  gap: 16px;
  justify-content: center;
}

/* 错误卡片 */
.error-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 48px 24px;
  background: var(--bg-surface, #f5f7fa);
  border-radius: 12px;
  margin-top: 24px;
}

.error-icon {
  margin-bottom: 20px;
}

.error-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--color-text-primary, #303133);
  margin: 0 0 12px 0;
}

.error-message {
  font-size: 14px;
  color: var(--color-danger, #f56c6c);
  margin: 0 0 24px 0;
}

/* 响应式 */
@media (max-width: 768px) {
  .step-progress {
    flex-wrap: wrap;
    gap: 16px;
    padding: 16px;
  }

  .step-item:not(:last-child)::after {
    display: none;
  }

  .step-inner {
    flex-direction: column;
  }
}
</style>
