<template>
  <div class="task-audit">
    <div class="audit-content">
      <el-tabs v-model="activeTab">
        <el-tab-pane label="待审核" name="pending">
          <div class="task-list" v-loading="loading">
            <div class="task-card" v-for="task in pendingTasks" :key="task.id">
              <div class="task-header">
                <div class="task-user">
                  <span class="username">{{ task.username }}</span>
                  <span class="time">{{ task.createdAt }}</span>
                </div>
                <el-tag type="warning" size="small">待审核</el-tag>
              </div>
              <div class="task-images">
                <div class="image-item" v-for="(img, idx) in task.images" :key="idx">
                  <img :src="img" alt="生成图片" />
                </div>
              </div>
              <div class="task-info">
                <p><strong>菜品：</strong>{{ task.dishName }}</p>
              </div>
              <div class="task-actions">
                <el-button type="danger" @click="rejectTask(task)">拒绝</el-button>
                <el-button type="success" @click="approveTask(task)">通过</el-button>
              </div>
            </div>
            <div class="empty-state" v-if="pendingTasks.length === 0 && !loading">
              <div class="empty-icon">
                <el-icon :size="48"><CircleCheck /></el-icon>
              </div>
              <p>暂无待审核任务</p>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="已通过" name="approved">
          <el-table :data="approvedTasks" style="width: 100%">
            <el-table-column prop="username" label="用户" width="120" />
            <el-table-column prop="dishName" label="菜品" />
            <el-table-column prop="approvedAt" label="通过时间" width="180" />
            <el-table-column prop="auditor" label="审核人" width="120" />
          </el-table>
        </el-tab-pane>

        <el-tab-pane label="已拒绝" name="rejected">
          <el-table :data="rejectedTasks" style="width: 100%">
            <el-table-column prop="username" label="用户" width="120" />
            <el-table-column prop="dishName" label="菜品" />
            <el-table-column prop="reason" label="拒绝原因" />
            <el-table-column prop="rejectedAt" label="拒绝时间" width="180" />
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { CircleCheck } from '@element-plus/icons-vue'
import { getPendingAuditTasks, auditTask, type PendingAuditTaskItem } from '@/api/business/masterpiece'

const activeTab = ref('pending')
const loading = ref(false)

interface Task {
  id: string
  username: string
  dishName: string
  images: string[]
  createdAt: string
  raw: PendingAuditTaskItem
}

const pendingTasks = ref<Task[]>([])
const approvedTasks = ref([
  { id: 1, username: 'user2', dishName: '宫保鸡丁', approvedAt: '2024-01-01 12:00', auditor: 'admin' }
])

const rejectedTasks = ref([
  { id: 1, username: 'user3', dishName: '麻婆豆腐', reason: '图片质量问题', rejectedAt: '2024-01-01 11:00' }
])

// 格式化时间
function formatTime(dateStr: string): string {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const minutes = Math.floor(diff / 60000)
  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  const hours = Math.floor(minutes / 60)
  if (hours < 24) return `${hours}小时前`
  const days = Math.floor(hours / 24)
  return `${days}天前`
}

// 获取待审核任务列表
async function fetchPendingTasks() {
  loading.value = true
  try {
    const res = await getPendingAuditTasks()
    pendingTasks.value = res.tasks.map((task: PendingAuditTaskItem) => ({
      id: task.id,
      username: '用户', // 后端暂未返回用户名
      dishName: task.dish_name,
      images: task.generated_images.length > 0 ? task.generated_images : (task.selected_images.length > 0 ? task.selected_images : []),
      createdAt: formatTime(task.created_at),
      raw: task
    }))
  } catch (error) {
    console.error('获取待审核任务失败:', error)
    ElMessage.error('获取待审核任务失败')
  } finally {
    loading.value = false
  }
}

// 通过任务
async function approveTask(task: Task) {
  try {
    await ElMessageBox.confirm('确认通过该任务?', '审核确认', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await auditTask(task.id, 'approve')
    ElMessage.success('任务已通过')
    pendingTasks.value = pendingTasks.value.filter(t => t.id !== task.id)
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('审核失败:', error)
      ElMessage.error('审核失败')
    }
  }
}

// 拒绝任务
async function rejectTask(task: Task) {
  try {
    await ElMessageBox.confirm('请输入拒绝原因:', '审核确认', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning',
      inputPlaceholder: '拒绝原因（选填）'
    }).then(async (reason) => {
      await auditTask(task.id, 'reject', reason as string)
      ElMessage.success('任务已拒绝')
      pendingTasks.value = pendingTasks.value.filter(t => t.id !== task.id)
    })
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('审核失败:', error)
      ElMessage.error('审核失败')
    }
  }
}

onMounted(() => {
  fetchPendingTasks()
})
</script>

<style scoped>
.task-audit {
  padding: 0;
}

.audit-content {
  background: var(--bg-surface);
  border-radius: 10px;
  padding: 20px;
  border: 1px solid var(--border-light);
}

.audit-content :deep(.el-tabs__item) {
  font-weight: 500;
}

.audit-content :deep(.el-tabs__item.is-active) {
  color: var(--color-text-primary);
}

.audit-content :deep(.el-tabs__active-bar) {
  background-color: var(--color-text-primary);
}

.task-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.task-card {
  border: 1px solid var(--border-light);
  border-radius: 10px;
  padding: 16px;
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.task-user {
  display: flex;
  align-items: center;
  gap: 12px;
}

.username {
  font-weight: 600;
  color: var(--color-text-primary);
  font-size: 14px;
}

.time {
  font-size: 13px;
  color: var(--color-text-secondary);
}

.task-images {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
  overflow-x: auto;
}

.image-item {
  width: 88px;
  height: 88px;
  flex-shrink: 0;
  border-radius: 8px;
  overflow: hidden;
}

.image-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.task-info {
  margin-bottom: 12px;
}

.task-info p {
  margin: 0 0 4px;
  font-size: 14px;
  color: var(--color-text-regular);
}

.task-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.empty-state {
  text-align: center;
  padding: 40px;
  color: var(--color-text-secondary);
}

.empty-icon {
  margin-bottom: 12px;
}
</style>
