<template>
  <div class="page-container" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <div class="page-header">
      <h1 class="page-title">服务器信息</h1>
      <p class="page-description">查看所有服务器详细信息</p>
    </div>

    <!-- 搜索筛选 -->
    <div class="search-container">
      <el-form :model="searchForm" inline>
        <el-form-item label="服务器名称">
          <el-input
            v-model="searchForm.name"
            placeholder="请输入服务器名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="所有者">
          <el-select v-model="searchForm.owner_id" placeholder="请选择所有者" clearable style="width: 150px">
            <el-option
              v-for="owner in ownerList"
              :key="owner.id"
              :label="owner.username"
              :value="owner.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="地区">
          <el-select v-model="searchForm.region" placeholder="请选择地区" clearable style="width: 120px">
            <el-option label="华北" value="north" />
            <el-option label="华东" value="east" />
            <el-option label="华南" value="south" />
            <el-option label="华西" value="west" />
            <el-option label="海外" value="overseas" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择状态" clearable style="width: 120px">
            <el-option label="在线" value="active" />
            <el-option label="离线" value="inactive" />
            <el-option label="维护" value="maintenance" />
          </el-select>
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

    <!-- 服务器列表 -->
    <div class="table-container">
      <el-table
        v-loading="loading"
        :data="serverList"
        stripe
        style="width: 100%"
      >
        <template #empty>
          <el-empty description="暂无服务器数据" />
        </template>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="服务器名称" />
        <el-table-column prop="ip" label="IP地址" />
        <el-table-column label="地区">
          <template #default="{ row }">
            {{ locationLabel(row.location) }}
          </template>
        </el-table-column>
        <el-table-column label="所有者">
          <template #default="{ row }">
            {{ getOwnerName(row.owner_id) }}
          </template>
        </el-table-column>
        <el-table-column prop="cost_price" label="成本价格">
          <template #default="{ row }">
            ¥{{ parseFloat(row.cost_price || 0).toFixed(2) }}/月
          </template>
        </el-table-column>
        <el-table-column prop="sale_price" label="销售价格">
          <template #default="{ row }">
            ¥{{ parseFloat(row.sale_price || 0).toFixed(2) }}/月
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
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewDetails(row)">
              详情
            </el-button>
            <el-button
              type="success"
              size="small"
              @click="createPackage(row)"
              :disabled="creatingPackage[row.id]"
              style="margin-left: 8px;"
            >
              <el-icon v-if="creatingPackage[row.id]" class="is-loading" style="margin-right: 4px;">
                <Loading />
              </el-icon>
              创建套餐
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
          @size-change="loadServers"
          @current-change="loadServers"
        />
      </div>
    </div>

    <!-- 服务器详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="服务器详情"
      width="800px"
    >
      <div v-if="selectedServer" class="server-details">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="服务器名称">{{ selectedServer.name }}</el-descriptions-item>
          <el-descriptions-item label="IP地址">{{ selectedServer.ip }}</el-descriptions-item>
          <el-descriptions-item label="FRP服务端口">{{ selectedServer.frp_port }}</el-descriptions-item>
          <el-descriptions-item label="FRP控制面板端口">{{ selectedServer.frp_dashboard_port }}</el-descriptions-item>
          <el-descriptions-item label="控制面板用户名">{{ selectedServer.frp_dashboard_user || '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="控制面板密码">{{ selectedServer.frp_dashboard_pwd || '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="端口范围">{{ selectedServer.port_range || '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="域名">{{ selectedServer.domain || '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="服务器位置">{{ locationLabel(selectedServer.location) }}</el-descriptions-item>
          <el-descriptions-item label="上行带宽">{{ selectedServer.upload_bandwidth || '无限制' }}Mbps</el-descriptions-item>
          <el-descriptions-item label="下行带宽">{{ selectedServer.download_bandwidth || '无限制' }}Mbps</el-descriptions-item>
          <el-descriptions-item label="成本价格">¥{{ parseFloat(selectedServer.cost_price || 0).toFixed(2) }}/月</el-descriptions-item>
          <el-descriptions-item label="对接价格">¥{{ parseFloat(selectedServer.proxy_price || 0).toFixed(2) }}/月</el-descriptions-item>
          <el-descriptions-item label="售价">¥{{ parseFloat(selectedServer.sale_price || 0).toFixed(2) }}/月</el-descriptions-item>
          <el-descriptions-item label="运行时间">{{ selectedServer.uptime ? selectedServer.uptime + '%' : '未知' }}</el-descriptions-item>
          <el-descriptions-item label="响应时间">{{ selectedServer.response_time ? selectedServer.response_time + 'ms' : '未检测' }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusTagType(selectedServer.status)">
              {{ getStatusText(selectedServer.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="所有者">{{ getOwnerName(selectedServer.owner_id) }}</el-descriptions-item>
          <el-descriptions-item label="最后检查时间">{{ selectedServer.last_check_at ? formatDate(selectedServer.last_check_at) : '从未检查' }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDate(selectedServer.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ formatDate(selectedServer.updated_at) }}</el-descriptions-item>
        </el-descriptions>

        <div v-if="selectedServer.description" style="margin-top: 20px">
          <h4>服务器描述</h4>
          <p>{{ selectedServer.description }}</p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Loading } from '@element-plus/icons-vue'
import { formatDate } from '@/utils'
import { getServers } from '@/api/servers'
import { extractErrorMessage, isApiSuccess, handleApiCall } from '@/utils/error-handler'
import { getUsers } from '@/api/users'
import { getDictOptions as getDictOptionsCached } from '@/utils/datadict'

import { useAuthStore } from '@/stores/auth'
import { ElMessageBox } from 'element-plus'
import request from '@/utils/request'
import axios from 'axios'

// 响应式数据
const loading = ref(false)
const serverList = ref<any[]>([])
const ownerList = ref<any[]>([])
//           (code -> label)
const locationMap = ref<Record<string, string>>({})
const locationLabel = (code: string) => (code ? (locationMap.value[code] || code) : '-')
const loadLocationMap = async () => {
  try {
    const options: any[] = await getDictOptionsCached('server_location')
    const map: Record<string, string> = {}
    ;(options || []).forEach((o: any) => { map[o.item_code] = o.item_value })
    locationMap.value = map
  } catch (e) {
    locationMap.value = {}
  }
}

const selectedServer = ref<any>(null)
const detailDialogVisible = ref(false)
const creatingPackage = ref<Record<number, boolean>>({})

// 获取auth store
const authStore = useAuthStore()

// 搜索表单
const searchForm = reactive({
  name: '',
  owner_id: '',
  region: '',
  status: ''
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 加载服务器列表
const loadServers = async () => {
  try {
    loading.value = true
    const params = {
      name: searchForm.name,
      region: searchForm.region,
      status: searchForm.status,
      page: pagination.page,
      page_size: pagination.pageSize
    }

    const response = await getServers(params)

    if (response) {
      serverList.value = response.items || []
      pagination.total = response.total || 0
    } else {
      serverList.value = []
      pagination.total = 0
    }
  } catch (error) {
    console.error('加载服务器列表失败:', error)
    ElMessage.error('加载服务器列表失败')
  } finally {
    loading.value = false
  }
}

// 加载所有者列表
const loadOwners = async () => {
  try {
    const response = await getUsers({ page: 1, page_size: 1000, role: 'ADMIN' })
    ownerList.value = response.data.items
  } catch (error) {
    console.error('加载所有者列表失败:', error)
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  loadServers()
}

// 重置搜索
const resetSearch = () => {
  Object.assign(searchForm, {
    name: '',
    owner_id: '',
    region: '',
    status: ''
  })
  handleSearch()
}

// 查看详情
const viewDetails = (server: any) => {
  selectedServer.value = server
  detailDialogVisible.value = true
}

// 获取所有者名称
const getOwnerName = (ownerId: number) => {
  if (!ownerList.value || ownerList.value.length === 0) {
    return '加载中...'
  }
  const owner = ownerList.value.find((o: any) => o.id === ownerId)
  return owner?.username || '未知'
}

// 获取状态标签类型
const getStatusTagType = (status: string) => {
  const statusMap: Record<string, string> = {
    active: 'success',
    inactive: 'danger',
    maintenance: 'warning'
  }
  return statusMap[status] || 'info'
}

// 获取状态文本
const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    active: '在线',
    inactive: '离线',
    maintenance: '维护中'
  }
  return statusMap[status] || '未知'
}

// 显示成功对话框
const showSuccessDialog = async (response: any) => {
  await ElMessageBox.alert(
    `套餐创建成功！\n\n` +
    `=== 用户登录信息 ===\n` +
    `用户名：${response.username}\n` +
    `密码：${response.password}\n\n` +
    `=== FRP连接信息 ===\n` +
    `FRP用户名：${response.frp_username}\n` +
    `FRP密码：${response.frp_password}\n` +
    `服务器：${response.server_name}\n` +
    `到期时间：${response.expire_date}\n\n` +
    `请妥善保存以上所有凭据信息！`,
    '创建成功',
    {
      confirmButtonText: '确定',
      type: 'success',
      dangerouslyUseHTMLString: false
    }
  )
  ElMessage.success('套餐创建成功！')
}

// 创建套餐
const createPackage = async (server: any) => {
  let shouldClearLoading = true

  try {
    await ElMessageBox.confirm(
      `确定要为服务器 "${server.name}" 自动创建用户和套餐吗？\n\n系统将自动生成一个普通用户并分配该服务器的套餐，套餐有效期为一个月。`,
      '确认创建套餐',
      {
        confirmButtonText: '确定创建',
        cancelButtonText: '取消',
        type: 'info',
        dangerouslyUseHTMLString: false
      }
    )

    // 设置加载状态
    creatingPackage.value[server.id] = true

    // 强制刷新用户信息以获取最新的数据库token
    try {
      await authStore.refreshUser()
    } catch (error) {
      console.error('刷新用户信息失败:', error)
      ElMessage.error('无法刷新用户信息，请重新登录')
      await authStore.logout()
      window.location.href = '/login'
      shouldClearLoading = false // 页面即将跳转，不需要清除loading
      return
    }

    // 获取当前用户的数据库token（用于API验证）
    const userToken = authStore.user?.token
    if (!userToken) {
      ElMessage.error('无法获取用户token，请重新登录')
      await authStore.logout()
      window.location.href = '/login'
      shouldClearLoading = false // 页面即将跳转，不需要清除loading
      return
    }

    console.log('🔑 使用token进行API调用:', {
      token: userToken,
      tokenLength: userToken.length,
      userId: authStore.user?.id,
      username: authStore.user?.username
    })

    console.log('🚀 开始创建套餐', {
      serverId: server.id,
      serverName: server.name,
      token: userToken.substring(0, 8) + '...',
      fullToken: userToken
    })

    // 调用自动创建用户API - 使用绝对路径，因为这个接口不在 /api/v1 下
    // 现在接口返回纯文本，所以使用 responseType: 'text'
    const response = await axios.get('/auto-create-user', {
      params: {
        token: userToken,
        server_id: server.id
      },
      responseType: 'text'
    })

    console.log('✅ 创建套餐成功', response)

    // 检查响应是否成功 - 现在是纯文本，如果包含"成功"就认为成功
    if (!response.data || !response.data.includes('套餐创建成功')) {
      console.error('创建套餐失败详情:', {
        message: response.data,
        userToken: userToken,
        userId: authStore.user?.id,
        userRole: authStore.user?.role
      })

      // 如果是token验证失败，尝试刷新用户信息后重试
      if (response.data && (response.data.includes('token') || response.data.includes('无效'))) {
        console.warn('Token验证失败，尝试刷新用户信息后重试...')

        try {
          // 强制刷新用户信息
          await authStore.refreshUser()

          // 获取新的token
          const newToken = authStore.user?.token
          if (newToken && newToken !== userToken) {
            console.log('🔄 检测到token已更新，使用新token重试:', newToken)
            // 使用新token重新调用API
            const retryResponse = await fetch(`/auto-create-user?token=${newToken}&server_id=${server.id}`)
            const retryData = await retryResponse.text()

            if (retryData && retryData.includes('套餐创建成功')) {
              // 重试成功，显示成功信息
              await ElMessageBox.alert(
                retryData,
                '创建成功',
                {
                  confirmButtonText: '确定',
                  type: 'success',
                  dangerouslyUseHTMLString: false
                }
              )
              ElMessage.success('套餐创建成功！')
              return // 成功后返回
            }
          }
        } catch (refreshError) {
          console.error('刷新用户信息失败:', refreshError)
        }

        // 如果刷新失败或重试仍然失败，提示重新登录
        ElMessage.error('用户认证已过期，请重新登录')
        await authStore.logout()
        window.location.href = '/login'
        shouldClearLoading = false // 页面即将跳转，不需要清除loading
        return
      }

      ElMessage.error(`创建失败: ${response.data || '未知错误'}`)
      return
    }

    // 显示成功信息 - 直接使用返回的文本
    await ElMessageBox.alert(
      response.data,
      '创建成功',
      {
        confirmButtonText: '确定',
        type: 'success',
        dangerouslyUseHTMLString: false
      }
    )
    ElMessage.success('套餐创建成功！')

  } catch (error) {
    if (error !== 'cancel') {
      console.error('❌ 创建套餐失败:', error)
      const errorMsg = extractErrorMessage(error, '创建失败，请重试')
      ElMessage.error(`创建套餐失败: ${errorMsg}`)
    }
  } finally {
    // 只有在需要清除loading状态时才清除
    if (shouldClearLoading) {
      creatingPackage.value[server.id] = false
    }
  }
}

// 初始化
onMounted(() => {
  loadServers()
  loadOwners()
  loadLocationMap()
})
</script>

<style scoped>
.server-details {
  max-height: 500px;
  overflow-y: auto;
}

/* 页面加载遮罩样式 */
.page-container {
  position: relative;
  min-height: 400px;
}
</style>
