<template>
  <div class="page-container" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <div class="page-header">
      <h1 class="page-title">货源管理</h1>


    </div>

    <!-- 搜索筛选 -->
    <div class="search-container">
      <el-form :model="searchForm" inline>
        <el-form-item label="货源名称">
          <el-input
            v-model="searchForm.name"
            placeholder="请输入货源名称"
            clearable
            @keyup.enter="handleSearch"
          />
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
            <el-option label="可用" value="available" />
            <el-option label="已对接" value="connected" />
            <el-option label="暂停" value="paused" />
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

    <!-- 货源列表 -->
    <div class="table-container">
      <el-table
        v-loading="loading"
        :data="sourceList"
        stripe
        style="width: 100%"
      >
        <template #empty>
          <el-empty description="暂无货源数据" />
        </template>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="服务器名称" min-width="120" />
        <el-table-column prop="ip" label="IP地址" min-width="120" />
        <el-table-column prop="domain" label="域名" min-width="150" />
        <el-table-column prop="owner_name" label="所有者" width="100" />
        <el-table-column prop="frp_port" label="FRP端口" width="100" />
        <el-table-column label="是否已对接" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_connected ? 'success' : 'info'">
              {{ row.is_connected ? '已对接' : '未对接' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="售价" width="100">
          <template #default="{ row }">
            <span v-if="row.is_connected && row.proxy_server">
              ¥{{ row.proxy_server.price }}/月
            </span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getServerStatusTagType(row.status)">
              {{ getServerStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="150">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <el-button type="info" size="small" @click="handleViewDetails(row)">
              详情
            </el-button>

            <!-- 只有已对接的服务器才能上架/下架 -->
            <el-button
              v-if="row.is_connected"
              :type="row.proxy_server?.is_listed ? 'warning' : 'success'"
              size="small"
              @click="handleToggleListing(row)"
            >
              {{ row.proxy_server?.is_listed ? '下架' : '上架' }}
            </el-button>

            <!-- 未对接的服务器显示对接按钮 -->
            <el-button
              v-if="!row.is_connected"
              type="primary"
              size="small"
              @click="handleConnect(row)"
            >
              对接
            </el-button>

            <!-- 已对接的服务器显示重新对接按钮 -->
            <el-button
              v-if="row.is_connected"
              type="warning"
              size="small"
              @click="handleReconnect(row)"
            >
              重新对接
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
          @size-change="loadSources"
          @current-change="loadSources"
        />
      </div>
    </div>

    <!-- 服务器对接对话框 -->
    <el-dialog
      v-model="connectDialogVisible"
      title="对接服务器"
      width="500px"
      @close="resetConnectForm"
    >
      <div v-if="selectedServer" class="connect-info">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="服务器名称">{{ selectedServer.name }}</el-descriptions-item>
          <el-descriptions-item label="服务器IP">{{ selectedServer.ip }}</el-descriptions-item>
          <el-descriptions-item label="服务器位置">{{ locationLabel(selectedServer.location) }}</el-descriptions-item>
          <el-descriptions-item label="对接价格">¥{{ parseFloat(selectedServer.proxy_price || 0).toFixed(2) }}/月</el-descriptions-item>
          <el-descriptions-item label="服务器到期日">{{ selectedServer.expire_date ? formatDate(selectedServer.expire_date) : '未设置' }}</el-descriptions-item>
        </el-descriptions>

        <el-form
          ref="connectFormRef"
          :model="connectForm"
          :rules="connectRules"
          label-width="120px"
          style="margin-top: 20px"
        >
          <el-form-item label="服务器名称" prop="name">
            <el-input v-model="connectForm.name" placeholder="请输入您的服务器名称" />
          </el-form-item>
          <el-form-item label="售价" prop="price">
            <el-input-number
              v-model="connectForm.price"
              :min="0"
              :precision="2"
              placeholder="请输入售价"
              style="width: 100%"
            />
          </el-form-item>
        </el-form>
      </div>

      <template #footer>
        <el-button @click="connectDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleConfirmConnect" :loading="connecting">
          确认对接
        </el-button>
      </template>
    </el-dialog>

    <!-- 服务器详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="服务器详情"
      width="800px"
    >
      <div v-if="selectedServerDetail" class="server-details">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="服务器名称">{{ selectedServerDetail.name }}</el-descriptions-item>
          <el-descriptions-item label="IP地址">{{ selectedServerDetail.ip }}</el-descriptions-item>
          <el-descriptions-item label="FRP服务端口">{{ selectedServerDetail.frp_port }}</el-descriptions-item>
          <el-descriptions-item label="端口范围">{{ selectedServerDetail.port_range || '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="域名">{{ selectedServerDetail.domain || '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="服务器位置">{{ locationLabel(selectedServerDetail.location) || '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="上行带宽">
            {{ selectedServerDetail.upload_bandwidth ? selectedServerDetail.upload_bandwidth + 'Mbps' : '无限制' }}
          </el-descriptions-item>
          <el-descriptions-item label="下行带宽">
            {{ selectedServerDetail.download_bandwidth ? selectedServerDetail.download_bandwidth + 'Mbps' : '无限制' }}
          </el-descriptions-item>
          <el-descriptions-item label="对接价格">¥{{ parseFloat(selectedServerDetail.proxy_price || 0).toFixed(2) }}/月</el-descriptions-item>
          <el-descriptions-item label="服务器描述" span="2">
            {{ selectedServerDetail.description || '暂无描述' }}
          </el-descriptions-item>
          <el-descriptions-item label="延迟测试">
            <span v-if="pingLoading" class="ping-loading">
              <el-icon class="is-loading"><Loading /></el-icon>
              测试中...
            </span>
            <span v-else-if="pingResult && pingResult.avg > 0" :class="getPingClass(pingResult.avg)">
              {{ pingResult.avg }}ms
              <el-tag size="small" :type="getPingTagType(pingResult.avg)" style="margin-left: 8px">
                {{ getPingStatus(pingResult.avg) }}
              </el-tag>
              <div style="font-size: 12px; color: #999; margin-top: 4px;">
                最小: {{ pingResult.min }}ms | 最大: {{ pingResult.max }}ms | 丢包: {{ pingResult.loss }}%
              </div>
            </span>
            <span v-else class="ping-error">测试失败</span>
          </el-descriptions-item>
          <el-descriptions-item label="服务器到期日">{{ selectedServerDetail.expire_date ? formatDate(selectedServerDetail.expire_date) : '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="运行时间">{{ selectedServerDetail.uptime ? selectedServerDetail.uptime + '%' : '未知' }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Loading } from '@element-plus/icons-vue'
import { formatDate } from '@/utils'
import { useAuthStore } from '@/stores/auth'
import request from '@/api/request'
import {
  getServers,
  getServerDetail,
  toggleServerListing
} from '@/api/servers'
import { getAvailableProxyServers, connectProxyServer } from '@/api/proxy-servers'
import { usePing } from '@/utils/pingUtils'

import { getDictOptions as getDictOptionsCached } from '@/utils/datadict'

// 响应式数据
const authStore = useAuthStore()
const loading = ref(false)
const connecting = ref(false)
const sourceList = ref([])
const connectDialogVisible = ref(false)
const detailDialogVisible = ref(false)
const selectedServer = ref(null)
const selectedServerDetail = ref(null)
const connectFormRef = ref(null)
//  (code -> label)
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


// 搜索表单
const searchForm = reactive({
  name: '',
  region: '',
  status: ''
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 对接表单
const connectForm = reactive({
  name: '',
  price: 0
})

// 表单验证规则
const connectRules = {
  name: [{ required: true, message: '请输入服务器名称', trigger: 'blur' }],
  price: [{ required: true, message: '请输入售价', trigger: 'blur' }]
}

// 加载可对接服务器列表
const loadSources = async () => {
  try {
    loading.value = true

    const params = {
      name: searchForm.name || undefined,
      status: searchForm.status || undefined,
      page: pagination.page,
      page_size: pagination.pageSize
    }

    const response = await getAvailableProxyServers(params)

    if (response && response.items) {
      sourceList.value = response.items || []
      pagination.total = response.total || 0
    } else {
      sourceList.value = []
      pagination.total = 0
    }
  } catch (error: any) {
    const errorMsg = error.response?.data?.detail || error.message || '加载可对接服务器列表失败'
    ElMessage.error(errorMsg)
    sourceList.value = []
    pagination.total = 0
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  loadSources()
}

// 重置搜索
const resetSearch = () => {
  Object.assign(searchForm, {
    name: '',
    region: '',
    status: ''
  })
  handleSearch()
}



// 编辑货源
const handleEdit = (source: any) => {
  isEdit.value = true
  Object.assign(sourceForm, source)
  dialogVisible.value = true
}

// 查看服务器详情
const handleViewDetails = async (server: any) => {
  try {
    console.log('🔍 查看服务器详情:', server)

    // 使用专门的货源详情API
    const response = await request({
      url: `/proxy-servers/server/${server.id}/detail`,
      method: 'get'
    })

    console.log('✅ 服务器详情获取成功:', response)
    selectedServerDetail.value = response
    detailDialogVisible.value = true
    pingResult.value = null // 重置延迟结果

    // 自动开始延迟测试
    await handlePingTest()
  } catch (error: any) {
    console.error('获取服务器详情失败:', error)
    const errorMsg = error.response?.data?.detail || error.message || '获取服务器详情失败'
    ElMessage.error(errorMsg)
  }
}

// 切换上架/下架状态
const handleToggleListing = async (server: any) => {
  try {
    if (!server.is_connected || !server.proxy_server) {
      ElMessage.error('只有已对接的服务器才能进行上架/下架操作')
      return
    }

    const action = server.proxy_server.is_listed ? '下架' : '上架'
    await ElMessageBox.confirm(
      `确定要${action}代理服务器"${server.proxy_server.name}"吗？`,
      `确认${action}`,
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    console.log('🔄 切换上架状态:', server.proxy_server.id, action)

    const response = await request({
      url: `/proxy-servers/${server.proxy_server.id}/toggle-listing`,
      method: 'put'
    })

    console.log('✅ 上架状态切换成功:', response)
    ElMessage.success(response.message)
    loadSources()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('切换服务器状态失败:', error)
      const errorMsg = error.response?.data?.detail || error.message || '操作失败'
      ElMessage.error(errorMsg)
    }
  }
}



// 对接服务器
const handleConnect = (server: any) => {
  console.log('🔍 对接服务器数据:', server)
  console.log('🔍 服务器到期日:', server.expire_date)
  console.log('🔍 服务器位置:', server.location)
  console.log('🔍 对接价格:', server.proxy_price)

  selectedServer.value = server
  connectForm.name = `${server.name}-代理`
  connectForm.price = 0
  connectDialogVisible.value = true
}

// 重新对接服务器
const handleReconnect = (server: any) => {
  selectedServer.value = server
  // 如果已经对接过，使用现有的名称和价格
  if (server.proxy_server) {
    connectForm.name = server.proxy_server.name
    connectForm.price = server.proxy_server.price
  } else {
    connectForm.name = `${server.name}-代理`
    connectForm.price = 0
  }
  connectDialogVisible.value = true
}

// 确认对接
const handleConfirmConnect = async () => {
  try {
    await connectFormRef.value?.validate()
    connecting.value = true

    const connectData = {
      name: connectForm.name,
      server_id: selectedServer.value.id,
      price: connectForm.price
    }

    console.log('🔄 开始对接服务器:', connectData)

    const response = await connectProxyServer(connectData)
    console.log('✅ 对接成功:', response)

    ElMessage.success('服务器对接成功')
    connectDialogVisible.value = false

    // 重置表单
    connectForm.name = ''
    connectForm.price = 0

    loadSources()
  } catch (error: any) {
    console.error('对接服务器失败:', error)
    const errorMsg = error.response?.data?.detail || error.message || '对接服务器失败'
    ElMessage.error(errorMsg)
  } finally {
    connecting.value = false
  }
}

// 重置对接表单
const resetConnectForm = () => {
  connectForm.name = ''
  selectedServer.value = null
}



// 获取状态标签类型
const getStatusTagType = (status: string) => {
  const statusMap: Record<string, string> = {
    available: 'success',
    connected: 'warning',
    paused: 'danger'
  }
  return statusMap[status] || 'info'
}

// 获取状态文本
const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    available: '可用',
    connected: '已对接',
    paused: '暂停'
  }
  return statusMap[status] || '未知'
}

// 获取服务器状态标签类型
const getServerStatusTagType = (status: string) => {
  const statusMap: Record<string, string> = {
    active: 'success',
    inactive: 'warning',
    maintenance: 'danger'
  }
  return statusMap[status] || 'info'
}

// 获取服务器状态文本
const getServerStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    active: '正常',
    inactive: '停用',
    maintenance: '维护中'
  }
  return statusMap[status] || '未知'
}

// 使用统一的延迟测试工具
const { pingLoading, pingResult, startPingTest, getPingStatus, getPingTagType, getPingClass } = usePing()

// 开始延迟测试
const handlePingTest = async () => {
  if (!selectedServerDetail.value) return

  console.log('🔍 开始延迟测试:', selectedServerDetail.value.ip)
  await startPingTest(selectedServerDetail.value.id)
}

// 初始化
onMounted(() => {
  loadSources()
  loadLocationMap()
})
</script>

<style scoped>
.server-details {
  max-height: 500px;
  overflow-y: auto;
}

/* 延迟测试样式 */
.ping-loading {
  color: #409eff;
  display: flex;
  align-items: center;
  gap: 4px;
}

.ping-excellent {
  color: #67c23a;
  font-weight: bold;
}

.ping-good {
  color: #95d475;
  font-weight: bold;
}

.ping-fair {
  color: #e6a23c;
  font-weight: bold;
}

.ping-poor {
  color: #f56c6c;
  font-weight: bold;
}

.ping-failed {
  color: #f56c6c;
}

.ping-error {
  color: #f56c6c;
}

/* 连接信息样式 */
.connect-info {
  margin-top: 20px;
}

/* 表格样式优化 */
.el-table {
  font-size: 14px;
}

.el-table .el-table__cell {
  padding: 8px 0;
}

/* 操作按钮样式 */
.el-button + .el-button {
  margin-left: 8px;
}

/* 搜索表单样式 */
.search-form {
  margin-bottom: 20px;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 4px;
}

.search-form .el-form-item {
  margin-bottom: 0;
}

/* 页面加载遮罩样式 */
.page-container {
  position: relative;
  min-height: 400px;
}
</style>
