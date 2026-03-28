<template>
  <div class="generation-result">
    <!-- 生成进度 -->
    <div v-if="isGenerating" class="generating-panel">
      <div class="generating-progress">
        <el-progress
          type="circle"
          :percentage="progressPercentage"
          :stroke-width="10"
          :width="100"
          status="success"
        />
        <p class="generating-message">{{ progressMessage }}</p>
      </div>
      <p class="generating-hint">图片生成中，请耐心等待...</p>
    </div>

    <!-- 生成结果网格 -->
    <div v-else-if="images.length > 0" class="result-grid">
      <div
        v-for="img in images"
        :key="img.index"
        class="result-item"
        :class="{
          selected: isSelected(img.index),
          failed: img.status === 'failed',
          pending: img.status === 'pending'
        }"
        @click="handleImageClick(img)"
      >
        <div class="result-image-wrapper">
          <!-- 成功状态 -->
          <img v-if="img.url" :src="img.url" :alt="`生成图 ${img.index + 1}`" />

          <!-- 失败状态 -->
          <div v-else-if="img.status === 'failed'" class="result-placeholder failed">
            <el-icon color="#f56c6c" :size="32"><CircleCloseFilled /></el-icon>
            <span class="failed-text">{{ img.error || '生成失败' }}</span>
          </div>

          <!-- 生成中状态 -->
          <div v-else class="result-placeholder loading">
            <el-icon class="is-loading" :size="32"><Loading /></el-icon>
            <span>生成中...</span>
          </div>

          <!-- 水印 -->
          <div v-if="img.url && showWatermark" class="watermark-overlay">
            <span class="watermark-text">预览水印</span>
          </div>

          <!-- 选择徽章 -->
          <div v-if="isSelected(img.index)" class="select-badge">
            <el-icon><Check /></el-icon>
          </div>
        </div>

        <!-- 状态徽章 -->
        <div class="status-badge" :class="img.status">
          {{ getStatusText(img.status) }}
        </div>
      </div>
    </div>

    <!-- 完成操作 -->
    <div v-if="!isGenerating && completedImages.length > 0" class="result-actions">
      <div class="action-info">
        <span class="selected-info">已选 {{ selectedIndices.length }} 张</span>
      </div>
      <div class="action-buttons">
        <el-button @click="handleRegenerate">重新生成</el-button>
        <el-button
          type="primary"
          size="large"
          :disabled="selectedIndices.length === 0"
          :loading="isConsuming"
          @click="handleConfirm"
        >
          确认获取 ({{ selectedIndices.length }}张)
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { Check, CircleCloseFilled, Loading } from '@element-plus/icons-vue'
import type { GeneratedImageItem, GenerationProgress } from '../types'

const props = withDefaults(defineProps<{
  images: GeneratedImageItem[]
  progress?: GenerationProgress | null
  showWatermark?: boolean
  coinCostPerImage?: number
}>(), {
  showWatermark: true,
  coinCostPerImage: 5
})

const emit = defineEmits<{
  (e: 'select', indices: number[]): void
  (e: 'confirm', indices: number[]): void
  (e: 'regenerate'): void
}>()

const selectedIndices = ref<number[]>([])
const isConsuming = ref(false)

const isGenerating = computed(() => {
  return props.images.some(img => img.status === 'pending')
})

const completedImages = computed(() => {
  return props.images.filter(img => img.status === 'success')
})

const progressPercentage = computed(() => {
  if (!props.progress) return 0
  return Math.round((props.progress.current / props.progress.total) * 100)
})

const progressMessage = computed(() => {
  return props.progress?.message || '正在生成...'
})

function isSelected(index: number): boolean {
  return selectedIndices.value.includes(index)
}

function getStatusText(status: string): string {
  const statusMap: Record<string, string> = {
    success: '成功',
    failed: '失败',
    pending: '生成中'
  }
  return statusMap[status] || status
}

function handleImageClick(img: GeneratedImageItem): void {
  if (img.status !== 'success') return

  const index = selectedIndices.value.indexOf(img.index)
  if (index === -1) {
    selectedIndices.value.push(img.index)
  } else {
    selectedIndices.value.splice(index, 1)
  }

  emit('select', [...selectedIndices.value])
}

function handleConfirm(): void {
  if (selectedIndices.value.length === 0) return
  isConsuming.value = true
  emit('confirm', [...selectedIndices.value])
  setTimeout(() => {
    isConsuming.value = false
  }, 500)
}

function handleRegenerate(): void {
  selectedIndices.value = []
  emit('regenerate')
}

// 重置选择
function reset(): void {
  selectedIndices.value = []
}

// 暴露方法
defineExpose({
  reset,
  selectedIndices
})
</script>

<style scoped>
.generation-result {
  background: var(--bg-card, #ffffff);
  border-radius: 12px;
  padding: 24px;
}

.generating-panel {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 48px 24px;
}

.generating-progress {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
  margin-bottom: 16px;
}

.generating-message {
  font-size: 16px;
  font-weight: 500;
  color: var(--color-text-primary, #303133);
  margin: 0;
}

.generating-hint {
  font-size: 14px;
  color: var(--color-text-secondary, #606266);
  margin: 0;
}

.result-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.result-item {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  border: 2px solid transparent;
  transition: all 0.2s ease;
  background: var(--bg-surface, #f5f7fa);
}

.result-item:hover {
  border-color: var(--color-accent, #c4956a);
}

.result-item.selected {
  border-color: var(--color-accent, #c4956a);
  box-shadow: 0 0 0 2px rgba(196, 149, 106, 0.2);
}

.result-item.failed {
  border-color: #f56c6c;
  background: rgba(245, 108, 108, 0.05);
}

.result-item.pending {
  border-color: var(--border-default, #dcdfe6);
}

.result-image-wrapper {
  position: relative;
  width: 100%;
  aspect-ratio: 4 / 3;
}

.result-image-wrapper img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.result-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: var(--color-text-placeholder, #909399);
  font-size: 13px;
}

.result-placeholder.failed {
  color: #f56c6c;
}

.watermark-overlay {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
}

.watermark-text {
  color: rgba(255, 255, 255, 0.6);
  font-size: 18px;
  font-weight: 600;
  transform: rotate(-15deg);
}

.select-badge {
  position: absolute;
  top: 10px;
  right: 10px;
  width: 28px;
  height: 28px;
  background: var(--color-accent, #c4956a);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ffffff;
}

.status-badge {
  position: absolute;
  bottom: 8px;
  left: 8px;
  padding: 3px 10px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
}

.status-badge.success {
  background: rgba(82, 196, 26, 0.9);
  color: #ffffff;
}

.status-badge.failed {
  background: rgba(245, 108, 108, 0.9);
  color: #ffffff;
}

.status-badge.pending {
  background: rgba(196, 149, 106, 0.9);
  color: #ffffff;
}

.result-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 16px;
  border-top: 1px solid var(--border-light, #ebeef5);
}

.action-info {
  font-size: 14px;
  color: var(--color-text-secondary, #606266);
}

.selected-info {
  font-weight: 500;
  color: var(--color-accent, #c4956a);
}

.action-buttons {
  display: flex;
  gap: 12px;
}

@media (max-width: 768px) {
  .result-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .result-grid {
    grid-template-columns: 1fr;
  }

  .result-actions {
    flex-direction: column;
    gap: 12px;
  }

  .action-buttons {
    width: 100%;
    flex-direction: column;
  }
}
</style>
