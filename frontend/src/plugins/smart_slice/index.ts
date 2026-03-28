// 智能成片插件
// Plugin entry point

export { default as SmartSliceIndex } from './pages/Index.vue'

// 导出组件
export { default as Upload } from './components/Upload.vue'
export { default as RecognitionResult } from './components/RecognitionResult.vue'
export { default as BackgroundSelector } from './components/BackgroundSelector.vue'
export { default as GenerationResult } from './components/GenerationResult.vue'

// 导出类型
export * from './types'

// 导出 API
export * from './api/masterpiece'

// 导出 composables
export { useTask, usePolling } from './composables/useTask'
