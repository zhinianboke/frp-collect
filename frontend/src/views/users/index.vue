<template>
  <div class="users-container" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <div class="page-header">
      <h1 class="page-title">用户管理</h1>
      <div class="page-actions">
        <el-button type="primary" @click="showCreateDialog">
          <el-icon><Plus /></el-icon>
          新增用户
        </el-button>
      </div>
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
          />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="searchForm.role" placeholder="全部角色" clearable style="width: 120px">
            <el-option label="超级管理员" value="SUPER_ADMIN" />
            <el-option label="管理员" value="ADMIN" />
            <el-option label="普通用户" value="USER" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部状态" clearable style="width: 120px">
            <el-option label="正常" value="active" />
            <el-option label="禁用" value="inactive" />
            <el-option label="封禁" value="banned" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadUsers">搜索</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 用户列表 -->
    <div class="table-container">
      <el-table
        v-loading="loading"
        :data="users"
        stripe
        style="width: 100%"
      >
        <template #empty>
          <el-empty description="暂无用户数据" />
        </template>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="头像" width="80" align="center">
          <template #default="{ row }">
            <el-avatar :size="40" :src="generateAvatar(row.email, 40)" />
          </template>
        </el-table-column>
        <el-table-column prop="username" label="用户名" />
        <el-table-column prop="email" label="邮箱" />
        <el-table-column prop="role" label="角色">
          <template #default="{ row }">
            <el-tag :type="getRoleTagType(row.role)">
              {{ getRoleText(row.role) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="balance" label="余额">
          <template #default="{ row }">
            ¥{{ row.balance.toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="getStatusTagType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="last_login_at" label="最后登录" width="180">
          <template #default="{ row }">
            {{ row.last_login_at ? formatDate(row.last_login_at) : '从未登录' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="showEditDialog(row)">
              编辑
            </el-button>
            <el-button type="warning" size="small" @click="showBalanceDialog(row)">
              余额
            </el-button>
            <el-button
              type="danger"
              size="small"
              @click="deleteUser(row)"
              :disabled="row.id === currentUserId"
            >
              删除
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

    <!-- 新增用户对话框 -->
    <el-dialog
      v-model="createDialogVisible"
      title="新增用户"
      width="500px"
      @close="resetCreateForm"
    >
      <el-form
        ref="createFormRef"
        :model="createForm"
        :rules="createRules"
        label-width="80px"
      >
        <el-form-item label="用户名" prop="username">
          <el-input v-model="createForm.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="createForm.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="createForm.password" type="password" placeholder="请输入密码" />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input v-model="createForm.confirmPassword" type="password" placeholder="请再次输入密码" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="createForm.role" style="width: 100%" placeholder="请选择角色">
            <el-option label="普通用户" value="USER" />
            <el-option label="管理员" value="ADMIN" />
            <el-option label="超级管理员" value="SUPER_ADMIN" />
          </el-select>
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="createForm.phone" placeholder="请输入手机号（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreateUser" :disabled="createSaving">
          <el-icon v-if="createSaving" class="is-loading"><Loading /></el-icon>
          创建
        </el-button>
      </template>
    </el-dialog>

    <!-- 编辑用户对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      title="编辑用户"
      width="500px"
      @close="resetEditForm"
    >
      <el-form
        ref="editFormRef"
        :model="editForm"
        :rules="editRules"
        label-width="80px"
      >
        <el-form-item label="用户名" prop="username">
          <el-input v-model="editForm.username" disabled />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="editForm.email" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="editForm.role" style="width: 100%">
            <el-option label="普通用户" value="USER" />
            <el-option label="管理员" value="ADMIN" />
            <el-option label="超级管理员" value="SUPER_ADMIN" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="editForm.status" style="width: 100%">
            <el-option label="正常" value="active" />
            <el-option label="禁用" value="inactive" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveEdit" :disabled="editSaving">
          <el-icon v-if="editSaving" class="is-loading"><Loading /></el-icon>
          保存
        </el-button>
      </template>
    </el-dialog>

    <!-- 余额调整对话框 -->
    <el-dialog
      v-model="balanceDialogVisible"
      title="调整余额"
      width="400px"
      @close="resetBalanceForm"
    >
      <el-form
        ref="balanceFormRef"
        :model="balanceForm"
        :rules="balanceRules"
        label-width="80px"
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
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="备注" prop="remark">
          <el-input
            v-model="balanceForm.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入调整原因"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="balanceDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveBalance" :disabled="balanceSaving">
          <el-icon v-if="balanceSaving" class="is-loading"><Loading /></el-icon>
          确认调整
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Loading } from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import { generateAvatar } from '@/utils'

import { useAuthStore } from '@/stores/auth'
import { getUsers, createUser, updateUser, deleteUser as deleteUserApi, updateUserBalance } from '@/api/users'

const authStore = useAuthStore()

// 响应式数据
const loading = ref(false)
const users = ref([])

// 搜索表单
const searchForm = reactive({
  search: '',
  role: '',
  status: ''
})

// 分页信息
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 新增用户对话框
const createDialogVisible = ref(false)
const createSaving = ref(false)
const createFormRef = ref()
const createForm = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  role: 'USER',
  phone: ''
})

// 编辑用户对话框
const editDialogVisible = ref(false)
const editSaving = ref(false)
const editFormRef = ref()
const editForm = reactive({
  id: '',
  username: '',
  email: '',
  role: '',
  status: ''
})

const createRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度在 6 到 20 个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    {
      validator: (rule: any, value: any, callback: any) => {
        if (value !== createForm.password) {
          callback(new Error('两次输入密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ]
}

const editRules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ],
  status: [
    { required: true, message: '请选择状态', trigger: 'change' }
  ]
}

// 余额调整对话框
const balanceDialogVisible = ref(false)
const balanceSaving = ref(false)
const balanceFormRef = ref()
const currentUser = ref(null)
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
    { required: true, message: '请输入调整原因', trigger: 'blur' }
  ]
}

// 计算属性
const currentUserId = computed(() => authStore.user?.id)

// 方法
const loadUsers = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      search: searchForm.search || undefined,
      role: searchForm.role || undefined,
      status: searchForm.status || undefined
    }

    const response = await getUsers(params)
    console.log('用户列表API响应:', response)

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
    } else {
      users.value = []
      pagination.total = 0
    }
  } catch (error) {
    console.error('加载用户列表失败:', error)
    users.value = []
    pagination.total = 0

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

const resetSearch = () => {
  searchForm.search = ''
  searchForm.role = ''
  searchForm.status = ''
  loadUsers()
}

const showCreateDialog = () => {
  resetCreateForm()
  createDialogVisible.value = true
}

const showEditDialog = (user: any) => {
  Object.assign(editForm, {
    id: user.id,
    username: user.username,
    email: user.email,
    role: user.role,
    status: user.status
  })
  editDialogVisible.value = true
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

const deleteUser = async (user: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除用户 ${user.username} 吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await deleteUserApi(user.id)
    ElMessage.success('用户删除成功')
    loadUsers()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除用户失败:', error)
      ElMessage.error('删除用户失败')
    }
  }
}

const getRoleText = (role: string) => {
  const roleMap: Record<string, string> = {
    'SUPER_ADMIN': '超级管理员',
    'ADMIN': '管理员',
    'USER': '普通用户'
  }
  return roleMap[role] || role
}

const getRoleTagType = (role: string) => {
  const typeMap: Record<string, string> = {
    'SUPER_ADMIN': 'danger',
    'ADMIN': 'warning',
    'USER': 'info'
  }
  return typeMap[role] || 'info'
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
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

// 表单相关函数
const resetCreateForm = () => {
  Object.assign(createForm, {
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
    role: 'USER',
    phone: ''
  })
  createFormRef.value?.resetFields()
}

const resetEditForm = () => {
  Object.assign(editForm, {
    id: '',
    username: '',
    email: '',
    role: '',
    status: ''
  })
  editFormRef.value?.resetFields()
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

const handleCreateUser = async () => {
  try {
    await createFormRef.value?.validate()
    createSaving.value = true

    const userData = {
      username: createForm.username,
      email: createForm.email,
      password: createForm.password,
      role: createForm.role,
      phone: createForm.phone || undefined
    }

    await createUser(userData)
    ElMessage.success('用户创建成功')
    createDialogVisible.value = false
    loadUsers()
  } catch (error) {
    console.error('创建用户失败:', error)
    if (error !== false) {
      ElMessage.error('创建用户失败')
    }
  } finally {
    createSaving.value = false
  }
}

const handleSaveEdit = async () => {
  try {
    await editFormRef.value?.validate()
    editSaving.value = true

    const userData = {
      email: editForm.email,
      role: editForm.role,
      status: editForm.status
    }

    await updateUser(editForm.id, userData)
    ElMessage.success('用户信息更新成功')
    editDialogVisible.value = false
    loadUsers()
  } catch (error) {
    console.error('更新用户失败:', error)
    if (error !== false) {
      ElMessage.error('更新用户失败')
    }
  } finally {
    editSaving.value = false
  }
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

// 生命周期
onMounted(() => {
  loadUsers()
})
</script>

<style scoped>
.users-container {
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

.search-bar {
  background: white;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 16px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.table-container {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.pagination-container {
  margin-top: 20px;
  text-align: right;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .users-container {
    padding: 16px;
  }
  
  .page-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }
  
  .search-bar .el-form {
    flex-direction: column;
  }
  
  .search-bar .el-form-item {
    margin-right: 0;
    margin-bottom: 16px;
  }
}

/* Loading动画样式 */
.is-loading {
  animation: rotating 2s linear infinite;
}

@keyframes rotating {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

/* 页面加载遮罩样式 */
.users-container {
  position: relative;
  min-height: 400px;
}
</style>
