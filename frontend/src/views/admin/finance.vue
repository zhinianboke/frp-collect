<template>
  <div class="page-container" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <div class="page-header">
      <h1 class="page-title">财务管理</h1>
      <p class="page-description">管理订单和余额明细</p>
    </div>

    <!-- 财务统计 -->
    <div class="stats-section">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-card class="stats-card">
            <div class="stats-content">
              <div class="stats-value">¥{{ formatMoney(stats.total_revenue) }}</div>
              <div class="stats-label">总收入</div>
            </div>
            <el-icon class="stats-icon revenue"><Money /></el-icon>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stats-card">
            <div class="stats-content">
              <div class="stats-value">¥{{ formatMoney(stats.month_revenue) }}</div>
              <div class="stats-label">本月收入</div>
            </div>
            <el-icon class="stats-icon month"><TrendCharts /></el-icon>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stats-card">
            <div class="stats-content">
              <div class="stats-value">{{ stats.total_orders }}</div>
              <div class="stats-label">总订单数</div>
            </div>
            <el-icon class="stats-icon orders"><Document /></el-icon>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stats-card">
            <div class="stats-content">
              <div class="stats-value">¥{{ formatMoney(stats.pending_amount) }}</div>
              <div class="stats-label">待收金额</div>
            </div>
            <el-icon class="stats-icon pending"><Clock /></el-icon>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 选项卡 -->
    <div class="tabs-section">
      <el-tabs v-model="activeTab">
        <el-tab-pane label="收入明细" name="income">
          <div class="search-container">
            <el-form :model="incomeSearchForm" inline>
              <el-form-item label="时间范围">
                <el-date-picker
                  v-model="incomeSearchForm.dateRange"
                  type="daterange"
                  range-separator="至"
                  start-placeholder="开始日期"
                  end-placeholder="结束日期"
                  format="YYYY-MM-DD"
                  value-format="YYYY-MM-DD"
                />
              </el-form-item>
              <el-form-item label="支付方式">
                <el-select v-model="incomeSearchForm.payment_method" placeholder="请选择支付方式" clearable style="width: 150px">
                  <el-option label="支付宝" value="alipay" />
                  <el-option label="微信支付" value="wechat" />
                  <el-option label="银行卡" value="bank" />
                  <el-option label="PayPal" value="paypal" />
                </el-select>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="loadIncomeList">
                  <el-icon><Search /></el-icon>
                  搜索
                </el-button>
                <el-button @click="exportIncome">
                  <el-icon><Download /></el-icon>
                  导出
                </el-button>
              </el-form-item>
            </el-form>
          </div>

          <el-table
            v-loading="incomeLoading"
            :data="incomeList"
            stripe
            style="width: 100%"
          >
            <template #empty>
              <el-empty description="暂无收入数据" />
            </template>
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="order_no" label="订单号" width="220" />
            <el-table-column prop="user_name" label="用户" />
            <el-table-column prop="amount" label="金额">
              <template #default="{ row }">
                ¥{{ row.amount?.toFixed(2) || '0.00' }}
              </template>
            </el-table-column>
            <el-table-column prop="payment_method" label="支付方式">
              <template #default="{ row }">
                <el-tag :type="getPaymentMethodType(row.payment_method)">
                  {{ getPaymentMethodText(row.payment_method) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="收入时间">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态">
              <template #default="{ row }">
                <el-tag :type="getStatusTagType(row.status)">
                  {{ getStatusText(row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="server_name" label="服务器" />
          </el-table>

          <div class="pagination-container">
            <el-pagination
              v-model:current-page="incomePagination.page"
              v-model:page-size="incomePagination.pageSize"
              :total="incomePagination.total"
              :page-sizes="[10, 20, 50, 100]"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="loadIncomeList"
              @current-change="loadIncomeList"
            />
          </div>
        </el-tab-pane>

        <el-tab-pane label="余额明细" name="balance">
          <div class="search-container">
            <el-form :model="balanceSearchForm" inline>
              <el-form-item label="用户">
                <el-select v-model="balanceSearchForm.user_id" placeholder="请选择用户" clearable style="width: 150px">
                  <el-option
                    v-for="user in userList"
                    :key="user.id"
                    :label="user.username"
                    :value="user.id"
                  />
                </el-select>
              </el-form-item>
              <el-form-item label="变动类型">
                <el-select v-model="balanceSearchForm.type" placeholder="请选择类型" clearable style="width: 120px">
                  <el-option label="充值" value="recharge" />
                  <el-option label="消费" value="consume" />
                  <el-option label="退款" value="refund" />
                </el-select>
              </el-form-item>
              <el-form-item label="时间范围">
                <el-date-picker
                  v-model="balanceSearchForm.dateRange"
                  type="daterange"
                  range-separator="至"
                  start-placeholder="开始日期"
                  end-placeholder="结束日期"
                  format="YYYY-MM-DD"
                  value-format="YYYY-MM-DD"
                />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="loadBalanceList">
                  <el-icon><Search /></el-icon>
                  搜索
                </el-button>
                <el-button @click="exportBalance">
                  <el-icon><Download /></el-icon>
                  导出
                </el-button>
              </el-form-item>
            </el-form>
          </div>

          <el-table
            v-loading="balanceLoading"
            :data="balanceList"
            stripe
            style="width: 100%"
          >
            <template #empty>
              <el-empty description="暂无余额变动数据" />
            </template>
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="user_name" label="用户" />
            <el-table-column prop="type" label="变动类型">
              <template #default="{ row }">
                <el-tag :type="getBalanceTypeTagType(row.type)">
                  {{ getBalanceTypeText(row.type) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="amount" label="变动金额">
              <template #default="{ row }">
                <span :class="{ 'positive': row.amount > 0, 'negative': row.amount < 0 }">
                  {{ row.amount > 0 ? '+' : '' }}¥{{ row.amount?.toFixed(2) || '0.00' }}
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="balance_after" label="变动后余额">
              <template #default="{ row }">
                ¥{{ row.balance_after?.toFixed(2) || '0.00' }}
              </template>
            </el-table-column>
            <el-table-column prop="description" label="说明" />
            <el-table-column prop="created_at" label="变动时间">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
          </el-table>

          <div class="pagination-container">
            <el-pagination
              v-model:current-page="balancePagination.page"
              v-model:page-size="balancePagination.pageSize"
              :total="balancePagination.total"
              :page-sizes="[10, 20, 50, 100]"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="loadBalanceList"
              @current-change="loadBalanceList"
            />
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Money, TrendCharts, Document, Clock, Search, Download } from '@element-plus/icons-vue'
import { formatDate } from '@/utils'
import { getOrders } from '@/api/orders'
import { getBalanceLogs, getManagedUsers } from '@/api/users'

// 加载状态
const loading = ref(false)

// 响应式数据
const activeTab = ref('income')
const incomeLoading = ref(false)
const balanceLoading = ref(false)
const incomeList = ref([])
const balanceList = ref([])
const userList = ref([])

// 统计数据
const stats = reactive({
  total_revenue: 125680.50,
  month_revenue: 18950.00,
  total_orders: 1256,
  pending_amount: 3250.00
})

// 搜索表单
const incomeSearchForm = reactive({
  dateRange: [],
  payment_method: ''
})

const balanceSearchForm = reactive({
  user_id: '',
  type: '',
  dateRange: []
})

// 分页
const incomePagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const balancePagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 模拟数据
const mockIncomeData = [
  {
    id: 1,
    order_no: 'ORD20240115001',
    user_name: '张三',
    amount: 299.00,
    payment_method: 'alipay',
    status: 'completed',
    created_at: '2024-01-15T10:30:00Z'
  },
  {
    id: 2,
    order_no: 'ORD20240115002',
    user_name: '李四',
    amount: 599.00,
    payment_method: 'wechat',
    status: 'completed',
    created_at: '2024-01-15T14:20:00Z'
  }
]

const mockBalanceData = [
  {
    id: 1,
    user_name: '张三',
    type: 'recharge',
    amount: 500.00,
    balance_after: 1200.00,
    description: '支付宝充值',
    created_at: '2024-01-15T10:30:00Z'
  },
  {
    id: 2,
    user_name: '张三',
    type: 'consume',
    amount: -299.00,
    balance_after: 901.00,
    description: '购买服务器套餐',
    created_at: '2024-01-15T11:00:00Z'
  }
]

// 加载收入列表
const loadIncomeList = async () => {
  try {
    incomeLoading.value = true
    
    // 构建请求参数
    const params: any = {
      skip: (incomePagination.page - 1) * incomePagination.pageSize,
      limit: incomePagination.pageSize,
      status: 'paid'  // 只显示已支付的订单作为收入
    }
    
    // 如果选择了时间范围
    if (incomeSearchForm.dateRange && incomeSearchForm.dateRange.length === 2) {
      params.start_date = incomeSearchForm.dateRange[0]
      params.end_date = incomeSearchForm.dateRange[1]
    }
    
    // 如果选择了支付方式
    if (incomeSearchForm.payment_method) {
      params.payment_method = incomeSearchForm.payment_method
    }
    
    console.log('\uD83D\uDCCA 请求参数:', params)
    
    // 调用后端API获取订单列表（后端已按时间倒序排列）
    const response = await getOrders(params)
    
    console.log('✅ API返回数据:', response)
    
    if (response && response.items) {
      // 转换订单数据为收入明细格式
      incomeList.value = response.items.map((order: any) => ({
        id: order.id,
        order_no: order.order_no,
        user_name: order.username || '未知用户',
        server_name: order.server_name || '未知服务器',
        amount: order.amount,
        payment_method: order.payment_method || 'balance',
        status: order.status,
        created_at: order.paid_at || order.created_at  // 使用支付时间，如果没有则使用创建时间
      }))
      
      incomePagination.total = response.total
      
      console.log('✅ 收入列表加载成功，共', response.total, '条数据')
    } else {
      incomeList.value = []
      incomePagination.total = 0
    }
  } catch (error: any) {
    console.error('❌ 加载收入列表失败:', error)
    const errorMsg = error.response?.data?.detail || error.message || '加载收入列表失败'
    ElMessage.error(errorMsg)
    incomeList.value = []
    incomePagination.total = 0
  } finally {
    incomeLoading.value = false
  }
}

// 加载余额列表
const loadBalanceList = async () => {
  try {
    balanceLoading.value = true
    
    // 构建请求参数
    const params: any = {
      skip: (balancePagination.page - 1) * balancePagination.pageSize,
      limit: balancePagination.pageSize
    }
    
    // 如果选择了用户
    if (balanceSearchForm.user_id) {
      params.user_id = balanceSearchForm.user_id
    }
    
    // 如果选择了变动类型
    if (balanceSearchForm.type) {
      params.type = balanceSearchForm.type
    }
    
    // 如果选择了时间范围
    if (balanceSearchForm.dateRange && balanceSearchForm.dateRange.length === 2) {
      params.start_date = balanceSearchForm.dateRange[0]
      params.end_date = balanceSearchForm.dateRange[1]
    }
    
    console.log('\uD83D\uDCCA 请求参数:', params)
    
    // 调用后端API获取余额变动列表（后端已按时间倒序排列）
    const response = await getBalanceLogs(params)
    
    console.log('✅ API返回数据:', response)
    
    if (response && response.items) {
      balanceList.value = response.items.map((log: any) => {
        // 根据类型确定金额正负
        let displayAmount = log.amount
        if (log.type === 'consume' || log.type === 'deduct') {
          displayAmount = -Math.abs(log.amount)
        } else {
          displayAmount = Math.abs(log.amount)
        }
        
        return {
          id: log.id,
          user_name: log.username || '未知用户',
          type: log.type,
          amount: displayAmount,
          balance_after: log.balance_after,
          description: log.description || '',
          created_at: log.created_at
        }
      })
      
      balancePagination.total = response.total
      
      console.log('✅ 余额列表加载成功，共', response.total, '条数据')
    } else {
      balanceList.value = []
      balancePagination.total = 0
    }
  } catch (error: any) {
    console.error('❌ 加载余额列表失败:', error)
    const errorMsg = error.response?.data?.detail || error.message || '加载余额列表失败'
    ElMessage.error(errorMsg)
    balanceList.value = []
    balancePagination.total = 0
  } finally {
    balanceLoading.value = false
  }
}

// 导出收入数据
const exportIncome = () => {
  ElMessage.success('收入数据导出功能开发中')
}

// 导出余额数据
const exportBalance = () => {
  ElMessage.success('余额数据导出功能开发中')
}

// 格式化金额
const formatMoney = (amount: number) => {
  return amount?.toLocaleString('zh-CN', { minimumFractionDigits: 2 }) || '0.00'
}

// 获取支付方式标签类型
const getPaymentMethodType = (method: string) => {
  const typeMap: Record<string, string> = {
    alipay: 'warning',
    wechat: 'success',
    bank: 'info',
    paypal: 'info'
  }
  return typeMap[method] || 'info'
}

// 获取支付方式文本
const getPaymentMethodText = (method: string) => {
  const textMap: Record<string, string> = {
    alipay: '支付宝',
    wechat: '微信支付',
    bank: '银行卡',
    paypal: 'PayPal'
  }
  return textMap[method] || '未知'
}

// 获取状态标签类型
const getStatusTagType = (status: string) => {
  const typeMap: Record<string, string> = {
    completed: 'success',
    pending: 'warning',
    failed: 'danger'
  }
  return typeMap[status] || 'info'
}

// 获取状态文本
const getStatusText = (status: string) => {
  const textMap: Record<string, string> = {
    completed: '已完成',
    pending: '处理中',
    failed: '失败',
    paid: '已支付',
    cancelled: '已取消',
    refunded: '已退款'
  }
  return textMap[status] || '未知'
}

// 获取余额变动类型标签类型
const getBalanceTypeTagType = (type: string) => {
  const typeMap: Record<string, string> = {
    recharge: 'success',
    consume: 'warning',
    refund: 'info',
    reward: 'success',
    deduct: 'danger'
  }
  return typeMap[type] || 'info'
}

// 获取余额变动类型文本
const getBalanceTypeText = (type: string) => {
  const textMap: Record<string, string> = {
    recharge: '充值',
    consume: '消费',
    refund: '退款',
    reward: '奖励',
    deduct: '扣除'
  }
  return textMap[type] || '未知'
}

// 加载用户列表（用于筛选）
const loadUserList = async () => {
  try {
    const response = await getManagedUsers({ page: 1, page_size: 1000 })
    if (response && response.items) {
      userList.value = response.items
    }
  } catch (error) {
    console.error('加载用户列表失败:', error)
  }
}

// 初始化
onMounted(() => {
  loadUserList()
  loadIncomeList()
  loadBalanceList()
})
</script>

<style scoped>
.stats-section {
  margin-bottom: 30px;
}

.stats-card {
  position: relative;
  overflow: hidden;
}

.stats-content {
  padding: 10px 0;
}

.stats-value {
  font-size: 28px;
  font-weight: bold;
  color: var(--el-text-color-primary);
  margin-bottom: 5px;
}

.stats-label {
  font-size: 14px;
  color: var(--el-text-color-regular);
}

.stats-icon {
  position: absolute;
  right: 20px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 40px;
  opacity: 0.3;
}

.stats-icon.revenue {
  color: #67c23a;
}

.stats-icon.month {
  color: #409eff;
}

.stats-icon.orders {
  color: #e6a23c;
}

.stats-icon.pending {
  color: #f56c6c;
}

.tabs-section {
  margin-top: 20px;
}

.positive {
  color: #67c23a;
  font-weight: bold;
}

.negative {
  color: #f56c6c;
  font-weight: bold;
}

/* 页面加载遮罩样式 */
.page-container {
  position: relative;
  min-height: 400px;
}
</style>
