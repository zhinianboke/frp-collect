<template>
  <div class="page-container" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <div class="page-header">
      <h1 class="page-title">订单管理</h1>
      <p class="page-description">查看所有用户订单记录</p>
    </div>

    <!-- 搜索筛选 -->
    <div class="search-container">
      <el-form :model="searchForm" inline>
        <el-form-item label="订单号">
          <el-input
            v-model="searchForm.order_no"
            placeholder="请输入订单号"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="用户">
          <el-select v-model="searchForm.user_id" placeholder="请选择用户" clearable style="width: 150px">
            <el-option
              v-for="user in userList"
              :key="user.id"
              :label="user.username"
              :value="user.id"
            />
          </el-select>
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
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 订单列表 -->
    <div class="table-container">
      <el-table
        v-loading="loading"
        :data="orderList"
        stripe
        style="width: 100%"
      >
        <template #empty>
          <el-empty description="暂无订单数据" />
        </template>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="order_no" label="订单号" width="180" />
        <el-table-column label="用户">
          <template #default="{ row }">
            {{ getUserName(row.user_id) }}
          </template>
        </el-table-column>
        <el-table-column label="服务器">
          <template #default="{ row }">
            {{ getServerName(row.server_id) }}
          </template>
        </el-table-column>
        <el-table-column prop="duration" label="时长">
          <template #default="{ row }">
            {{ row.duration }}个月
          </template>
        </el-table-column>
        <el-table-column prop="amount" label="订单金额">
          <template #default="{ row }">
            ¥{{ row.amount?.toFixed(2) || '0.00' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="getStatusTagType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewDetails(row)">
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadOrders"
          @current-change="loadOrders"
        />
      </div>
    </div>

    <!-- 订单详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="订单详情"
      width="600px"
    >
      <div v-if="selectedOrder" class="order-details">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="订单号">{{ selectedOrder.order_no }}</el-descriptions-item>
          <el-descriptions-item label="用户">{{ getUserName(selectedOrder.user_id) }}</el-descriptions-item>
          <el-descriptions-item label="服务器">{{ getServerName(selectedOrder.server_id) }}</el-descriptions-item>
          <el-descriptions-item label="购买时长">{{ selectedOrder.duration }}个月</el-descriptions-item>
          <el-descriptions-item label="订单金额">¥{{ selectedOrder.amount?.toFixed(2) || '0.00' }}</el-descriptions-item>
          <el-descriptions-item label="支付方式">{{ selectedOrder.payment_method || '未支付' }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusTagType(selectedOrder.status)">
              {{ getStatusText(selectedOrder.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDate(selectedOrder.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="支付时间">{{ selectedOrder.paid_at ? formatDate(selectedOrder.paid_at) : '未支付' }}</el-descriptions-item>
          <el-descriptions-item label="过期时间">{{ selectedOrder.expires_at ? formatDate(selectedOrder.expires_at) : '无' }}</el-descriptions-item>
        </el-descriptions>
        
        <div v-if="selectedOrder.remark" style="margin-top: 20px">
          <h4>订单备注</h4>
          <p>{{ selectedOrder.remark }}</p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { formatDate } from '@/utils'
import { getOrders } from '@/api/orders'
import { getUsers } from '@/api/users'
import { getServers } from '@/api/servers'

// 响应式数据
const loading = ref(false)
const orderList = ref([])
const userList = ref([])
const serverList = ref([])
const selectedOrder = ref(null)
const detailDialogVisible = ref(false)

// 搜索表单
const searchForm = reactive({
  order_no: '',
  user_id: '',
  status: '',
  dateRange: []
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 加载订单列表
const loadOrders = async () => {
  try {
    loading.value = true
    const params = {
      order_no: searchForm.order_no,
      user_id: searchForm.user_id,
      status: searchForm.status,
      start_date: searchForm.dateRange?.[0],
      end_date: searchForm.dateRange?.[1],
      page: pagination.page,
      page_size: pagination.pageSize
    }
    
    const response = await getOrders(params)
    orderList.value = response.data.items
    pagination.total = response.data.total
  } catch (error) {
    console.error('加载订单列表失败:', error)
    ElMessage.error('加载订单列表失败')
  } finally {
    loading.value = false
  }
}

// 加载用户列表
const loadUsers = async () => {
  try {
    const response = await getUsers({ page: 1, page_size: 1000 })
    userList.value = response.data.items
  } catch (error) {
    console.error('加载用户列表失败:', error)
  }
}

// 加载服务器列表
const loadServers = async () => {
  try {
    const response = await getServers({ skip: 0, limit: 1000 })
    serverList.value = response.data.items
  } catch (error) {
    console.error('加载服务器列表失败:', error)
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  loadOrders()
}

// 重置搜索
const resetSearch = () => {
  Object.assign(searchForm, {
    order_no: '',
    user_id: '',
    status: '',
    dateRange: []
  })
  handleSearch()
}

// 查看详情
const viewDetails = (order: any) => {
  selectedOrder.value = order
  detailDialogVisible.value = true
}

// 获取用户名称
const getUserName = (userId: number) => {
  const user = userList.value.find((u: any) => u.id === userId)
  return user?.username || '未知用户'
}

// 获取服务器名称
const getServerName = (serverId: number) => {
  const server = serverList.value.find((s: any) => s.id === serverId)
  return server?.name || '未知服务器'
}

// 获取状态标签类型
const getStatusTagType = (status: string) => {
  const statusMap: Record<string, string> = {
    pending: 'warning',
    paid: 'success',
    cancelled: 'info',
    refunded: 'danger'
  }
  return statusMap[status] || 'info'
}

// 获取状态文本
const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    pending: '待支付',
    paid: '已支付',
    cancelled: '已取消',
    refunded: '已退款'
  }
  return statusMap[status] || '未知'
}

// 初始化
onMounted(() => {
  loadOrders()
  loadUsers()
  loadServers()
})
</script>

<style scoped>
.order-details {
  max-height: 500px;
  overflow-y: auto;
}

/* 页面加载遮罩样式 */
.page-container {
  position: relative;
  min-height: 400px;
}
</style>
