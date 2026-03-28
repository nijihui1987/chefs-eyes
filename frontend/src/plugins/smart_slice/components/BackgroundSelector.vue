<template>
  <div class="background-selector">
    <div class="selector-header">
      <h4 class="selector-title">选择背景图</h4>
      <p class="selector-desc">
        当前显示 {{ backgrounds.length }} 张，可选 {{ maxSelect }} 张
      </p>
    </div>

    <div class="background-grid">
      <div
        v-for="bg in backgrounds"
        :key="bg.id"
        class="bg-item"
        :class="{ selected: isSelected(bg.id) }"
        @click="toggleBackground(bg.id)"
      >
        <img :src="bg.url" :alt="bg.name || `背景图 ${bg.id}`" />
        <div class="bg-item-name" v-if="showName">{{ bg.name }}</div>
        <div class="bg-select-badge" v-if="isSelected(bg.id)">
          <el-icon><Check /></el-icon>
        </div>
      </div>
    </div>

    <div class="selector-footer">
      <span class="selected-count">已选择：{{ selectedIds.length }} / {{ maxSelect }} 张</span>
      <el-button
        type="primary"
        size="large"
        :disabled="selectedIds.length === 0"
        :loading="isConfirming"
        @click="handleConfirm"
      >
        {{ confirmText }}
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Check } from '@element-plus/icons-vue'
import type { BackgroundImage } from '../types'

const props = withDefaults(defineProps<{
  backgrounds: BackgroundImage[]
  maxSelect?: number
  showName?: boolean
  confirmText?: string
}>(), {
  maxSelect: 6,
  showName: true,
  confirmText: '生成图片'
})

const emit = defineEmits<{
  (e: 'confirm', selectedIndices: number[]): void
}>()

const selectedIds = ref<string[]>([])
const isConfirming = ref(false)

function isSelected(id: string): boolean {
  return selectedIds.value.includes(id)
}

function toggleBackground(id: string): void {
  const index = selectedIds.value.indexOf(id)
  if (index === -1) {
    if (selectedIds.value.length < props.maxSelect) {
      selectedIds.value.push(id)
    }
  } else {
    selectedIds.value.splice(index, 1)
  }
}

function handleConfirm(): void {
  if (selectedIds.value.length === 0) return
  isConfirming.value = true

  // 将选中的 ID 转换为索引
  const indices = selectedIds.value
    .map(id => props.backgrounds.findIndex(bg => bg.id === id))
    .filter(index => index !== -1)

  emit('confirm', indices)

  // 模拟确认完成
  setTimeout(() => {
    isConfirming.value = false
  }, 500)
}

// 重置选择
function reset(): void {
  selectedIds.value = []
}

// 获取选中的索引
function getSelectedIndices(): number[] {
  return selectedIds.value
    .map(id => props.backgrounds.findIndex(bg => bg.id === id))
    .filter(index => index !== -1)
}

// 暴露方法
defineExpose({
  reset,
  getSelectedIndices,
  selectedIds
})
</script>

<style scoped>
.background-selector {
  background: var(--bg-card, #ffffff);
  border-radius: 12px;
  padding: 24px;
}

.selector-header {
  margin-bottom: 20px;
}

.selector-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--color-text-primary, #303133);
  margin: 0 0 8px 0;
}

.selector-desc {
  font-size: 14px;
  color: var(--color-text-secondary, #606266);
  margin: 0;
}

.background-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
  margin-bottom: 20px;
}

.bg-item {
  position: relative;
  aspect-ratio: 4 / 3;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  border: 2px solid transparent;
  transition: all 0.2s ease;
  background: var(--bg-surface, #f5f7fa);
}

.bg-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.bg-item:hover {
  border-color: var(--color-accent, #c4956a);
}

.bg-item.selected {
  border-color: var(--color-accent, #c4956a);
  box-shadow: 0 0 0 2px rgba(196, 149, 106, 0.2);
}

.bg-item-name {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  font-size: 11px;
  color: rgba(255, 255, 255, 0.9);
  background: rgba(0, 0, 0, 0.6);
  padding: 3px 8px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.bg-select-badge {
  position: absolute;
  top: 6px;
  right: 6px;
  width: 24px;
  height: 24px;
  background: var(--color-accent, #c4956a);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ffffff;
}

.selector-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 16px;
  border-top: 1px solid var(--border-light, #ebeef5);
}

.selected-count {
  font-size: 14px;
  color: var(--color-text-secondary, #606266);
}

@media (max-width: 768px) {
  .background-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 480px) {
  .background-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
