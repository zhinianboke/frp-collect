<template>
  <div class="managed-users-container" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <div class="page-header">
      <h1 class="page-title">用户管理</h1>
      <div class="page-description">管理您名下的所有普通用户</div>
    </div>

    <!-- 搜索和筛选 -->
    <div class="search-bar">
      <el-form :model="searchForm" inline>
        <el-form-item label="搜索">
          <el-input
            v-model="searchForm.search"
            placeholder="用户名或邮箱"
            clearable
            @keyup.enter="loadUsers"
            style="width: 240px"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部状态" clearable style="width: 120px">
            <el-option label="正常" value="active" />
            <el-option label="禁用" value="inactive" />
            <el-option label="封禁" value="banned" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadUsers">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetSearch">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-cards">
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon" style="background: #409eff">
            <el-icon size="32"><User /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.totalUsers }}</div>
            <div class="stat-label">总用户数</div>
          </div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon" style="background: #67c23a">
            <el-icon size="32"><Check /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.activeUsers }}</div>
            <div class="stat-label">活跃用户</div>
          </div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon" style="background: #e6a23c">
            <el-icon size="32"><Timer /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.newUsersToday }}</div>
            <div class="stat-label">今日新增</div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 用户列表 -->
    <div class="table-container">
      <el-table
        :data="users"
        stripe
        style="width: 100%"
        v-loading="tableLoading"
      >
        <template #empty>
          <el-empty description="暂无用户数据">
            <template #image>
              <el-icon size="100" color="#ccc"><UserFilled /></el-icon>
            </template>
            <div style="margin-top: 16px; color: #999">
              您还没有任何普通用户注册
            </div>
          </el-empty>
        </template>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column label="头像" width="80" align="center">
          <template #default="{ row }">
            <el-avatar :size="40" :src="generateAvatar(row.email, 40)" />
          </template>
        </el-table-column>
        <el-table-column prop="username" label="用户名" min-width="120" />
        <el-table-column prop="email" label="邮箱" min-width="180" />
        <el-table-column prop="balance" label="余额" width="120">
          <template #default="{ row }">
            <el-tag type="success">¥{{ row.balance.toFixed(2) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="frp_config_count" label="套餐数" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.frp_config_count > 0 ? 'primary' : 'info'" effect="plain">
              {{ row.frp_config_count }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="order_count" label="订单数" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.order_count > 0 ? 'warning' : 'info'" effect="plain">
              {{ row.order_count || 0 }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusTagType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="注册时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="last_login_at" label="最后登录" width="180">
          <template #default="{ row }">
            {{ row.last_login_at ? formatDate(row.last_login_at) : '从未登录' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="340" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="showUserDetail(row)" link>
              <el-icon><View /></el-icon>
              详情
            </el-button>
            <el-button type="warning" size="small" @click="showBalanceDialog(row)" link>
              <el-icon><Money /></el-icon>
              余额
            </el-button>
            <el-button type="info" size="small" @click="showPackageDialog(row)" link>
              <el-icon><Box /></el-icon>
              套餐信息
            </el-button>
            <el-button type="success" size="small" @click="showOrderDialog(row)" link>
              <el-icon><Promotion /></el-icon>
              订单信息
            </el-button>
            <el-button
              :type="row.status === 'active' ? 'danger' : 'success'"
              size="small"
              @click="toggleUserStatus(row)"
              link
            >
              <el-icon><Switch /></el-icon>
              {{ row.status === 'active' ? '禁用' : '启用' }}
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
          @size-change="loadUsers"
          @current-change="loadUsers"
        />
      </div>
    </div>

    <!-- 用户详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="用户详情"
      width="600px"
    >
      <div v-if="currentUser" class="user-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="用户ID">{{ currentUser.id }}</el-descriptions-item>
          <el-descriptions-item label="用户名">{{ currentUser.username }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ currentUser.email }}</el-descriptions-item>
          <el-descriptions-item label="手机号">{{ currentUser.phone || '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="账户余额">
            <el-tag type="success">¥{{ currentUser.balance.toFixed(2) }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusTagType(currentUser.status)">
              {{ getStatusText(currentUser.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="邮箱验证">
            <el-tag :type="currentUser.email_verified ? 'success' : 'warning'">
              {{ currentUser.email_verified ? '已验证' : '未验证' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="注册时间">
            {{ formatDate(currentUser.created_at) }}
          </el-descriptions-item>
          <el-descriptions-item label="最后登录">
            {{ currentUser.last_login_at ? formatDate(currentUser.last_login_at) : '从未登录' }}
          </el-descriptions-item>
        </el-descriptions>
      </div>
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 余额调整对话框 -->
    <el-dialog
      v-model="balanceDialogVisible"
      title="调整余额"
      width="450px"
      @close="resetBalanceForm"
    >
      <el-form
        ref="balanceFormRef"
        :model="balanceForm"
        :rules="balanceRules"
        label-width="90px"
      >
        <el-form-item label="用户">
          <el-input :value="currentUser?.username" disabled />
        </el-form-item>
        <el-form-item label="当前余额">
          <el-input :value="`¥${currentUser?.balance?.toFixed(2) || '0.00'}`" disabled />
        </el-form-item>
        <el-form-item label="调整类型" prop="type">
          <el-radio-group v-model="balanceForm.type">
            <el-radio label="add">增加</el-radio>
            <el-radio label="subtract">减少</el-radio>
            <el-radio label="set">设置为</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="金额" prop="amount">
          <el-input-number
            v-model="balanceForm.amount"
            :min="0"
            :precision="2"
            :step="10"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="调整原因" prop="remark">
          <el-input
            v-model="balanceForm.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入调整原因（必填）"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="预计余额">
          <el-input :value="`¥${calculateNewBalance()}`" disabled>
            <template #prefix>
              <el-icon><Promotion /></el-icon>
            </template>
          </el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="balanceDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveBalance" :loading="balanceSaving">
          确认调整
        </el-button>
      </template>
    </el-dialog>

    <!-- 套餐信息对话框 -->
    <el-dialog
      v-model="packageDialogVisible"
      title="用户套餐信息"
      width="900px"
      @close="resetPackageData"
    >
      <div v-if="currentUser" class="package-info-header">
        <div class="user-basic-info">
          <el-avatar :size="50" :src="generateAvatar(currentUser.email, 50)" />
          <div class="user-info">
            <div class="username">{{ currentUser.username }}</div>
            <div class="email">{{ currentUser.email }}</div>
          </div>
        </div>
        <div class="package-stats">
          <el-tag size="large" type="info" effect="plain">
            套餐总数: {{ packageData.total }}
          </el-tag>
        </div>
      </div>

      <el-table
        :data="packageData.configs"
        stripe
        style="width: 100%; margin-top: 20px"
        v-loading="packageLoading"
      >
        <template #empty>
          <el-empty description="该用户暂无套餐信息">
            <template #image>
              <el-icon size="100" color="#ccc"><Box /></el-icon>
            </template>
          </el-empty>
        </template>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="username" label="FRP用户名" min-width="120" />
        <el-table-column prop="server_name" label="服务器" min-width="150">
          <template #default="{ row }">
            <div>
              <div style="font-weight: bold">{{ row.server_name }}</div>
              <div v-if="row.server_address && row.server_address !== '-' && row.server_port && row.server_port !== 0" style="font-size: 12px; color: #909399">
                {{ row.server_address }}:{{ row.server_port }}
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="tunnel_count" label="通道数" width="100" align="center">
          <template #default="{ row }">
            <el-tag 
              :type="row.tunnel_count > 0 ? 'success' : 'info'" 
              effect="plain"
            >
              {{ row.tunnel_count || 0 }} / {{ row.max_tunnels || 5 }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="vdate" label="生效日期" width="110">
          <template #default="{ row }">
            {{ row.vdate || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="mdate" label="到期日期" width="110">
          <template #default="{ row }">
            <div style="cursor: pointer; color: #409eff" @click="showEditExpireDateDialog(row)" :title="'点击修改到期日'">
              {{ row.mdate || '-' }}
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getPackageStatusType(row.status)">
              {{ getPackageStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="max_tunnels" label="通道上限" width="100" align="center">
          <template #default="{ row }">
            <el-tag type="warning" effect="plain">
              {{ row.max_tunnels || 5 }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160">
          <template #default="{ row }">
            {{ row.created_at ? formatDate(row.created_at) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" align="center" fixed="right">
          <template #default="{ row }">
            <el-button 
              type="primary" 
              size="small" 
              @click="showEditMaxTunnelsDialog(row)"
              link
            >
              <el-icon><Edit /></el-icon>
              修改上限
            </el-button>
            <el-button 
              type="warning" 
              size="small" 
              @click="showEditExpireDateDialog(row)"
              link
            >
              <el-icon><Calendar /></el-icon>
              修改到期日
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <template #footer>
        <el-button @click="packageDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 修改通道上限对话框 -->
    <el-dialog
      v-model="editMaxTunnelsDialogVisible"
      title="修改通道上限"
      width="400px"
    >
      <el-form :model="maxTunnelsForm" label-width="100px">
        <el-form-item label="套餐用户名">
          <el-input v-model="maxTunnelsForm.username" disabled />
        </el-form-item>
        <el-form-item label="当前通道数">
          <el-tag type="info" effect="plain">
            {{ maxTunnelsForm.tunnel_count }} / {{ maxTunnelsForm.current_max_tunnels }}
          </el-tag>
        </el-form-item>
        <el-form-item label="新的上限" required>
          <el-input-number 
            v-model="maxTunnelsForm.new_max_tunnels" 
            :min="1" 
            :max="100"
            :step="1"
            style="width: 100%"
          />
          <div style="font-size: 12px; color: #909399; margin-top: 5px;">
            通道上限范围：1-100
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editMaxTunnelsDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveMaxTunnels" :loading="savingMaxTunnels">
          确定
        </el-button>
      </template>
    </el-dialog>

    <!-- 修改到期日对话框 -->
    <el-dialog
      v-model="editExpireDateDialogVisible"
      title="修改套餐到期日"
      width="450px"
    >
      <el-form :model="expireDateForm" label-width="110px">
        <el-form-item label="套餐用户名">
          <el-input v-model="expireDateForm.username" disabled />
        </el-form-item>
        <el-form-item label="当前到期日">
          <el-input v-model="expireDateForm.current_expire_date" disabled>
            <template #prefix>
              <el-icon><Calendar /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item label="新的到期日" required>
          <el-date-picker
            v-model="expireDateForm.new_expire_date"
            type="date"
            placeholder="选择到期日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
          <div style="font-size: 12px; color: #909399; margin-top: 5px;">
            请选择套餐的新到期日期
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editExpireDateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveExpireDate" :loading="savingExpireDate">
          确定
        </el-button>
      </template>
    </el-dialog>

    <!-- 订单信息对话框 -->
    <el-dialog
      v-model="orderDialogVisible"
      :title="`订单信息 - ${selectedUser?.username || ''}`"
      width="90%"
      top="5vh"
    >
      <div v-loading="loadingOrders">
        <el-table
          :data="orders"
          border
          stripe
          style="width: 100%"
          max-height="600"
        >
          <template #empty>
            <el-empty description="该用户暂无订单" />
          </template>
          <el-table-column type="index" label="序号" width="60" />
          <el-table-column prop="order_no" label="订单号" min-width="180" />
          <el-table-column prop="server_name" label="服务器" min-width="120" />
          <el-table-column prop="package_name" label="套餐名称" min-width="150" />
          <el-table-column prop="amount" label="订单金额" width="100" align="center">
            <template #default="{ row }">
              <el-tag type="warning">¥{{ row.amount }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="final_amount" label="实付金额" width="100" align="center">
            <template #default="{ row }">
              <el-tag type="success">¥{{ row.final_amount }}</el-tag>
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
              {{ row.created_at }}
            </template>
          </el-table-column>
          <el-table-column prop="paid_at" label="支付时间" width="160">
            <template #default="{ row }">
              {{ row.paid_at }}
            </template>
          </el-table-column>
        </el-table>
        <div v-if="orders.length > 0" style="margin-top: 16px; text-align: center; color: #909399;">
          共 {{ orders.length }} 条订单记录
        </div>
      </div>
      <template #footer>
        <el-button @click="orderDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Search, Refresh, User, Check, Timer, UserFilled, View, Money, Switch, Promotion, Box, Edit, Calendar
} from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import { generateAvatar } from '@/utils'

import { getManagedUsers, getManagedUsersStats, updateUser, updateUserBalance, getUserFrpConfigs, updateFrpConfigMaxTunnels, updateFrpConfigExpireDate, getUserOrders } from '@/api/users'

// 响应式数据
const loading = ref(false)
const tableLoading = ref(false)
const users = ref([])

// 统计数据
const stats = reactive({
  totalUsers: 0,
  activeUsers: 0,
  newUsersToday: 0
})

// 搜索表单
const searchForm = reactive({
  search: '',
  status: ''
})

// 分页信息
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 用户详情对话框
const detailDialogVisible = ref(false)
const currentUser = ref<any>(null)

// 余额调整对话框
const balanceDialogVisible = ref(false)
const balanceSaving = ref(false)
const balanceFormRef = ref()
const balanceForm = reactive({
  type: 'add',
  amount: 0,
  remark: ''
})

const balanceRules = {
  amount: [
    { required: true, message: '请输入金额', trigger: 'blur' },
    { type: 'number', min: 0, message: '金额不能小于0', trigger: 'blur' }
  ],
  remark: [
    { required: true, message: '请输入调整原因', trigger: 'blur' },
    { min: 5, message: '调整原因至少5个字符', trigger: 'blur' }
  ]
}

// 套餐信息对话框
const packageDialogVisible = ref(false)
const packageLoading = ref(false)
const packageData = reactive({
  configs: [],
  total: 0
})

// 修改通道上限对话框
const editMaxTunnelsDialogVisible = ref(false)
const savingMaxTunnels = ref(false)
const maxTunnelsForm = reactive({
  config_id: 0,
  user_id: 0,
  username: '',
  tunnel_count: 0,
  current_max_tunnels: 5,
  new_max_tunnels: 5
})

// 修改到期日对话框
const editExpireDateDialogVisible = ref(false)
const savingExpireDate = ref(false)
const expireDateForm = reactive({
  config_id: 0,
  user_id: 0,
  username: '',
  current_expire_date: '',
  new_expire_date: ''
})

// 订单信息对话框
const orderDialogVisible = ref(false)
const loadingOrders = ref(false)
const selectedUser = ref<any>(null)
const orders = ref<any[]>([])

// 方法
const loadUsers = async () => {
  tableLoading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      search: searchForm.search || undefined,
      status: searchForm.status || undefined
    }

    const response = await getManagedUsers(params)
    console.log('管理员用户列表API响应:', response)

    // 根据实际API响应结构处理数据
    if (response && typeof response === 'object') {
      if (response.items !== undefined) {
        users.value = response.items || []
        pagination.total = response.total || 0
      } else if (response.data && response.data.items !== undefined) {
        users.value = response.data.items || []
        pagination.total = response.data.total || 0
      } else if (Array.isArray(response)) {
        users.value = response
        pagination.total = response.length
      } else {
        users.value = []
        pagination.total = 0
      }
      
      // 加载统计信息
      loadStats()
    } else {
      users.value = []
      pagination.total = 0
    }
  } catch (error) {
    console.error('加载用户列表失败:', error)
    users.value = []
    pagination.total = 0
    
    if (error.response && error.response.status >= 500) {
      ElMessage.error('服务器错误，请稍后重试')
    } else if (!error.response) {
      ElMessage.error('网络连接失败，请检查网络')
    }
  } finally {
    tableLoading.value = false
  }
}

const loadStats = async () => {
  try {
    const response = await getManagedUsersStats()
    if (response) {
      stats.totalUsers = response.total_users || 0
      stats.activeUsers = response.active_users || 0
      stats.newUsersToday = response.new_users_today || 0
    }
  } catch (error) {
    console.error('加载统计信息失败:', error)
  }
}

const resetSearch = () => {
  searchForm.search = ''
  searchForm.status = ''
  pagination.page = 1
  loadUsers()
}

const showUserDetail = (user: any) => {
  currentUser.value = user
  detailDialogVisible.value = true
}

const showBalanceDialog = (user: any) => {
  currentUser.value = user
  Object.assign(balanceForm, {
    type: 'add',
    amount: 0,
    remark: ''
  })
  balanceDialogVisible.value = true
}

const toggleUserStatus = async (user: any) => {
  const newStatus = user.status === 'active' ? 'inactive' : 'active'
  const actionText = newStatus === 'active' ? '启用' : '禁用'
  
  try {
    await ElMessageBox.confirm(
      `确定要${actionText}用户 ${user.username} 吗？`,
      `确认${actionText}`,
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    loading.value = true
    await updateUser(user.id, { status: newStatus })
    ElMessage.success(`用户${actionText}成功`)
    loadUsers()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('修改用户状态失败:', error)
      ElMessage.error('操作失败')
    }
  } finally {
    loading.value = false
  }
}

const calculateNewBalance = () => {
  if (!currentUser.value) return '0.00'
  
  const currentBalance = currentUser.value.balance || 0
  const amount = balanceForm.amount || 0
  
  let newBalance = currentBalance
  if (balanceForm.type === 'add') {
    newBalance = currentBalance + amount
  } else if (balanceForm.type === 'subtract') {
    newBalance = currentBalance - amount
  } else if (balanceForm.type === 'set') {
    newBalance = amount
  }
  
  return newBalance.toFixed(2)
}

const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    'active': '正常',
    'inactive': '禁用',
    'banned': '封禁'
  }
  return statusMap[status] || status
}

const getStatusTagType = (status: string) => {
  const typeMap: Record<string, string> = {
    'active': 'success',
    'inactive': 'warning',
    'banned': 'danger'
  }
  return typeMap[status] || 'info'
}

const formatDate = (date: string) => {
  if (!date) return '-'
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

const resetBalanceForm = () => {
  Object.assign(balanceForm, {
    type: 'add',
    amount: 0,
    remark: ''
  })
  balanceFormRef.value?.resetFields()
  currentUser.value = null
}

const handleSaveBalance = async () => {
  try {
    await balanceFormRef.value?.validate()
    balanceSaving.value = true

    let amount = balanceForm.amount

    // 根据调整类型计算实际金额
    if (balanceForm.type === 'subtract') {
      amount = -amount
    } else if (balanceForm.type === 'set') {
      // 设置为指定金额，需要计算差值
      amount = amount - (currentUser.value?.balance || 0)
    }

    const balanceData = {
      amount: amount,
      description: balanceForm.remark
    }

    await updateUserBalance(currentUser.value.id, balanceData)
    ElMessage.success('余额调整成功')
    balanceDialogVisible.value = false
    loadUsers()
  } catch (error) {
    console.error('调整余额失败:', error)
    if (error !== false) {
      ElMessage.error('调整余额失败')
    }
  } finally {
    balanceSaving.value = false
  }
}

const showPackageDialog = async (user: any) => {
  currentUser.value = user
  packageDialogVisible.value = true
  await loadUserPackages(user.id)
}

const loadUserPackages = async (userId: number) => {
  packageLoading.value = true
  try {
    const response = await getUserFrpConfigs(userId)
    console.log('用户套餐信息API响应:', response)
    
    if (response && response.configs) {
      packageData.configs = response.configs || []
      packageData.total = response.total || 0
    } else {
      packageData.configs = []
      packageData.total = 0
    }
  } catch (error) {
    console.error('加载用户套餐信息失败:', error)
    packageData.configs = []
    packageData.total = 0
    ElMessage.error('加载套餐信息失败')
  } finally {
    packageLoading.value = false
  }
}

const resetPackageData = () => {
  packageData.configs = []
  packageData.total = 0
}

const getPackageStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    'active': '激活',
    'inactive': '未激活',
    'expired': '已过期',
    'disabled': '已禁用'
  }
  return statusMap[status] || status
}

const getPackageStatusType = (status: string) => {
  const typeMap: Record<string, string> = {
    'active': 'success',
    'inactive': 'info',
    'expired': 'danger',
    'disabled': 'warning'
  }
  return typeMap[status] || 'info'
}

// 显示修改通道上限对话框
const showEditMaxTunnelsDialog = (config: any) => {
  if (!currentUser.value) {
    ElMessage.error('无法获取用户信息')
    return
  }
  
  maxTunnelsForm.config_id = config.id
  maxTunnelsForm.user_id = currentUser.value.id
  maxTunnelsForm.username = config.username || '-'
  maxTunnelsForm.tunnel_count = config.tunnel_count || 0
  maxTunnelsForm.current_max_tunnels = config.max_tunnels || 5
  maxTunnelsForm.new_max_tunnels = config.max_tunnels || 5
  editMaxTunnelsDialogVisible.value = true
}

// 保存通道上限
const saveMaxTunnels = async () => {
  try {
    // 验证
    if (!maxTunnelsForm.new_max_tunnels || maxTunnelsForm.new_max_tunnels < 1 || maxTunnelsForm.new_max_tunnels > 100) {
      ElMessage.error('通道上限必须在1-100之间')
      return
    }

    if (!maxTunnelsForm.user_id) {
      ElMessage.error('用户ID不存在')
      return
    }

    savingMaxTunnels.value = true
    
    await updateFrpConfigMaxTunnels(
      maxTunnelsForm.user_id,
      maxTunnelsForm.config_id,
      maxTunnelsForm.new_max_tunnels
    )
    
    ElMessage.success('通道上限修改成功')
    editMaxTunnelsDialogVisible.value = false
    
    // 重新加载套餐列表
    await loadUserPackages(maxTunnelsForm.user_id)
  } catch (error: any) {
    console.error('修改通道上限失败:', error)
    ElMessage.error(error.response?.data?.detail || error.message || '修改通道上限失败')
  } finally {
    savingMaxTunnels.value = false
  }
}

// 显示修改到期日对话框
const showEditExpireDateDialog = (config: any) => {
  if (!currentUser.value) {
    ElMessage.error('无法获取用户信息')
    return
  }
  
  expireDateForm.config_id = config.id
  expireDateForm.user_id = currentUser.value.id
  expireDateForm.username = config.username || '-'
  expireDateForm.current_expire_date = config.mdate || ''
  expireDateForm.new_expire_date = config.mdate || ''
  editExpireDateDialogVisible.value = true
}

// 保存到期日
const saveExpireDate = async () => {
  try {
    // 验证
    if (!expireDateForm.new_expire_date) {
      ElMessage.error('请选择到期日期')
      return
    }

    if (!expireDateForm.user_id) {
      ElMessage.error('用户ID不存在')
      return
    }

    savingExpireDate.value = true
    
    await updateFrpConfigExpireDate(
      expireDateForm.user_id,
      expireDateForm.config_id,
      expireDateForm.new_expire_date
    )
    
    ElMessage.success('到期日期修改成功')
    editExpireDateDialogVisible.value = false
    
    // 重新加载套餐列表
    await loadUserPackages(expireDateForm.user_id)
  } catch (error: any) {
    console.error('修改到期日期失败:', error)
    ElMessage.error(error.response?.data?.detail || error.message || '修改到期日期失败')
  } finally {
    savingExpireDate.value = false
  }
}

// 显示订单信息对话框
const showOrderDialog = async (user: any) => {
  selectedUser.value = user
  orderDialogVisible.value = true
  await loadUserOrders(user.id)
}

// 加载用户订单
const loadUserOrders = async (userId: number) => {
  loadingOrders.value = true
  try {
    console.log('🔍 开始加载用户订单，用户ID:', userId)
    const response = await getUserOrders(userId)
    console.log('📦 API响应:', response)
    
    // axios拦截器已经返回data，所以直接访问response.orders
    orders.value = response?.orders || []
    console.log(`✅ 加载用户 ${userId} 的订单，共 ${orders.value.length} 个`)
    console.log('📋 订单数据:', orders.value)
  } catch (error: any) {
    console.error('❌ 加载用户订单失败:', error)
    ElMessage.error(error.response?.data?.detail || error.message || '加载订单失败')
    orders.value = []
  } finally {
    loadingOrders.value = false
    console.log('🏁 loadingOrders:', loadingOrders.value, 'orders长度:', orders.value.length)
  }
}

// 获取订单状态的标签类型
const getOrderStatusTagType = (status: string) => {
  const statusMap: any = {
    'pending': 'warning',
    'processing': 'primary',
    'paid': 'success',
    'active': 'success',
    'expired': 'info',
    'cancelled': 'danger',
    'refunded': 'info'
  }
  return statusMap[status] || 'info'
}

// 获取订单状态的中文文本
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
  return methodMap[method] || method
}

// 生命周期
onMounted(() => {
  loading.value = true
  Promise.all([
    loadUsers(),
    loadStats()
  ]).finally(() => {
    loading.value = false
  })
})
</script>

<style scoped>
.managed-users-container {
  padding: 24px;
  position: relative;
  min-height: 600px;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
  margin: 0 0 8px 0;
}

.page-description {
  font-size: 14px;
  color: #909399;
}

.search-bar {
  background: white;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 16px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 16px;
  margin-bottom: 16px;
}

.stat-card {
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 64px;
  height: 64px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.table-container {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.pagination-container {
  margin-top: 20px;
  text-align: right;
}

.user-detail {
  padding: 8px;
}

.package-info-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 16px;
}

.user-basic-info {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.user-info .username {
  font-size: 18px;
  font-weight: bold;
  color: #303133;
}

.user-info .email {
  font-size: 14px;
  color: #909399;
}

.package-stats {
  display: flex;
  gap: 12px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .managed-users-container {
    padding: 16px;
  }
  
  .stats-cards {
    grid-template-columns: 1fr;
  }
  
  .search-bar :deep(.el-form) {
    display: block;
  }
  
  .search-bar :deep(.el-form-item) {
    display: block;
    margin-right: 0;
    margin-bottom: 16px;
  }
}
</style>

