<template>
  <div class="masterpiece-intro">
    <main class="intro-content">
      <h1 class="page-title">{{ pageTitle }}</h1>
      <p class="page-desc">让每一道菜都成为作品</p>

      <section class="features-section">
        <div class="feature-list">
          <div class="feature-item" v-for="feature in features" :key="feature.path">
            <div class="feature-icon">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>
              </svg>
            </div>
            <div class="feature-info">
              <span class="feature-name">{{ feature.title }}</span>
              <span class="feature-desc">{{ feature.desc }}</span>
            </div>
            <div class="feature-arrow">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                <path d="M9 18L15 12L9 6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </div>
          </div>
        </div>
      </section>

      <section class="action-section">
        <el-button type="primary" size="large" @click="startProcess" class="start-btn">
          开始制作
        </el-button>
        <p class="action-hint" v-if="!userStore.isLoggedIn">登录后可开始使用</p>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useFeatureStore } from '@/stores/feature'

const router = useRouter()
const userStore = useUserStore()
const featureStore = useFeatureStore()

const pageTitle = computed(() => {
  const feature = featureStore.features.find(f => f.path === '/masterpiece')
  return feature?.title || '智能成片'
})

const features = computed(() => {
  return featureStore.getVisibleFeatures().filter((f: any) => f.path && f.status === 'enabled').slice(0, 4)
})

onMounted(() => {
  featureStore.loadFeatures()
})

function startProcess() {
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  router.push('/masterpiece/upload')
}
</script>

<style scoped>
.masterpiece-intro {
  min-height: 100vh;
  background: #f5f5f5;
}

.intro-content {
  padding: var(--space-2xl) var(--space-xl);
  max-width: 480px;
  margin: 0 auto;
}

.page-title {
  margin: 0 0 var(--space-sm);
  font-size: 22px;
  font-weight: 600;
  color: #1a1a1a;
  text-align: center;
}

.page-desc {
  margin: 0 0 var(--space-2xl);
  font-size: 14px;
  color: #666666;
  text-align: center;
}

.features-section {
  background: #ffffff;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: var(--space-2xl);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
}

.feature-list {
  display: flex;
  flex-direction: column;
}

.feature-item {
  display: flex;
  align-items: center;
  padding: var(--space-lg) var(--space-lg);
  border-bottom: 1px solid #f0f0f0;
}

.feature-item:last-child {
  border-bottom: none;
}

.feature-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #333333;
  flex-shrink: 0;
}

.feature-info {
  flex: 1;
  margin-left: var(--space-md);
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.feature-name {
  font-size: 15px;
  font-weight: 500;
  color: #1a1a1a;
}

.feature-desc {
  font-size: 12px;
  color: #999999;
}

.feature-arrow {
  color: #cccccc;
  flex-shrink: 0;
}

.action-section {
  text-align: center;
}

.start-btn {
  width: 100%;
  height: 48px;
  font-size: 16px;
  font-weight: 500;
  border-radius: 24px;
  background: #1a1a1a;
  border-color: #1a1a1a;
  color: #ffffff;
}

.start-btn:hover {
  background: #333333;
  border-color: #333333;
}

.action-hint {
  font-size: 13px;
  color: #999999;
  margin-top: var(--space-md);
}
</style>
