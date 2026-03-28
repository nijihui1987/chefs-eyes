<template>
  <div class="finance-management">
    <!-- 页面标题 -->
    <div class="page-header">
      <div class="header-left">
        <h2>财务管理</h2>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-icon">
          <el-icon :size="24"><User /></el-icon>
        </div>
        <div class="stat-content">
          <span class="stat-label">总用户数</span>
          <span class="stat-value">{{ stats.totalUsers }}</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon balance">
          <el-icon :size="24"><Coin /></el-icon>
        </div>
        <div class="stat-content">
          <span class="stat-label">总余额</span>
          <span class="stat-value">{{ stats.totalBalance.toFixed(2) }}</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon recharge">
          <el-icon :size="24"><Plus /></el-icon>
        </div>
        <div class="stat-content">
          <span class="stat-label">今日充值</span>
          <span class="stat-value">{{ stats.todayRecharge.toFixed(2) }}</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon consume">
          <el-icon :size="24"><ShoppingCart /></el-icon>
        </div>
        <div class="stat-content">
          <span class="stat-label">今日消费</span>
          <span class="stat-value">{{ stats.todayConsume.toFixed(2) }}</span>
        </div>
      </div>
    </div>

    <!-- 主内容 Tabs -->
    <div class="content-tabs">
      <el-tabs v-model="activeTab">
        <!-- 用户余额 Tab -->
        <el-tab-pane label="用户余额" name="balances">
          <div class="tab-toolbar">
            <el-input
              v-model="balanceSearchKeyword"
              placeholder="搜索用户名"
              style="width: 240px"
              clearable
              @input="handleBalanceSearch"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            <el-button type="primary" @click="handleExportBalances">
              <el-icon><Download /></el-icon>
              导出
            </el-button>
          </div>

          <div class="content-card">
            <el-table v-loading="balanceLoading" :data="balanceList" style="width: 100%">
              <el-table-column prop="username" label="用户名" width="150" />
              <el-table-column prop="balance" label="余额" width="150">
                <template #default="{ row }">
                  <span class="balance-value">{{ row.balance?.toFixed(2) ?? '-' }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="created_at" label="注册时间" width="180">
                <template #default="{ row }">
                  {{ formatDate(row.created_at) }}
                </template>
              </el-table-column>
              <el-table-column label="操作" width="120" fixed="right">
                <template #default="{ row }">
                  <el-button type="primary" text size="small" @click="openAdjustDialog(row)">
                    调整
                  </el-button>
                </template>
              </el-table-column>
            </el-table>

            <div class="pagination-wrapper">
              <el-pagination
                v-model:current-page="balanceCurrentPage"
                v-model:page-size="balancePageSize"
                :total="balanceTotal"
                :page-sizes="[10, 20, 50, 100]"
                layout="total, sizes, prev, pager, next"
                @current-change="loadUserBalances"
                @size-change="handleBalanceSizeChange"
              />
            </div>
          </div>
        </el-tab-pane>

        <!-- 交易记录 Tab -->
        <el-tab-pane label="交易记录" name="transactions">
          <div class="tab-toolbar">
            <el-radio-group v-model="transactionType" @change="handleTransactionFilter">
              <el-radio-button label="">全部</el-radio-button>
              <el-radio-button label="recharge">充值</el-radio-button>
              <el-radio-button label="transfer_in">划拨收入</el-radio-button>
              <el-radio-button label="transfer_out">划拨支出</el-radio-button>
              <el-radio-button label="consume">消费</el-radio-button>
            </el-radio-group>
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              value-format="YYYY-MM-DD"
              style="margin-left: auto"
              @change="handleTransactionFilter"
            />
          </div>

          <div class="content-card">
            <el-table v-loading="transactionLoading" :data="transactionList" style="width: 100%">
              <el-table-column prop="created_at" label="时间" width="160">
                <template #default="{ row }">
                  {{ formatDateTime(row.created_at) }}
                </template>
              </el-table-column>
              <el-table-column prop="user_id" label="用户ID" width="100" />
              <el-table-column prop="type" label="类型" width="100">
                <template #default="{ row }">
                  <el-tag :type="getTransactionTagType(row.type)" size="small">
                    {{ getTransactionTypeName(row.type) }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="amount" label="金额" width="120">
                <template #default="{ row }">
                  <span :class="row.amount > 0 ? 'amount-positive' : 'amount-negative'">
                    {{ row.amount > 0 ? '+' : '' }}{{ row.amount.toFixed(2) }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="balance_after" label="余额变化" width="120">
                <template #default="{ row }">
                  <span class="balance-change">
                    {{ row.balance_after >= 0 ? '+' : '' }}{{ row.balance_after.toFixed(2) }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
            </el-table>

            <div class="pagination-wrapper">
              <el-pagination
                v-model:current-page="transactionCurrentPage"
                v-model:page-size="transactionPageSize"
                :total="transactionTotal"
                :page-sizes="[10, 20, 50, 100]"
                layout="total, sizes, prev, pager, next"
                @current-change="loadTransactions"
                @size-change="handleTransactionSizeChange"
              />
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>

    <!-- 调整余额弹窗 -->
    <el-dialog v-model="adjustDialogVisible" title="调整用户余额" width="420px">
      <div class="adjust-form">
        <div class="adjust-info">
          <p class="info-row">
            <span class="info-label">用户：</span>
            <span class="info-value">{{ adjustTarget?.username }}</span>
          </p>
          <p class="info-row">
            <span class="info-label">当前余额：</span>
            <span class="info-value">{{ adjustTarget?.balance?.toFixed(2) ?? '-' }}</span>
          </p>
        </div>

        <el-form ref="adjustFormRef" :model="adjustForm" :rules="adjustRules" label-width="80px">
          <el-form-item label="调整方式" prop="type">
            <el-radio-group v-model="adjustForm.type">
              <el-radio label="add">增加</el-radio>
              <el-radio label="subtract">减少</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="调整积分" prop="amount">
            <el-input-number
              v-model="adjustForm.amount"
              :min="1"
              :max="999999"
              placeholder="输入积分数量"
              style="width: 100%"
            />
          </el-form-item>
          <el-form-item label="原因" prop="reason">
            <el-input
              v-model="adjustForm.reason"
              type="textarea"
              :rows="3"
              placeholder="请输入调整原因"
            />
          </el-form-item>
        </el-form>
      </div>
      <template #footer>
        <el-button @click="adjustDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="adjustLoading" @click="handleAdjustConfirm">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { Search, Download, User, Coin, Plus, ShoppingCart } from '@element-plus/icons-vue'
import {
  getAllUserBalances,
  adjustUserBalance,
  getAllTransactions,
  getTransactionTypeName,
  type UserBalance,
  type Transaction
} from '@/api/business/billing'

// 当前激活的 Tab
const activeTab = ref('balances')

// ==================== 统计数据 ====================
const stats = reactive({
  totalUsers: 0,
  totalBalance: 0,
  todayRecharge: 0,
  todayConsume: 0
})

// ==================== 用户余额 ====================
const balanceSearchKeyword = ref('')
const balanceList = ref<UserBalance[]>([])
const balanceLoading = ref(false)
const balanceCurrentPage = ref(1)
const balancePageSize = ref(20)
const balanceTotal = ref(0)

async function loadUserBalances() {
  balanceLoading.value = true
  try {
    const data = await getAllUserBalances(
      balanceCurrentPage.value,
      balancePageSize.value,
      balanceSearchKeyword.value || undefined
    )
    if (data) {
      balanceList.value = data.users
      balanceTotal.value = data.total
    }
  } finally {
    balanceLoading.value = false
  }
}

function handleBalanceSearch() {
  balanceCurrentPage.value = 1
  loadUserBalances()
}

function handleBalanceSizeChange() {
  balanceCurrentPage.value = 1
  loadUserBalances()
}

function handleExportBalances() {
  // 导出功能 - 暂未实现
  ElMessage.info('导出功能开发中')
}

// ==================== 交易记录 ====================
const transactionType = ref('')
const dateRange = ref<[string, string] | null>(null)
const transactionList = ref<Transaction[]>([])
const transactionLoading = ref(false)
const transactionCurrentPage = ref(1)
const transactionPageSize = ref(20)
const transactionTotal = ref(0)

async function loadTransactions() {
  transactionLoading.value = true
  try {
    const data = await getAllTransactions({
      page: transactionCurrentPage.value,
      page_size: transactionPageSize.value,
      type: transactionType.value || undefined,
      start_date: dateRange.value?.[0],
      end_date: dateRange.value?.[1]
    })
    if (data) {
      transactionList.value = data.records
      transactionTotal.value = data.total
    }
  } finally {
    transactionLoading.value = false
  }
}

function handleTransactionFilter() {
  transactionCurrentPage.value = 1
  loadTransactions()
}

function handleTransactionSizeChange() {
  transactionCurrentPage.value = 1
  loadTransactions()
}

// ==================== 调整余额弹窗 ====================
const adjustDialogVisible = ref(false)
const adjustTarget = ref<UserBalance | null>(null)
const adjustFormRef = ref<FormInstance>()
const adjustLoading = ref(false)

const adjustForm = reactive({
  type: 'add' as 'add' | 'subtract',
  amount: 0,
  reason: ''
})

const adjustRules: FormRules = {
  type: [{ required: true, message: '请选择调整方式', trigger: 'change' }],
  amount: [{ required: true, message: '请输入调整积分', trigger: 'blur' }],
  reason: [{ required: true, message: '请输入调整原因', trigger: 'blur' }]
}

function openAdjustDialog(row: UserBalance) {
  adjustTarget.value = row
  adjustForm.type = 'add'
  adjustForm.amount = 0
  adjustForm.reason = ''
  adjustDialogVisible.value = true
}

async function handleAdjustConfirm() {
  if (!adjustFormRef.value) return

  await adjustFormRef.value.validate(async (valid) => {
    if (!valid) return

    if (!adjustTarget.value || !adjustForm.amount || adjustForm.amount <= 0) {
      ElMessage.warning('请输入有效的调整积分')
      return
    }

    adjustLoading.value = true
    try {
      const result = await adjustUserBalance(
        adjustTarget.value.user_id,
        adjustForm.amount,
        adjustForm.type,
        adjustForm.reason
      )
      if (result && result.success) {
        ElMessage.success('调整成功')
        adjustDialogVisible.value = false
        loadUserBalances()
        loadTransactions()
      }
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '调整失败')
    } finally {
      adjustLoading.value = false
    }
  })
}

// ==================== 工具函数 ====================
function getTransactionTagType(type: string): string {
  const typeMap: Record<string, string> = {
    recharge: 'success',
    transfer_in: 'primary',
    transfer_out: 'warning',
    consume: 'info'
  }
  return typeMap[type] || 'info'
}

function formatDate(dateStr: string): string {
  if (!dateStr) return '-'
  return dateStr.split('T')[0]
}

function formatDateTime(dateStr: string): string {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

async function loadStats() {
  // 加载统计数据
  try {
    const [balanceData, transactionData] = await Promise.all([
      getAllUserBalances(1, 1),
      getAllTransactions({ page: 1, page_size: 100 })
    ])

    if (balanceData) {
      stats.totalUsers = balanceData.total
      // 计算总余额（需要遍历所有用户，这里用第一页数据估算）
      stats.totalBalance = balanceData.users.reduce((sum, user) => sum + (user.balance || 0), 0)
    }

    if (transactionData) {
      const today = new Date().toISOString().split('T')[0]
      stats.todayRecharge = transactionData.records
        .filter(t => t.type === 'recharge' && t.created_at.startsWith(today))
        .reduce((sum, t) => sum + t.amount, 0)
      stats.todayConsume = transactionData.records
        .filter(t => t.type === 'consume' && t.created_at.startsWith(today))
        .reduce((sum, t) => sum + Math.abs(t.amount), 0)
    }
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
}

onMounted(() => {
  loadUserBalances()
  loadTransactions()
  loadStats()
})
</script>

<style scoped>
.finance-management {
  padding: 0;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.header-left h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: var(--color-text-primary);
}

/* 统计卡片 */
.stats-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: var(--bg-surface);
  border-radius: 12px;
  border: 1px solid var(--border-light);
}

.stat-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: var(--bg-page);
  color: var(--color-text-primary);
}

.stat-icon.balance {
  background: rgba(64, 158, 255, 0.1);
  color: var(--color-primary);
}

.stat-icon.recharge {
  background: rgba(103, 194, 58, 0.1);
  color: var(--color-success);
}

.stat-icon.consume {
  background: rgba(245, 108, 108, 0.1);
  color: var(--color-danger);
}

.stat-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-label {
  font-size: 13px;
  color: var(--color-text-secondary);
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
  color: var(--color-text-primary);
  font-family: 'SF Mono', Monaco, monospace;
}

/* Tabs 内容 */
.content-tabs {
  background: var(--bg-surface);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid var(--border-light);
}

.tab-toolbar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.content-tabs :deep(.el-tabs__item) {
  font-weight: 500;
}

.content-tabs :deep(.el-tabs__item.is-active) {
  color: var(--color-text-primary);
}

.content-tabs :deep(.el-tabs__active-bar) {
  background-color: var(--color-text-primary);
}

.content-card {
  background: var(--bg-surface);
}

.content-card :deep(.el-table th) {
  background: var(--bg-page);
  color: var(--color-text-regular);
  font-weight: 500;
  font-size: 13px;
  padding: 12px 0;
}

.content-card :deep(.el-table td) {
  padding: 12px 0;
  font-size: 14px;
  color: var(--color-text-primary);
}

.pagination-wrapper {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.pagination-wrapper :deep(.el-pagination) {
  --el-pagination-button-bg-color: var(--bg-page);
  --el-pagination-hover-color: var(--color-text-primary);
}

/* 金额样式 */
.balance-value {
  font-weight: 500;
  font-family: 'SF Mono', Monaco, monospace;
}

.amount-positive {
  color: var(--color-success);
  font-weight: 500;
  font-family: 'SF Mono', Monaco, monospace;
}

.amount-negative {
  color: var(--color-danger);
  font-weight: 500;
  font-family: 'SF Mono', Monaco, monospace;
}

.balance-change {
  color: var(--color-text-secondary);
  font-family: 'SF Mono', Monaco, monospace;
}

/* 调整余额弹窗 */
.adjust-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.adjust-info {
  padding: 16px;
  background: var(--bg-page);
  border-radius: 8px;
}

.info-row {
  display: flex;
  align-items: center;
  margin: 0 0 8px;
  font-size: 14px;
}

.info-row:last-child {
  margin-bottom: 0;
}

.info-label {
  color: var(--color-text-secondary);
  width: 70px;
}

.info-value {
  color: var(--color-text-primary);
  font-weight: 500;
}
</style>
