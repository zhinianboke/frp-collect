<template>
  <div class="orders-container" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <div class="page-header">
      <h1 class="page-title">订单管理</h1>
      <el-button type="primary" @click="showCreateDialog" v-if="isAdmin">
        <el-icon><Plus /></el-icon>
        新建订单
      </el-button>
    </div>

    <!-- 搜索筛选 -->
    <el-card class="search-card">
      <el-form :model="searchForm" inline>
        <el-form-item label="订单号">
          <el-input
            v-model="searchForm.order_no"
            placeholder="请输入订单号"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="用户名" v-if="isAdmin">
          <el-input
            v-model="searchForm.username"
            placeholder="请输入用户名"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="订单状态">
          <el-select v-model="searchForm.status" placeholder="请选择状态" clearable style="width: 120px">
            <el-option label="待支付" value="pending" />
            <el-option label="已支付" value="paid" />
            <el-option label="已取消" value="cancelled" />
            <el-option label="已退款" value="refunded" />
          </el-select>
        </el-form-item>
        <el-form-item label="创建时间">
          <el-date-picker
            v-model="searchForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 订单列表 -->
    <el-card class="table-card">
      <el-table
        :data="orderList"
        v-loading="loading"
        stripe
        style="width: 100%"
      >
        <template #empty>
          <el-empty description="暂无订单数据" />
        </template>
        <el-table-column prop="order_no" label="订单号" width="180" />
        <el-table-column prop="username" label="用户" width="120" v-if="isAdmin" />
        <el-table-column prop="server_name" label="服务器" min-width="150" />
        <el-table-column prop="amount" label="金额" width="100">
          <template #default="{ row }">
            <span class="amount">¥{{ row.amount?.toFixed(2) || '0.00' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="duration" label="时长" width="100">
          <template #default="{ row }">
            {{ row.duration }}个月
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="payment_method" label="支付方式" width="120">
          <template #default="{ row }">
            {{ getPaymentMethodText(row.payment_method) }}
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="expire_at" label="到期时间" width="160">
          <template #default="{ row }">
            {{ formatDate(row.expire_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleView(row)">
              查看
            </el-button>
            <el-button
              v-if="row.status === 'pending'"
              size="small"
              type="primary"
              @click="handlePay(row)"
            >
              支付
            </el-button>
            <el-button
              v-if="row.status === 'paid' && isAdmin"
              size="small"
              type="warning"
              @click="handleRefund(row)"
            >
              退款
            </el-button>
            <el-button
              v-if="row.status === 'pending'"
              size="small"
              type="danger"
              @click="handleCancel(row)"
            >
              取消
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.size"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 新建订单对话框 -->
    <el-dialog
      v-model="createDialogVisible"
      title="新建订单"
      width="600px"
      @close="resetCreateForm"
    >
      <el-form
        ref="createFormRef"
        :model="createForm"
        :rules="createRules"
        label-width="100px"
      >
        <el-form-item label="选择服务器" prop="server_id">
          <el-select
            v-model="createForm.server_id"
            placeholder="请选择服务器"
            style="width: 100%"
            @change="handleServerChange"
          >
            <el-option
              v-for="server in serverList"
              :key="server.id"
              :label="`${server.name} (${server.location})`"
              :value="server.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="购买时长" prop="duration">
          <el-select v-model="createForm.duration" placeholder="请选择时长" style="width: 100%">
            <el-option label="1个月" :value="1" />
            <el-option label="3个月" :value="3" />
            <el-option label="6个月" :value="6" />
            <el-option label="12个月" :value="12" />
          </el-select>
        </el-form-item>
        <el-form-item label="服务器价格">
          <el-input :value="`¥${selectedServerPrice?.toFixed(2) || '0.00'}/月`" disabled />
        </el-form-item>
        <el-form-item label="订单总额">
          <el-input :value="`¥${totalAmount.toFixed(2)}`" disabled />
        </el-form-item>
        <el-form-item label="备注" prop="remark">
          <el-input
            v-model="createForm.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入备注信息（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreateOrder" :loading="creating">
          创建订单
        </el-button>
      </template>
    </el-dialog>

    <!-- 订单详情对话框 -->
    <el-dialog
      title="订单详情"
      v-model="detailDialogVisible"
      width="600px"
    >
      <div v-if="currentOrder" class="order-detail">
        <div class="detail-section">
          <h4>基本信息</h4>
          <div class="detail-item">
            <span class="label">订单号:</span>
            <span class="value">{{ currentOrder.order_no }}</span>
          </div>
          <div class="detail-item">
            <span class="label">用户:</span>
            <span class="value">{{ currentOrder.username }}</span>
          </div>
          <div class="detail-item">
            <span class="label">服务器:</span>
            <span class="value">{{ currentOrder.server_name }}</span>
          </div>
          <div class="detail-item">
            <span class="label">金额:</span>
            <span class="value amount">¥{{ currentOrder.amount?.toFixed(2) }}</span>
          </div>
          <div class="detail-item">
            <span class="label">时长:</span>
            <span class="value">{{ currentOrder.duration }}个月</span>
          </div>
          <div class="detail-item">
            <span class="label">状态:</span>
            <el-tag :type="getStatusType(currentOrder.status)">
              {{ getStatusText(currentOrder.status) }}
            </el-tag>
          </div>
        </div>

        <div class="detail-section">
          <h4>时间信息</h4>
          <div class="detail-item">
            <span class="label">创建时间:</span>
            <span class="value">{{ formatDate(currentOrder.created_at) }}</span>
          </div>
          <div class="detail-item">
            <span class="label">支付时间:</span>
            <span class="value">{{ formatDate(currentOrder.paid_at) || '未支付' }}</span>
          </div>
          <div class="detail-item">
            <span class="label">到期时间:</span>
            <span class="value">{{ formatDate(currentOrder.expire_at) }}</span>
          </div>
        </div>

        <div class="detail-section" v-if="currentOrder.remark">
          <h4>备注信息</h4>
          <div class="remark">{{ currentOrder.remark }}</div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Plus, Search, Refresh
} from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { getOrders, createOrder } from '@/api/orders'

const authStore = useAuthStore()
const isAdmin = computed(() => authStore.isAdmin)

// 响应式数据
const loading = ref(false)
const orderList = ref([])
const detailDialogVisible = ref(false)
const currentOrder = ref(null)

// 新建订单对话框
const createDialogVisible = ref(false)
const creating = ref(false)
const createFormRef = ref()
const serverList = ref([])
const createForm = reactive({
  server_id: '',
  duration: 1,
  remark: ''
})

const createRules = {
  server_id: [
    { required: true, message: '请选择服务器', trigger: 'change' }
  ],
  duration: [
    { required: true, message: '请选择购买时长', trigger: 'change' }
  ]
}

// 计算属性
const selectedServerPrice = computed(() => {
  const server = serverList.value.find(s => s.id === createForm.server_id)
  return server?.sale_price || 0
})

const totalAmount = computed(() => {
  return selectedServerPrice.value * createForm.duration
})

// 搜索表单
const searchForm = reactive({
  order_no: '',
  username: '',
  status: '',
  dateRange: []
})

// 分页
const pagination = reactive({
  page: 1,
  size: 20,
  total: 0
})

// 方法
const handleSearch = () => {
  pagination.page = 1
  loadOrders()
}

const handleReset = () => {
  Object.assign(searchForm, {
    order_no: '',
    username: '',
    status: '',
    dateRange: []
  })
  handleSearch()
}

const loadOrders = async () => {
  loading.value = true
  try {
    const params = {
      ...searchForm,
      start_date: searchForm.dateRange?.[0],
      end_date: searchForm.dateRange?.[1],
      skip: (pagination.page - 1) * pagination.size,
      limit: pagination.size
    }
    delete params.dateRange

    const response = await getOrders(params)
    console.log('订单API响应:', response) // 调试日志

    // 根据实际API响应结构处理数据
    if (response && typeof response === 'object') {
      if (response.items !== undefined) {
        orderList.value = response.items || []
        pagination.total = response.total || 0
      } else if (response.data && response.data.items !== undefined) {
        orderList.value = response.data.items || []
        pagination.total = response.data.total || 0
      } else if (Array.isArray(response)) {
        orderList.value = response
        pagination.total = response.length
      } else {
        orderList.value = []
        pagination.total = 0
      }
    } else {
      orderList.value = []
      pagination.total = 0
    }
  } catch (error) {
    console.error('加载订单列表失败:', error)
    // 只有在真正的网络错误或服务器错误时才显示错误信息
    if (error.response && error.response.status >= 500) {
      ElMessage.error('服务器错误，请稍后重试')
    } else if (!error.response) {
      ElMessage.error('网络连接失败，请检查网络')
    }
    // 对于其他错误（如401、403等），不显示错误信息，让用户自然看到空列表
  } finally {
    loading.value = false
  }
}

const getStatusType = (status: string) => {
  const typeMap = {
    pending: 'warning',
    paid: 'success',
    cancelled: 'info',
    refunded: 'danger'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status: string) => {
  const textMap = {
    pending: '待支付',
    paid: '已支付',
    cancelled: '已取消',
    refunded: '已退款'
  }
  return textMap[status] || '未知'
}

const getPaymentMethodText = (method: string) => {
  const textMap = {
    alipay: '支付宝',
    wechat: '微信支付',
    balance: '余额支付'
  }
  return textMap[method] || method || '未知'
}

const formatDate = (dateString: string) => {
  if (!dateString) return ''
  return new Date(dateString).toLocaleString()
}

const handleView = (order: any) => {
  currentOrder.value = order
  detailDialogVisible.value = true
}

const handlePay = async (order: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要支付订单 ${order.order_no} 吗？\n金额：¥${order.amount?.toFixed(2)}`,
      '确认支付',
      {
        confirmButtonText: '确定支付',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    ElMessage.success('支付成功！')
    loadOrders()
    // 这里应该调用支付API
  } catch {
    ElMessage.info('已取消支付')
  }
}

const handleRefund = async (order: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要退款订单 ${order.order_no} 吗？`,
      '确认退款',
      { type: 'warning' }
    )
    ElMessage.success('退款申请已提交')
    loadOrders()
  } catch {
    // 用户取消
  }
}

const handleCancel = async (order: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要取消订单 ${order.order_no} 吗？`,
      '确认取消',
      { type: 'warning' }
    )
    ElMessage.success('订单已取消')
    loadOrders()
  } catch {
    // 用户取消
  }
}

const showCreateDialog = async () => {
  // 加载服务器列表
  await loadServers()
  resetCreateForm()
  createDialogVisible.value = true
}

// 加载服务器列表
const loadServers = async () => {
  try {
    // 这里应该调用API获取服务器列表
    // 模拟数据
    serverList.value = [
      { id: 1, name: '香港服务器1', location: '香港', sale_price: 50 },
      { id: 2, name: '美国服务器1', location: '美国', sale_price: 30 },
      { id: 3, name: '日本服务器1', location: '日本', sale_price: 40 }
    ]
  } catch (error) {
    console.error('加载服务器列表失败:', error)
  }
}

// 表单相关函数
const resetCreateForm = () => {
  Object.assign(createForm, {
    server_id: '',
    duration: 1,
    remark: ''
  })
  createFormRef.value?.resetFields()
}

const handleServerChange = () => {
  // 服务器变更时可以做一些处理
}

const handleCreateOrder = async () => {
  try {
    await createFormRef.value?.validate()
    creating.value = true

    const orderData = {
      user_id: createForm.user_id,
      server_id: createForm.server_id,
      duration: createForm.duration,
      amount: createForm.amount,
      remark: createForm.remark || undefined
    }

    await createOrder(orderData)
    ElMessage.success('订单创建成功')
    createDialogVisible.value = false
    loadOrders()
  } catch (error: any) {
    if (error !== false) {
      console.error('创建订单失败:', error)
      const errorMsg = error.response?.data?.detail || error.message || '创建订单失败'
      ElMessage.error(errorMsg)
    }
  } finally {
    creating.value = false
  }
}

const handleSizeChange = (size: number) => {
  pagination.size = size
  pagination.page = 1
  loadOrders()
}

const handleCurrentChange = (page: number) => {
  pagination.page = page
  loadOrders()
}

// 生命周期
onMounted(() => {
  loadOrders()
})
</script>

<style scoped>
.orders-container {
  padding: 24px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: bold;
  color: #333;
  margin: 0;
}

.search-card {
  margin-bottom: 24px;
}

.table-card {
  margin-bottom: 24px;
}

.amount {
  color: #f56c6c;
  font-weight: bold;
}

.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}

.order-detail {
  padding: 16px 0;
}

.detail-section {
  margin-bottom: 24px;
}

.detail-section h4 {
  margin: 0 0 16px 0;
  color: #303133;
  font-size: 16px;
  border-bottom: 1px solid #e4e7ed;
  padding-bottom: 8px;
}

.detail-item {
  display: flex;
  margin-bottom: 12px;
  align-items: center;
}

.detail-item .label {
  width: 100px;
  color: #606266;
  font-size: 14px;
}

.detail-item .value {
  color: #303133;
  font-size: 14px;
  flex: 1;
}

.remark {
  background: #f5f7fa;
  padding: 12px;
  border-radius: 4px;
  color: #606266;
  font-size: 14px;
  line-height: 1.5;
}

/* 页面加载遮罩样式 */
.orders-container {
  position: relative;
  min-height: 400px;
}
</style>
