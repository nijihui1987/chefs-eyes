<template>
  <div class="recognition-result">
    <div class="result-header">
      <h3 class="result-title">识别结果</h3>
      <div class="result-tip">
        <el-icon><InfoFilled /></el-icon>
        <span>AI 识别结果仅供参考，如有不准确可自行修改</span>
      </div>
    </div>

    <div class="result-form">
      <div class="form-item" v-for="field in visibleFields" :key="field.key">
        <label class="form-label">
          {{ field.label }}
          <span v-if="isEditable(field.key)" class="field-badge editable">可编辑</span>
          <span v-else class="field-badge readonly">系统生成</span>
        </label>
        <el-input
          v-if="isEditable(field.key)"
          v-model="localData[field.key]"
          size="default"
          :placeholder="`请输入${field.label}`"
        />
        <div v-else class="form-value">{{ formatValue(localData[field.key]) }}</div>
      </div>
    </div>

    <div class="result-actions">
      <el-button @click="handleReset">重新上传</el-button>
      <el-button type="primary" @click="handleConfirm" :disabled="!canSubmit">
        {{ isModified ? '确认并继续' : '继续' }}
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { InfoFilled } from '@element-plus/icons-vue'
import type { RecognizeResult } from '../types'

// 字段定义接口 - keyof 操作符确保类型安全
type RecognizeResultKey = keyof RecognizeResult

interface FieldDef {
  key: RecognizeResultKey
  label: string
}

const props = withDefaults(defineProps<{
  data: RecognizeResult | null
  editableFields?: RecognizeResultKey[]
  visibleFields?: FieldDef[]
}>(), {
  editableFields: () => ['dish_name', 'business_type', 'cuisine_type'],
  visibleFields: () => [
    { key: 'dish_name', label: '菜品名称' },
    { key: 'business_type', label: '所属业态' },
    { key: 'cuisine_type', label: '所属菜系' },
    { key: 'main_ingredients', label: '主要原材料' },
    { key: 'cooking_method', label: '主要做法' },
    { key: 'description', label: '整体详细描述' },
    { key: 'photo_tips', label: '摄影建议' }
  ]
})

const emit = defineEmits<{
  (e: 'confirm', data: RecognizeResult): void
  (e: 'reset'): void
}>()

const localData = ref<Partial<RecognizeResult>>({})

// 监听 props.data 变化，更新本地数据
watch(() => props.data, (newData) => {
  if (newData) {
    localData.value = { ...newData }
  } else {
    localData.value = {}
  }
}, { immediate: true, deep: true })

// 判断字段是否可编辑
function isEditable(key: RecognizeResultKey): boolean {
  return props.editableFields.includes(key)
}

// 格式化显示值
function formatValue(value: any): string {
  if (Array.isArray(value)) {
    return value.join('、')
  }
  return value || '-'
}

// 是否可以提交
const canSubmit = computed(() => {
  return localData.value.dish_name
})

// 是否被修改
const isModified = computed(() => {
  if (!props.data) return false
  return JSON.stringify(localData.value) !== JSON.stringify(props.data)
})

function handleReset(): void {
  emit('reset')
}

function handleConfirm(): void {
  if (!canSubmit.value) return
  emit('confirm', localData.value as RecognizeResult)
}

// 暴露方法供父组件调用
defineExpose({
  getData: () => localData.value,
  isModified
})
</script>

<style scoped>
.recognition-result {
  background: var(--bg-card, #ffffff);
  border-radius: 12px;
  padding: 24px;
}

.result-header {
  margin-bottom: 20px;
}

.result-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--color-text-primary, #303133);
  margin: 0 0 12px 0;
}

.result-tip {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 10px 14px;
  background: var(--bg-surface, #f5f7fa);
  border-radius: 8px;
  font-size: 13px;
  color: var(--color-text-secondary, #606266);
}

.result-tip .el-icon {
  flex-shrink: 0;
  margin-top: 2px;
  color: var(--color-accent, #c4956a);
}

.result-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: var(--color-text-secondary, #606266);
  display: flex;
  align-items: center;
  gap: 8px;
}

.field-badge {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 4px;
  font-weight: normal;
}

.field-badge.editable {
  background: rgba(196, 149, 106, 0.15);
  color: var(--color-accent, #c4956a);
}

.field-badge.readonly {
  background: var(--bg-surface, #f5f7fa);
  color: var(--color-text-placeholder, #909399);
}

.form-value {
  font-size: 15px;
  color: var(--color-text-primary, #303133);
  padding: 8px 0;
}

.result-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid var(--border-light, #ebeef5);
}
</style>
