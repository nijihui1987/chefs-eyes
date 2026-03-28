<template>
  <div class="upload-component">
    <div
      class="upload-zone"
      :class="{ 'has-image': previewUrl, 'drag-over': isDragOver }"
      @click="triggerUpload"
      @dragover.prevent="onDragOver"
      @dragleave="onDragLeave"
      @drop.prevent="onDrop"
    >
      <input
        ref="fileInputRef"
        type="file"
        accept="image/*"
        class="file-input"
        @change="onFileChange"
      />

      <!-- 无图片状态 -->
      <div v-if="!previewUrl" class="upload-placeholder">
        <el-icon class="upload-icon" :size="48">
          <UploadFilled />
        </el-icon>
        <p class="upload-text">{{ placeholderText }}</p>
        <p class="upload-hint">支持 JPG、PNG 格式</p>
      </div>

      <!-- 图片预览 -->
      <div v-else class="preview-container">
        <img :src="previewUrl" alt="预览图" class="preview-image" />
        <div class="preview-overlay">
          <el-button size="small" @click.stop="triggerUpload">
            更换图片
          </el-button>
        </div>
      </div>

      <!-- 上传进度 -->
      <div v-if="isUploading" class="upload-progress">
        <el-progress
          type="circle"
          :percentage="uploadProgress"
          :stroke-width="8"
          :width="80"
        />
        <p class="progress-text">上传中...</p>
      </div>
    </div>

    <!-- 重新上传按钮 -->
    <div v-if="previewUrl && !isUploading" class="upload-actions">
      <el-button @click="handleReset">重新上传</el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { uploadFile } from '@/api/storage/oss'

const props = withDefaults(defineProps<{
  placeholderText?: string
  maxSize?: number // MB
}>(), {
  placeholderText: '请拍摄/上传您的菜品出餐照片',
  maxSize: 10
})

const emit = defineEmits<{
  (e: 'uploaded', url: string): void
  (e: 'reset'): void
}>()

const fileInputRef = ref<HTMLInputElement | null>(null)
const previewUrl = ref<string>('')
const uploadedUrl = ref<string>('')
const isUploading = ref(false)
const uploadProgress = ref(0)
const isDragOver = ref(false)

function triggerUpload(): void {
  fileInputRef.value?.click()
}

function onDragOver(_e: DragEvent): void {
  isDragOver.value = true
}

function onDragLeave(_e: DragEvent): void {
  isDragOver.value = false
}

function onDrop(e: DragEvent): void {
  isDragOver.value = false
  const files = e.dataTransfer?.files
  if (files && files.length > 0) {
    handleFile(files[0])
  }
}

function onFileChange(e: Event): void {
  const target = e.target as HTMLInputElement
  if (target.files && target.files.length > 0) {
    handleFile(target.files[0])
  }
}

async function handleFile(file: File): Promise<void> {
  // 检查文件类型
  if (!file.type.startsWith('image/')) {
    ElMessage.warning('请上传图片文件')
    return
  }

  // 检查文件大小
  const maxBytes = props.maxSize * 1024 * 1024
  if (file.size > maxBytes) {
    ElMessage.warning(`图片大小不能超过 ${props.maxSize}MB`)
    return
  }

  // 先创建预览
  if (previewUrl.value) {
    URL.revokeObjectURL(previewUrl.value)
  }
  previewUrl.value = URL.createObjectURL(file)

  // 上传到 OSS
  isUploading.value = true
  uploadProgress.value = 0

  try {
    // 模拟进度（实际上传进度不可用）
    const progressTimer = setInterval(() => {
      if (uploadProgress.value < 90) {
        uploadProgress.value += 10
      }
    }, 200)

    const res = await uploadFile(file, 'uploads')

    clearInterval(progressTimer)
    uploadProgress.value = 100

    uploadedUrl.value = res.url
    emit('uploaded', res.url)
    ElMessage.success('上传成功')
  } catch (error: any) {
    console.error('上传失败:', error)
    // 清理预览
    if (previewUrl.value) {
      URL.revokeObjectURL(previewUrl.value)
      previewUrl.value = ''
    }
    const msg = error?.response?.data?.detail || error?.message || '上传失败'
    ElMessage.error(msg)
  } finally {
    setTimeout(() => {
      isUploading.value = false
      uploadProgress.value = 0
    }, 500)

    // 清理文件输入
    if (fileInputRef.value) {
      fileInputRef.value.value = ''
    }
  }
}

function handleReset(): void {
  if (previewUrl.value) {
    URL.revokeObjectURL(previewUrl.value)
  }
  previewUrl.value = ''
  uploadedUrl.value = ''
  emit('reset')
}

// 暴露方法供父组件调用
defineExpose({
  getUploadedUrl: () => uploadedUrl.value,
  getPreviewUrl: () => previewUrl.value,
  reset: handleReset
})
</script>

<style scoped>
.upload-component {
  width: 100%;
}

.upload-zone {
  position: relative;
  border: 2px dashed var(--border-default, #dcdfe6);
  border-radius: 12px;
  padding: 48px 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: var(--bg-surface, #f5f7fa);
  min-height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.upload-zone:hover {
  border-color: var(--color-accent, #c4956a);
  background: rgba(196, 149, 106, 0.02);
}

.upload-zone.has-image {
  padding: 0;
  border-style: solid;
  border-color: var(--color-accent, #c4956a);
}

.upload-zone.drag-over {
  border-color: var(--color-accent, #c4956a);
  background: rgba(196, 149, 106, 0.08);
}

.file-input {
  display: none;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.upload-icon {
  color: var(--color-text-placeholder, #909399);
}

.upload-text {
  font-size: 16px;
  color: var(--color-text-regular, #303133);
  margin: 0;
}

.upload-hint {
  font-size: 14px;
  color: var(--color-text-placeholder, #909399);
  margin: 0;
}

.preview-container {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 300px;
}

.preview-image {
  width: 100%;
  height: 300px;
  object-fit: contain;
  border-radius: 8px;
}

.preview-overlay {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s ease;
  border-radius: 8px;
}

.upload-zone:hover .preview-overlay {
  opacity: 1;
}

.upload-progress {
  position: absolute;
  inset: 0;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  border-radius: 8px;
}

.progress-text {
  font-size: 14px;
  color: var(--color-text-secondary, #606266);
  margin: 0;
}

.upload-actions {
  display: flex;
  justify-content: center;
  margin-top: 16px;
}
</style>
