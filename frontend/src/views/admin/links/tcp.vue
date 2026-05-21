<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">TCP链接管理</h1>
      <p class="page-description">管理TCP协议类型的链接配置</p>
      <el-alert
        v-if="!searchForm.server_id"
        title="请先选择服务器"
        type="info"
        description="需要先选择一个服务器，然后点击搜索按钮来查看该服务器的TCP链接"
        show-icon
        :closable="false"
        style="margin-top: 10px"
      />
    </div>

    <div class="links-container">
    <!-- 搜索筛选 -->
    <div class="search-container">
      <el-form :model="searchForm" inline>
        <el-form-item label="选择服务器" prop="server_id">
          <el-select
            v-model="searchForm.server_id"
            placeholder="请先选择服务器"
            clearable
            style="width: 200px"
            @change="handleServerChange"
            :loading="cookiesLoading"
          >
            <el-option
              v-for="server in serverList"
              :key="server.id"
              :label="`${server.name} (${server.ip})`"
              :value="server.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item v-if="searchForm.server_id" label="连接状态">
          <el-tag
            :type="serverCookies ? 'success' : (cookiesLoading ? 'warning' : 'danger')"
            size="small"
          >
            {{ cookiesLoading ? '正在连接...' : (serverCookies ? '已连接' : '连接失败') }}
          </el-tag>
        </el-form-item>
        <el-form-item label="链接名称">
          <el-input
            v-model="searchForm.name"
            placeholder="请输入链接名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择状态" clearable style="width: 120px">
            <el-option label="在线" value="online" />
            <el-option label="离线" value="offline" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button
            type="primary"
            @click="handleSearch"
            :disabled="!searchForm.server_id || !serverCookies || cookiesLoading"
            :loading="cookiesLoading"
          >
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- TCP链接列表 -->
    <div class="table-container">
      <el-table
        v-loading="loading"
        :data="linkList"
        stripe
        style="width: 100%"
      >
        <template #empty>
          <el-empty description="暂无TCP链接数据" />
        </template>
        <el-table-column prop="name" label="链接名称" min-width="180" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'online' ? 'success' : 'danger'">
              {{ row.status === 'online' ? '在线' : '离线' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remote_port" label="远程端口" width="100" />
        <el-table-column prop="connections" label="连接数" width="80" />
        <el-table-column prop="traffic_in_formatted" label="入站流量" width="100" />
        <el-table-column prop="traffic_out_formatted" label="出站流量" width="100" />
        <el-table-column prop="client_version" label="客户端版本" width="100" />
        <el-table-column prop="last_start_time" label="最后连接" width="120" />
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadLinks"
          @current-change="loadLinks"
        />
      </div>
    </div>

    <!-- TCP链接编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑TCP链接' : '添加TCP链接'"
      width="600px"
      @close="resetForm"
    >
      <el-form
        ref="linkFormRef"
        :model="linkForm"
        :rules="linkRules"
        label-width="100px"
      >
        <el-form-item label="链接名称" prop="name">
          <el-input v-model="linkForm.name" placeholder="请输入链接名称" />
        </el-form-item>
        <el-form-item label="服务器" prop="server_id">
          <el-select v-model="linkForm.server_id" placeholder="请选择服务器" style="width: 100%">
            <el-option
              v-for="server in serverList"
              :key="server.id"
              :label="server.name"
              :value="server.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="本地IP" prop="local_ip">
          <el-input v-model="linkForm.local_ip" placeholder="请输入本地IP地址" />
        </el-form-item>
        <el-form-item label="本地端口" prop="local_port">
          <el-input-number
            v-model="linkForm.local_port"
            :min="1"
            :max="65535"
            placeholder="请输入本地端口"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="远程端口" prop="remote_port">
          <el-input-number
            v-model="linkForm.remote_port"
            :min="1"
            :max="65535"
            placeholder="请输入远程端口"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="linkForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入链接描述（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">
          {{ isEdit ? '更新' : '添加' }}
        </el-button>
      </template>
    </el-dialog>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { formatDate } from '@/utils'
import {
  getLinks,
  createLink,
  updateLink,
  deleteLink,
  toggleLinkStatus
} from '@/api/links'
import { getServers } from '@/api/servers'
import { getServerCookies, getServerLinks } from '@/api/frp-cookies'

// 响应式数据
const loading = ref(false)
const saving = ref(false)
const linkList = ref([])
const serverList = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const cookiesLoading = ref(false)
const serverCookies = ref(null)

// 搜索表单
const searchForm = reactive({
  server_id: null,
  name: '',
  status: ''
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 链接表单
const linkForm = reactive({
  id: null,
  name: '',
  server_id: '',
  local_ip: '127.0.0.1',
  local_port: null,
  remote_port: null,
  description: '',
  status: 'active'
})

// 表单验证规则
const linkRules = {
  name: [{ required: true, message: '请输入链接名称', trigger: 'blur' }],
  server_id: [{ required: true, message: '请选择服务器', trigger: 'change' }],
  local_ip: [{ required: true, message: '请输入本地IP地址', trigger: 'blur' }],
  local_port: [{ required: true, message: '请输入本地端口', trigger: 'blur' }],
  remote_port: [{ required: true, message: '请输入远程端口', trigger: 'blur' }]
}

// 加载链接列表
const loadLinks = async () => {
  // 检查是否选择了服务器
  if (!searchForm.server_id) {
    ElMessage.warning('请先选择服务器')
    return
  }

  // 检查是否有cookies
  if (!serverCookies.value) {
    ElMessage.warning('请等待服务器连接完成')
    return
  }

  try {
    loading.value = true

    // 使用新的API获取真实的FRP链接数据
    const response = await getServerLinks(searchForm.server_id, 'tcp')

    if (response.success) {
      let links = response.data.links || []

      // 应用前端筛选
      if (searchForm.name) {
        links = links.filter(link =>
          link.name && link.name.toLowerCase().includes(searchForm.name.toLowerCase())
        )
      }

      if (searchForm.local_port) {
        links = links.filter(link =>
          link.local_port && link.local_port.toString().includes(searchForm.local_port)
        )
      }

      if (searchForm.status) {
        links = links.filter(link => {
          // 将FRP状态映射到我们的状态
          const frpStatus = link.status || 'unknown'
          const mappedStatus = mapFrpStatus(frpStatus)
          return mappedStatus === searchForm.status
        })
      }

      // 应用分页
      const startIndex = (pagination.page - 1) * pagination.pageSize
      const endIndex = startIndex + pagination.pageSize
      const paginatedLinks = links.slice(startIndex, endIndex)

      linkList.value = paginatedLinks
      pagination.total = links.length

      ElMessage.success(`成功获取 ${links.length} 个TCP链接`)
    } else {
      ElMessage.error(`获取TCP链接失败: ${response.message}`)
      linkList.value = []
      pagination.total = 0
    }
  } catch (error: any) {
    const errorMsg = error.response?.data?.detail || error.message || '加载TCP链接列表失败'
    ElMessage.error(errorMsg)
    linkList.value = []
    pagination.total = 0
  } finally {
    loading.value = false
  }
}

// 映射FRP状态到我们的状态
const mapFrpStatus = (frpStatus: string) => {
  const statusMap: Record<string, string> = {
    'online': 'active',
    'offline': 'inactive',
    'error': 'error',
    'running': 'active',
    'stopped': 'inactive'
  }
  return statusMap[frpStatus] || 'inactive'
}

// 加载服务器列表
const loadServers = async () => {
  try {
    const response = await getServers()

    if (response) {
      // API响应直接就是数据对象，不需要 .data
      if (response.items) {
        serverList.value = response.items
      } else if (response.data && response.data.items) {
        serverList.value = response.data.items
      } else {
        serverList.value = []
      }
    } else {
      serverList.value = []
    }
  } catch (error: any) {
    ElMessage.error('加载服务器列表失败')
    serverList.value = []
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  loadLinks()
}

// 服务器选择变化
const handleServerChange = async () => {
  // 清空链接列表和cookies
  linkList.value = []
  pagination.total = 0
  serverCookies.value = null

  // 如果选择了服务器，获取cookies
  if (searchForm.server_id) {
    await getCookiesForServer(searchForm.server_id)
  }
}

// 获取服务器cookies
const getCookiesForServer = async (serverId) => {
  try {
    cookiesLoading.value = true

    const response = await getServerCookies(serverId)

    if (response.success) {
      serverCookies.value = response.data.cookies
      const fromCache = response.data.from_cache

      ElMessage.success(`服务器cookies获取成功 ${fromCache ? '(来自缓存)' : '(重新登录)'}`)
    } else {
      ElMessage.error(`获取cookies失败: ${response.message}`)
    }
  } catch (error) {
    const errorMsg = error.response?.data?.detail || error.message || '获取cookies失败'
    ElMessage.error(`获取cookies失败: ${errorMsg}`)
  } finally {
    cookiesLoading.value = false
  }
}

// 重置搜索
const resetSearch = () => {
  Object.assign(searchForm, {
    server_id: null,
    name: '',
    local_port: '',
    status: ''
  })
  linkList.value = []
  pagination.total = 0
  serverCookies.value = null
}

// 添加链接
const handleAdd = () => {
  isEdit.value = false
  resetForm()
  dialogVisible.value = true
}

// 编辑链接
const handleEdit = (link: any) => {
  isEdit.value = true
  Object.assign(linkForm, link)
  dialogVisible.value = true
}

// 切换状态
const handleToggleStatus = async (link: any) => {
  try {
    const action = link.status === 'active' ? '禁用' : '启用'
    await ElMessageBox.confirm(
      `确定要${action}链接"${link.name}"吗？`,
      `确认${action}`,
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await toggleLinkStatus('tcp', link.id)
    ElMessage.success(`链接${action}成功`)
    loadLinks()
  } catch (error: any) {
    if (error !== 'cancel') {
      const errorMsg = error.response?.data?.detail || error.message || '操作失败'
      ElMessage.error(errorMsg)
    }
  }
}

// 删除链接
const handleDelete = async (link: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除链接"${link.name}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await deleteLink('tcp', link.id)
    ElMessage.success('链接删除成功')
    loadLinks()
  } catch (error: any) {
    if (error !== 'cancel') {
      const errorMsg = error.response?.data?.detail || error.message || '删除链接失败'
      ElMessage.error(errorMsg)
    }
  }
}

// 保存链接
const handleSave = async () => {
  try {
    saving.value = true

    const linkData = {
      name: linkForm.name,
      server_id: linkForm.server_id,
      local_ip: linkForm.local_ip,
      local_port: linkForm.local_port,
      remote_port: linkForm.remote_port,
      description: linkForm.description || undefined
    }

    if (isEdit.value && linkForm.id) {
      await updateLink('tcp', linkForm.id, linkData)
      ElMessage.success('TCP链接更新成功')
    } else {
      await createLink('tcp', linkData)
      ElMessage.success('TCP链接添加成功')
    }

    dialogVisible.value = false
    loadLinks()
  } catch (error: any) {
    const errorMsg = error.response?.data?.detail || error.message || '保存TCP链接失败'
    ElMessage.error(errorMsg)
  } finally {
    saving.value = false
  }
}

// 重置表单
const resetForm = () => {
  Object.assign(linkForm, {
    id: null,
    name: '',
    server_id: '',
    local_ip: '127.0.0.1',
    local_port: null,
    remote_port: null,
    description: '',
    status: 'active'
  })
}

// 获取状态标签类型
const getStatusTagType = (status: string) => {
  const statusMap: Record<string, string> = {
    active: 'success',
    inactive: 'warning',
    error: 'danger'
  }
  return statusMap[status] || 'info'
}

// 获取状态文本
const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    active: '正常',
    inactive: '禁用',
    error: '错误'
  }
  return statusMap[status] || '未知'
}

// 初始化
onMounted(async () => {
  loadServers()
})
</script>

<style scoped>
.page-container {
  padding: 20px;
}

.page-header {
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e4e7ed;
}

.page-title {
  margin: 0 0 8px 0;
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.page-description {
  margin: 0;
  font-size: 14px;
  color: #606266;
}

.links-container {
  padding: 0;
}

.header-actions {
  margin-bottom: 20px;
}

.search-container {
  margin-bottom: 20px;
}

.table-container {
  background: #fff;
  border-radius: 4px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>
