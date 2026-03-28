<template>
  <div class="config-container">
    <div class="config-header">
      <h2>模型管理</h2>
    </div>

    <div class="config-sections">
      <!-- ========== 视觉模型配置 ========== -->
      <div class="config-card">
        <div class="card-header">
          <h3>视觉模型</h3>
          <el-button type="primary" size="small" :loading="savingVision" @click="saveVision">
            保存配置
          </el-button>
        </div>

        <el-form label-width="140px" label-position="left">
          <el-form-item label="供应商">
            <el-select v-model="visionForm.provider" placeholder="选择供应商" style="width: 300px">
              <el-option label="Volc Engine" value="volc" />
              <el-option label="Zhipu AI" value="zhipu" />
              <el-option label="Moonshot" value="moonshot" />
            </el-select>
          </el-form-item>

          <el-form-item label="API Key">
            <el-input
              v-model="visionForm.api_key"
              type="password"
              show-password
              placeholder="输入 API Key"
              style="width: 400px"
            />
          </el-form-item>

          <el-form-item label="API Secret">
            <el-input
              v-model="visionForm.api_secret"
              type="password"
              show-password
              placeholder="输入 API Secret"
              style="width: 400px"
            />
          </el-form-item>

          <el-form-item label="启用">
            <el-switch v-model="visionForm.enabled" />
            <div class="form-tip">关闭后视觉模型将不会响应请求</div>
          </el-form-item>
        </el-form>
      </div>

      <!-- ========== LLM 模型配置 ========== -->
      <div class="config-card">
        <div class="card-header">
          <h3>LLM 模型</h3>
          <el-button type="primary" size="small" :loading="savingLLM" @click="saveLLM">
            保存配置
          </el-button>
        </div>

        <el-form label-width="140px" label-position="left">
          <el-form-item label="供应商">
            <el-select v-model="llmForm.provider" placeholder="选择供应商" style="width: 300px">
              <el-option label="DashScope" value="dashscope" />
              <el-option label="Zhipu AI" value="zhipu" />
              <el-option label="Moonshot" value="moonshot" />
              <el-option label="OpenAI" value="openai" />
            </el-select>
          </el-form-item>

          <el-form-item label="模型">
            <el-select v-model="llmForm.model_id" placeholder="选择模型" style="width: 300px">
              <el-option label="qwen-plus" value="qwen-plus" />
              <el-option label="qwen-max" value="qwen-max" />
              <el-option label="qwen-turbo" value="qwen-turbo" />
              <el-option label="glm-4" value="glm-4" />
              <el-option label="glm-4v" value="glm-4v" />
              <el-option label="moonshot-v1-8k" value="moonshot-v1-8k" />
              <el-option label="moonshot-v1-32k" value="moonshot-v1-32k" />
              <el-option label="gpt-4o" value="gpt-4o" />
              <el-option label="gpt-4-turbo" value="gpt-4-turbo" />
            </el-select>
          </el-form-item>

          <el-form-item label="API Key">
            <el-input
              v-model="llmForm.api_key"
              type="password"
              show-password
              placeholder="输入 API Key"
              style="width: 400px"
            />
          </el-form-item>

          <el-form-item label="启用">
            <el-switch v-model="llmForm.enabled" />
            <div class="form-tip">关闭后 LLM 模型将不会响应请求</div>
          </el-form-item>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getModelConfig, updateVisionConfig, updateLLMConfig, type VisionProviderConfig, type LLMProviderConfig } from '@/api/system/config'

const savingVision = ref(false)
const savingLLM = ref(false)

// 视觉模型表单
const visionForm = reactive<VisionProviderConfig>({
  provider: 'volc',
  api_key: '',
  api_secret: '',
  enabled: true
})

// LLM 模型表单
const llmForm = reactive<LLMProviderConfig>({
  provider: 'dashscope',
  model_id: 'qwen-plus',
  api_key: '',
  enabled: true
})

onMounted(() => {
  loadConfig()
})

async function loadConfig() {
  try {
    const data = await getModelConfig()
    if (data) {
      // 填充视觉模型配置
      if (data.vision) {
        visionForm.provider = data.vision.provider || 'volc'
        visionForm.api_key = data.vision.api_key || ''
        visionForm.api_secret = data.vision.api_secret || ''
        visionForm.enabled = data.vision.enabled ?? true
      }
      // 填充 LLM 模型配置
      if (data.llm) {
        llmForm.provider = data.llm.provider || 'dashscope'
        llmForm.model_id = data.llm.model_id || 'qwen-plus'
        llmForm.api_key = data.llm.api_key || ''
        llmForm.enabled = data.llm.enabled ?? true
      }
    }
  } catch (error) {
    console.error('加载模型配置失败', error)
  }
}

async function saveVision() {
  savingVision.value = true
  try {
    await updateVisionConfig(visionForm)
    ElMessage.success('视觉模型配置已保存')
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '保存失败')
  } finally {
    savingVision.value = false
  }
}

async function saveLLM() {
  savingLLM.value = true
  try {
    await updateLLMConfig(llmForm)
    ElMessage.success('LLM 模型配置已保存')
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '保存失败')
  } finally {
    savingLLM.value = false
  }
}
</script>

<style scoped>
.config-container {
  padding: 0;
}

.config-header {
  margin-bottom: var(--space-xl);
}

.config-header h2 {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
}

.config-sections {
  display: flex;
  flex-direction: column;
  gap: var(--space-xl);
}

.config-card {
  background: var(--bg-surface);
  border-radius: 10px;
  padding: 24px;
  border: 1px solid var(--border-light);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border-light);
  margin-bottom: 20px;
}

.card-header h3 {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin: 0;
}

.form-tip {
  margin-left: 8px;
  color: var(--color-text-secondary);
  font-size: 12px;
}
</style>
