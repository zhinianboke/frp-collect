<template>
  <div class="orders-container">
    <el-card class="page-header">
      <div class="page-title">订单信息</div>
      <div class="page-description">查看您的所有订单记录</div>
    </el-card>

    <el-card>
      <!-- 筛选区 -->
      <el-form :inline="true" :model="filterForm" class="filter-form">
        <el-form-item label="订单号">
          <el-input
            v-model="filterForm.order_no"
            placeholder="请输入订单号"
            clearable
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item label="订单状态">
          <el-select
            v-model="filterForm.status"
            placeholder="请选择状态"
            clearable
            style="width: 150px"
          >
            <el-option label="全部" value="" />
            <el-option label="待支付" value="pending" />
            <el-option label="处理中" value="processing" />
            <el-option label="已支付" value="paid" />
            <el-option label="已开通" value="active" />
            <el-option label="已到期" value="expired" />
            <el-option label="已取消" value="cancelled" />
            <el-option label="已退款" value="refunded" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadOrders">查询</el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 订单列表 -->
      <el-table
        v-loading="loading"
        :data="orders"
        border
        stripe
        style="width: 100%"
      >
        <template #empty>
          <el-empty description="暂无订单" />
        </template>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="order_no" label="订单号" min-width="180" />
        <el-table-column prop="server_name" label="服务器" min-width="120" />
        <el-table-column prop="amount" label="订单金额" width="100" align="center">
          <template #default="{ row }">
            <el-tag type="warning">¥{{ row.amount }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="duration" label="时长(天)" width="100" align="center" />
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getOrderStatusTagType(row.status)">
              {{ getOrderStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="payment_method" label="支付方式" width="120" align="center">
          <template #default="{ row }">
            {{ getPaymentMethodText(row.payment_method) }}
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="paid_at" label="支付时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.paid_at) }}
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadOrders"
          @current-change="loadOrders"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getOrders } from '@/api/orders'

// 响应式数据
const loading = ref(false)
const orders = ref<any[]>([])

const filterForm = reactive({
  order_no: '',
  status: ''
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0,
  totalPages: 0
})

// 加载订单列表
const loadOrders = async () => {
  loading.value = true
  try {
    const params: any = {
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize
    }
    
    if (filterForm.order_no) {
      params.order_no = filterForm.order_no
    }
    if (filterForm.status) {
      params.status = filterForm.status
    }
    
    const response = await getOrders(params)
    orders.value = response.items || []
    pagination.total = response.total || 0
    pagination.totalPages = response.total_pages || 0
    
    console.log('加载订单列表成功，共', pagination.total, '条')
  } catch (error: any) {
    console.error('加载订单列表失败:', error)
    ElMessage.error(error.response?.data?.detail || error.message || '加载订单列表失败')
    orders.value = []
  } finally {
    loading.value = false
  }
}

// 重置筛选
const resetFilter = () => {
  filterForm.order_no = ''
  filterForm.status = ''
  pagination.page = 1
  loadOrders()
}

// 获取订单状态的标签类型
const getOrderStatusTagType = (status: string) => {
  const statusMap: any = {
    'pending': 'warning',
    'processing': 'primary',
    'paid': 'success',
    'active': 'success',
    'expired': 'info',
    'cancelled': 'info',
    'refunded': 'danger'
  }
  return statusMap[status] || 'info'
}

// 获取订单状态的文本
const getOrderStatusText = (status: string) => {
  const statusMap: any = {
    'pending': '待支付',
    'processing': '处理中',
    'paid': '已支付',
    'active': '已开通',
    'expired': '已到期',
    'cancelled': '已取消',
    'refunded': '已退款'
  }
  return statusMap[status] || status
}

// 获取支付方式的文本
const getPaymentMethodText = (method: string) => {
  const methodMap: any = {
    'balance': '余额支付',
    'alipay': '支付宝',
    'wechat': '微信支付',
    'codepay': '码支付',
    'epay': '易支付',
    'auto_create': '自动创建',
    '-': '-'
  }
  return methodMap[method] || method || '-'
}

// 格式化日期时间为 yyyy-MM-dd HH:mm:ss 格式
const formatDateTime = (datetime: any) => {
  if (!datetime || datetime === '-') return '-'
  
  // 如果已经是格式化后的字符串（不包含T），直接返回
  if (typeof datetime === 'string' && !datetime.includes('T')) return datetime
  
  // 将ISO格式字符串或Date对象转换为统一格式
  const date = new Date(datetime)
  if (isNaN(date.getTime())) return '-'
  
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')
  
  return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`
}

// 生命周期
onMounted(() => {
  loadOrders()
})
</script>

<style scoped>
.orders-container {
  padding: 20px;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 8px;
}

.page-description {
  font-size: 14px;
  color: #909399;
}

.filter-form {
  margin-bottom: 16px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>
