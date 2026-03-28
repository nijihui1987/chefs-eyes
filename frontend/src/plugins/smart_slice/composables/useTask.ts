import { ref, watch, onUnmounted } from 'vue'
import type { Ref } from 'vue'
import { getSmartSliceTask } from '../api/masterpiece'
import type { SmartSliceTask } from '../types'

export interface UseTaskOptions {
  pollingInterval?: number
  timeout?: number
  onSuccess?: (task: SmartSliceTask) => void
  onError?: (error: any) => void
  onStatusChange?: (status: string) => void
}

export interface UseTaskReturn {
  task: Ref<SmartSliceTask | null>
  isLoading: Ref<boolean>
  error: Ref<Error | null>
  isPolling: Ref<boolean>
  startPolling: () => void
  stopPolling: () => void
  refresh: () => Promise<void>
}

/**
 * 任务状态轮询 hook
 * @param taskId - 任务 ID（可以是 ref 或直接的值）
 * @param options - 配置选项
 */
export function useTask(
  taskId: Ref<string | null>,
  options: UseTaskOptions = {}
): UseTaskReturn {
  const {
    pollingInterval = 3000,
    timeout = 10 * 60 * 1000, // 默认 10 分钟超时
    onSuccess,
    onError,
    onStatusChange
  } = options

  const task = ref<SmartSliceTask | null>(null)
  const isLoading = ref(false)
  const error = ref<Error | null>(null)
  const isPolling = ref(false)

  let pollingTimer: ReturnType<typeof setTimeout> | null = null
  let pollingStartTime = 0
  let lastStatus: string | null = null

  // 获取任务详情
  async function fetchTask(): Promise<void> {
    if (!taskId.value) return

    isLoading.value = true
    error.value = null

    try {
      const data = await getSmartSliceTask(taskId.value)
      task.value = data

      // 通知状态变化
      if (lastStatus !== data.status) {
        lastStatus = data.status
        onStatusChange?.(data.status)
      }

      // 检查是否完成（成功或失败）
      if (data.status === 'done' || data.status === 'failed') {
        stopPolling()
        onSuccess?.(data)
        return
      }

      // 检查超时
      if (Date.now() - pollingStartTime > timeout) {
        stopPolling()
        error.value = new Error('任务轮询超时')
        onError?.(error.value)
        return
      }
    } catch (e) {
      error.value = e instanceof Error ? e : new Error(String(e))
      onError?.(error.value)
    } finally {
      isLoading.value = false
    }
  }

  // 开始轮询
  function startPolling(): void {
    if (isPolling.value) return
    if (!taskId.value) return

    isPolling.value = true
    pollingStartTime = Date.now()
    lastStatus = null

    // 立即获取一次
    fetchTask()

    // 设置轮询定时器
    pollingTimer = setTimeout(function poll() {
      if (!isPolling.value) return
      fetchTask()
      pollingTimer = setTimeout(poll, pollingInterval + Math.random() * 2000)
    }, pollingInterval)
  }

  // 停止轮询
  function stopPolling(): void {
    isPolling.value = false
    if (pollingTimer) {
      clearTimeout(pollingTimer)
      pollingTimer = null
    }
  }

  // 手动刷新
  async function refresh(): Promise<void> {
    await fetchTask()
  }

  // 监听 taskId 变化
  watch(taskId, (newId) => {
    if (newId) {
      task.value = null
      startPolling()
    } else {
      stopPolling()
      task.value = null
    }
  })

  // 组件卸载时清理
  onUnmounted(() => {
    stopPolling()
  })

  return {
    task,
    isLoading,
    error,
    isPolling,
    startPolling,
    stopPolling,
    refresh
  }
}

/**
 * 轮询 hook（独立的轮询逻辑）
 */
export function usePolling(
  fetchFn: () => Promise<void>,
  interval: number = 3000
) {
  const isPolling = ref(false)
  let timer: ReturnType<typeof setTimeout> | null = null

  function start(): void {
    if (isPolling.value) return
    isPolling.value = true
    runPoll()
  }

  function stop(): void {
    isPolling.value = false
    if (timer) {
      clearTimeout(timer)
      timer = null
    }
  }

  async function runPoll(): Promise<void> {
    if (!isPolling.value) return
    await fetchFn()
    timer = setTimeout(runPoll, interval + Math.random() * 2000)
  }

  onUnmounted(() => {
    stop()
  })

  return {
    isPolling,
    start,
    stop
  }
}
