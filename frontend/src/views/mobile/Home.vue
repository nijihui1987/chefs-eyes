<template>
  <div class="mobile-home">
    <main class="home-content">
      <!-- Hero 区域 -->
      <section class="hero-section">
        <h1 class="hero-title">
          <span class="hero-line">让每一道菜</span>
          <span class="hero-line accent">都成为作品</span>
        </h1>
        <p class="hero-subtitle">一键将随手拍的菜品图<br/>转化为摄影级营销素材</p>
      </section>

      <!-- 功能入口 -->
      <section class="features-section">
        <router-link
          v-for="feature in visibleFeatures"
          :key="feature.id"
          :to="feature.status === 'blocked' ? '#' : feature.path"
          class="feature-item"
          :class="{
            'feature-item--blocked': feature.status === 'blocked'
          }"
          @click.prevent="feature.status === 'blocked' ? null : null"
        >
          <div class="feature-icon">
            <svg v-if="feature.status === 'blocked'" width="20" height="20" viewBox="0 0 24 24" fill="none">
              <rect x="3" y="11" width="18" height="11" rx="2" stroke="currentColor" stroke-width="1.5"/>
              <path d="M7 11V7a5 5 0 0110 0v4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
            <svg v-else width="20" height="20" viewBox="0 0 24 24" fill="none">
              <path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>
            </svg>
          </div>
          <div class="feature-text">
            <span class="feature-name">{{ feature.title }}</span>
            <span class="feature-desc">{{ feature.status === 'blocked' ? feature.blockedText : feature.desc }}</span>
          </div>
          <div class="feature-arrow" v-if="feature.status !== 'blocked'">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
              <path d="M9 18L15 12L9 6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
        </router-link>
      </section>

      <!-- 底部留白 -->
      <div class="bottom-space"></div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useFeatureStore } from '@/stores/feature'

const featureStore = useFeatureStore()

const visibleFeatures = computed(() => {
  return featureStore.getUserFeatures()
})

onMounted(() => {
  featureStore.loadFeatures()
})
</script>

<style scoped>
.mobile-home {
  min-height: 100vh;
  background: #f5f5f5;
}

.home-content {
  padding: 0 var(--space-xl);
  max-width: 600px;
  margin: 0 auto;
}

/* ==================== Hero 区域 ==================== */

.hero-section {
  padding: 60px 0 40px;
}

.hero-title {
  margin: 0 0 16px;
  font-size: 28px;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: -0.02em;
  display: flex;
  flex-direction: column;
}

.hero-line {
  display: block;
  color: #1a1a1a;
}

.hero-line.accent {
  color: #1a1a1a;
}

.hero-subtitle {
  margin: 0;
  font-size: 14px;
  color: #666666;
  line-height: 1.7;
}

/* ==================== 功能列表 ==================== */

.features-section {
  background: #ffffff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}

.feature-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 16px;
  border-bottom: 1px solid #f0f0f0;
  text-decoration: none;
  color: inherit;
  transition: background 0.15s ease;
}

.feature-item:last-child {
  border-bottom: none;
}

.feature-item:active {
  background: #f5f5f5;
}

.feature-item--vip .feature-icon {
  background: #1a1a1a;
  color: #ffffff;
}

.feature-item--blocked {
  opacity: 0.5;
  cursor: not-allowed;
}

.feature-item--blocked .feature-icon {
  background: #f0f0f0;
  color: #999999;
}

.feature-item--blocked .feature-name {
  color: #999999;
}

.feature-item--blocked .feature-desc {
  color: #cccccc;
}

.feature-icon {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  background: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #333333;
  flex-shrink: 0;
}

.feature-text {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 4px;
  margin-left: 14px;
}

.feature-name {
  font-size: 17px;
  font-weight: 600;
  color: #1a1a1a;
  line-height: 1.2;
}

.feature-desc {
  font-size: 12px;
  color: #999999;
  line-height: 1.3;
}

.feature-arrow {
  color: #cccccc;
  flex-shrink: 0;
}

/* ==================== 底部留白 ==================== */

.bottom-space {
  height: 40px;
}
</style>
