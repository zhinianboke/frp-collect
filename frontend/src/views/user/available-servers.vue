<template>
  <div class="page-container" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <div class="page-header">
      <h1 class="page-title">服务器管理</h1>
      <p class="page-description">查看服务器信息（只读）</p>
      <div v-if="userInfo" class="user-info">
        <el-tag v-if="userInfo.parent_admin_id" type="info" size="small">
          关联管理员的服务器
        </el-tag>
        <el-tag v-else type="warning" size="small">
          所有服务器（无关联管理员）
        </el-tag>
      </div>
    </div>

    <!-- 筛选条件 -->
    <div class="filter-section">
      <el-form :model="filterForm" inline>
        <el-form-item label="地区">
          <el-select v-model="filterForm.region" placeholder="请选择地区" clearable style="width: 150px">
            <el-option 
              v-for="item in locationOptions" 
              :key="item.item_code" 
              :label="item.item_value" 
              :value="item.item_code"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="价格范围">
          <el-select v-model="filterForm.priceRange" placeholder="请选择价格范围" clearable style="width: 150px">
            <el-option label="0-100元" value="0-100" />
            <el-option label="100-300元" value="100-300" />
            <el-option label="300-500元" value="300-500" />
            <el-option label="500元以上" value="500+" />
          </el-select>
        </el-form-item>
        <el-form-item label="带宽">
          <el-select v-model="filterForm.bandwidth" placeholder="请选择带宽" clearable style="width: 120px">
            <el-option label="10Mbps" value="10" />
            <el-option label="50Mbps" value="50" />
            <el-option label="100Mbps" value="100" />
            <el-option label="不限制" value="unlimited" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleFilter">
            <el-icon><Search /></el-icon>
            筛选
          </el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 服务器列表 -->
    <div class="servers-table">
      <el-table
        :data="serverList"
        stripe
        style="width: 100%"
        empty-text="暂无服务器数据"
      >
        <el-table-column prop="name" label="服务器名称" width="150">
          <template #default="{ row }">
            <div class="server-name">
              <el-icon><Monitor /></el-icon>
              <span>{{ row.name }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="location" label="地区" width="100">
          <template #default="{ row }">
            <el-tag :type="getLocationTagType(row.location)" size="small">
              {{ locationLabel(row.location) }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="ip" label="IP地址" width="140">
          <template #default="{ row }">
            <div class="ip-address">
              <el-icon><Connection /></el-icon>
              <span>{{ row.ip }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="domain" label="域名" width="150">
          <template #default="{ row }">
            <span>{{ row.domain || '未设置' }}</span>
          </template>
        </el-table-column>

        <el-table-column prop="frp_port" label="FRP端口" width="100">
          <template #default="{ row }">
            <span>{{ row.frp_port }}</span>
          </template>
        </el-table-column>

        <el-table-column label="上行带宽" width="100">
          <template #default="{ row }">
            <span>{{ row.upload_bandwidth || '无限制' }}Mbps</span>
          </template>
        </el-table-column>

        <el-table-column label="下行带宽" width="100">
          <template #default="{ row }">
            <span>{{ row.download_bandwidth || '无限制' }}Mbps</span>
          </template>
        </el-table-column>



        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <div class="status-tags">
              <el-tag
                :type="row.status === 'active' ? 'success' : 'danger'"
                size="small"
              >
                {{ row.status === 'active' ? '在线' : '离线' }}
              </el-tag>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="稳定性" width="100">
          <template #default="{ row }">
            <el-tag type="success" size="small">
              {{ row.uptime }}%
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column label="服务器类型" width="120" v-if="userInfo && userInfo.parent_admin_id">
          <template #default="{ row }">
            <div class="server-type">
              <el-tag
                :type="row.is_proxy_server ? 'warning' : 'primary'"
                size="small"
              >
                {{ row.is_proxy_server ? '对接服务器' : '自有服务器' }}
              </el-tag>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="剩余端口数" width="120">
          <template #default="{ row }">
            <div class="port-info">
              <span v-if="row.port_stats" class="port-count">
                {{ row.port_stats.available_ports }}/{{ row.port_stats.total_ports }}
              </span>
              <span v-else class="port-count">
                未知
              </span>
              <div v-if="row.port_stats" class="port-range">
                <small>{{ row.port_stats.port_range }}</small>
              </div>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="价格" width="120">
          <template #default="{ row }">
            <div class="price-info">
              <span class="price">
                ¥{{ getServerPrice(row) }}/月
              </span>
              <!-- 普通用户不显示对接名称信息 -->
            </div>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <div class="action-buttons">
              <el-button
                type="primary"
                size="small"
                @click="handleViewDetails(row)"
              >
                查看详情
              </el-button>
              <el-button
                type="success"
                size="small"
                @click="handleTryServer(row)"
                :disabled="tryingServers[row.id]"
                style="width: 80px;"
              >
                <el-icon v-if="tryingServers[row.id]" class="is-loading"><Loading /></el-icon>
                <span>{{ tryingServers[row.id] ? '试用中...' : '试用' }}</span>
              </el-button>
              <el-button
                type="warning"
                size="small"
                @click="handlePurchaseServer(row)"
                style="width: 60px;"
              >
                购买
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 分页 -->
    <div class="pagination-container">
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[8, 16, 24, 32]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadServers"
        @current-change="loadServers"
      />
    </div>

    <!-- 服务器详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="服务器详情"
      width="600px"
    >
      <div v-if="selectedServer" class="server-details">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="服务器名称">{{ selectedServer.name }}</el-descriptions-item>
          <el-descriptions-item label="IP地址">{{ selectedServer.ip }}</el-descriptions-item>
          <el-descriptions-item label="域名">{{ selectedServer.domain || '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="FRP端口">{{ selectedServer.frp_port }}</el-descriptions-item>
          <el-descriptions-item label="端口范围">{{ selectedServer.port_range }}</el-descriptions-item>
          <el-descriptions-item label="剩余端口数">
            <span v-if="selectedServer.port_stats">
              {{ selectedServer.port_stats.available_ports }}/{{ selectedServer.port_stats.total_ports }}
              <el-tag type="info" size="small" style="margin-left: 8px;">
                剩余 {{ selectedServer.port_stats.available_ports }} 个
              </el-tag>
            </span>
            <span v-else>未知</span>
          </el-descriptions-item>
          <el-descriptions-item label="地区">{{ locationLabel(selectedServer.location) }}</el-descriptions-item>
          <el-descriptions-item label="上行带宽">{{ selectedServer.upload_bandwidth || '无限制' }}Mbps</el-descriptions-item>
          <el-descriptions-item label="下行带宽">{{ selectedServer.download_bandwidth || '无限制' }}Mbps</el-descriptions-item>
          <el-descriptions-item label="延迟">
            <span v-if="pingLoading">
              <el-icon class="is-loading"><Loading /></el-icon>
              测试中...
            </span>
            <span v-else-if="pingResult !== null">
              {{ pingResult }}ms
            </span>
            <span v-else>
              <el-button type="text" size="small" @click="testPing">测试延迟</el-button>
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="稳定性" v-if="selectedServer.uptime">{{ selectedServer.uptime }}%</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="selectedServer.status === 'active' ? 'success' : 'danger'">
              {{ selectedServer.status === 'active' ? '在线' : '离线' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="价格">
            <div class="price-detail">
              <span class="price">¥{{ getServerPrice(selectedServer) }}/月</span>
              <!-- 普通用户不显示对接信息 -->
            </div>
          </el-descriptions-item>
        </el-descriptions>
        
        <div class="server-stats" v-if="selectedServer.stats">
          <h4>服务器统计</h4>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="CPU使用率" v-if="selectedServer.stats.cpu_usage !== undefined">
              {{ selectedServer.stats.cpu_usage }}%
            </el-descriptions-item>
            <el-descriptions-item label="内存使用率" v-if="selectedServer.stats.memory_usage !== undefined">
              {{ selectedServer.stats.memory_usage }}%
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <div class="server-features-detail">
          <h4>服务器特性</h4>
          <el-tag type="success" class="feature-tag">
            {{ locationLabel(selectedServer.location) }}节点
          </el-tag>
          <el-tag class="feature-tag" v-if="selectedServer.upload_bandwidth">
            {{ selectedServer.upload_bandwidth }}M上传
          </el-tag>
          <el-tag class="feature-tag" v-if="selectedServer.download_bandwidth">
            {{ selectedServer.download_bandwidth }}M下载
          </el-tag>
          <el-tag type="success" class="feature-tag" v-if="selectedServer.uptime">
            稳定性{{ selectedServer.uptime }}%
          </el-tag>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Monitor, Connection, Timer, Loading } from '@element-plus/icons-vue'
import { getServers, getServerDetail } from '@/api/servers'
import { createTestFrp } from '@/api/frp'
import { useAuthStore } from '@/stores/auth'
import { getProfile } from '@/api/profile'
import { getLocationTagType, estimateLatency } from '@/utils/locationUtils'
import { getDictOptions } from '@/utils/datadict'
import { pingServer } from '@/utils/pingUtils'

// 响应式数据
const loading = ref(false)
const serverList = ref([])
const selectedServer = ref(null)
const detailDialogVisible = ref(false)
const userInfo = ref(null)
const pingLoading = ref(false)
const pingResult = ref(null)
const tryingServers = ref({})

// 获取认证store
const authStore = useAuthStore()

// 地区字典映射
const locationMap = ref<Record<string, string>>({})
const locationOptions = ref<any[]>([])  // 地区选项列表
const locationLabel = (code: string) => (code ? (locationMap.value[code] || code) : '-')

// 加载地区字典映射
const loadLocationMap = async () => {
  try {
    const options: any[] = await getDictOptions('server_location')
    const map: Record<string, string> = {}
    ;(options || []).forEach((o: any) => { map[o.item_code] = o.item_value })
    locationMap.value = map
    locationOptions.value = options  // 保存选项列表供下拉框使用
    console.log('✅ 地区字典加载成功:', locationMap.value)
  } catch (e) {
    console.error('❌ 地区字典加载失败:', e)
    locationMap.value = {}
    locationOptions.value = []
  }
}

// 筛选表单
const filterForm = reactive({
  region: '',
  priceRange: '',
  bandwidth: ''
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 8,
  total: 0
})

// 加载服务器列表
const loadServers = async (retryCount = 0) => {
  try {
    loading.value = true

    const params = {
      region: filterForm.region || undefined, // 使用region参数进行地区搜索
      page: pagination.page,
      page_size: pagination.pageSize
    }

    console.log('🔄 开始加载服务器列表...', { params, retryCount })

    const response = await getServers(params)
    console.log('🔍 服务器API响应:', response)

    if (response && response.items) {
      serverList.value = response.items || []
      pagination.total = response.total || 0
      console.log('✅ 服务器列表加载成功:', serverList.value)
      console.log('📊 分页信息:', { total: pagination.total, page: pagination.page })
    } else {
      serverList.value = []
      pagination.total = 0
      console.log('⚠️ 服务器API返回空数据或格式错误')
    }
  } catch (error: any) {
    console.error('加载服务器列表失败:', error)

    // 如果是超时错误且重试次数少于3次，则重试
    if (error.code === 'ECONNABORTED' && retryCount < 3) {
      console.log(`⏰ 请求超时，正在进行第 ${retryCount + 1} 次重试...`)
      ElMessage.warning(`请求超时，正在重试... (${retryCount + 1}/3)`)

      // 延迟2秒后重试
      setTimeout(() => {
        loadServers(retryCount + 1)
      }, 2000)
      return
    }

    // 显示具体的错误信息
    let errorMessage = '加载服务器列表失败'
    if (error.code === 'ECONNABORTED') {
      errorMessage = '请求超时，请检查网络连接或稍后重试'
    } else if (error.response) {
      errorMessage = error.response.data?.detail || `服务器错误: ${error.response.status}`
    } else if (error.request) {
      errorMessage = '网络连接失败，请检查网络'
    }

    ElMessage.error(errorMessage)
    serverList.value = []
    pagination.total = 0
  } finally {
    loading.value = false
  }
}

// 加载用户信息
const loadUserInfo = async () => {
  try {
    const response = await getProfile()
    userInfo.value = response.data
  } catch (error) {
    console.error('加载用户信息失败:', error)
  }
}

// 获取服务器价格
const getServerPrice = (server: any) => {
  // 根据 is_proxy_server 字段控制显示的价格
  if (server.is_proxy_server) {
    // 对接服务器：显示 proxy_price，隐藏 sale_price
    return parseFloat(server.proxy_price || 0).toFixed(2)
  } else {
    // 自有服务器：显示 sale_price，隐藏 proxy_price
    return parseFloat(server.sale_price || 0).toFixed(2)
  }
}



// 筛选
const handleFilter = () => {
  pagination.page = 1
  loadServers()
}

// 重置筛选
const resetFilter = () => {
  Object.assign(filterForm, {
    region: '',
    priceRange: '',
    bandwidth: ''
  })
  handleFilter()
}

// 查看详情
const handleViewDetails = async (server: any) => {
  try {
    // 调用API获取完整的服务器详情（包括对接信息）
    console.log('🔍 调用服务器详情API，服务器ID:', server.id)
    const response = await getServerDetail(server.id)
    console.log('✅ 服务器详情API响应:', response)
    console.log('📍 服务器IP地址:', response.ip)

    selectedServer.value = response
    detailDialogVisible.value = true

    // 重置ping状态
    pingResult.value = null
    pingLoading.value = false

    // 自动开始ping测试
    setTimeout(() => {
      testPing()
    }, 500) // 延迟500ms开始测试，让对话框先显示
  } catch (error: any) {
    console.error('获取服务器详情失败:', error)
    // 如果API调用失败，使用列表中的数据作为备选
    selectedServer.value = server
    detailDialogVisible.value = true

    // 重置ping状态
    pingResult.value = null
    pingLoading.value = false

    const errorMsg = error.response?.data?.detail || error.message || '获取服务器详情失败'
    ElMessage.warning(`获取详细信息失败，显示基本信息: ${errorMsg}`)
  }
}

// 测试ping延迟
const testPing = async () => {
  console.log('🏓 开始ping测试')
  console.log('📊 selectedServer.value:', selectedServer.value)
  console.log('📍 selectedServer.value.id:', selectedServer.value?.id)

  if (!selectedServer.value || !selectedServer.value.id) {
    console.error('❌ 无法获取服务器ID')
    ElMessage.error('无法获取服务器信息')
    return
  }

  pingLoading.value = true
  pingResult.value = null

  try {
    // 使用统一的延迟测试服务
    const result = await pingServer(selectedServer.value.id)
    
    if (result.avg > 0) {
      pingResult.value = result.avg
      console.log(`✅ 延迟测试完成: ${pingResult.value}ms`)
      ElMessage.success(`延迟测试完成: ${pingResult.value}ms`)
    } else {
      pingResult.value = null
      ElMessage.warning('服务器无响应')
    }

  } catch (error: any) {
    console.error('Ping测试失败:', error)
    pingResult.value = null
    ElMessage.error('延迟测试失败，请稍后重试')
  } finally {
    pingLoading.value = false
  }
}

// 试用服务器
const handleTryServer = async (server: any) => {
  try {
    // 设置加载状态
    tryingServers.value[server.id] = true

    // 检查用户登录状态
    console.log('🔍 检查用户登录状态:', {
      isAuthenticated: authStore.isAuthenticated,
      hasUser: !!authStore.user,
      hasToken: !!authStore.token,
      user: authStore.user
    })

    if (!authStore.isAuthenticated || !authStore.user || !authStore.token) {
      ElMessage.error('请先登录')
      return
    }

    // 获取用户信息
    const userToken = authStore.user.token  // 使用用户的API token
    const userId = String(authStore.user.id)

    console.log('📝 准备调用API:', {
      userToken: userToken ? '***' + userToken.slice(-4) : 'null',
      userId,
      serverId: server.id,
      userObject: authStore.user
    })

    if (!userToken) {
      ElMessage.error('用户token不存在，请重新登录')
      return
    }

    // 调用创建测试FRP配置API
    const response = await createTestFrp({
      token: userToken,  // 后端API需要这个token字段进行验证
      server_id: server.id,
      user_id: userId
    })

    if (response.success) {
      ElMessage.success('试用配置创建成功！')

      // 显示试用配置信息
      ElMessageBox.alert(
        `
        <div style="text-align: left;">
          <h4>试用配置信息</h4>
          <p><strong>服务器:</strong> ${response.data.server_name}</p>
          <p><strong>服务器IP:</strong> ${response.data.server_ip}</p>
          <p><strong>管理端口:</strong> ${response.data.server_port}</p>
          <p><strong>FRP用户名:</strong> ${response.data.username}</p>
          <p><strong>FRP密码:</strong> ${response.data.token}</p>
          <p><strong>有效期:</strong> ${response.data.valid_date} 至 ${response.data.expire_date}</p>
          <br>
          <p style="color: #f56c6c; font-size: 12px;">
            注意：试用配置仅限当日使用，请及时测试。
          </p>
        </div>
        `,
        '试用配置创建成功',
        {
          dangerouslyUseHTMLString: true,
          confirmButtonText: '我知道了',
          type: 'success'
        }
      )
    } else {
      ElMessage.error(response.message || '试用配置创建失败')
    }

  } catch (error) {
    console.error('试用服务器失败:', error)

    if (error.response && error.response.data) {
      const errorMsg = error.response.data.detail || error.response.data.message || '试用配置创建失败'
      ElMessage.error(errorMsg)
    } else {
      ElMessage.error('网络错误，请稍后重试')
    }
  } finally {
    // 清除加载状态
    tryingServers.value[server.id] = false
  }
}

// 购买服务器
const handlePurchaseServer = (server: any) => {
  console.log('🛒 购买服务器:', server)
  ElMessage.info('购买功能开发中，敬请期待！')

  // TODO: 实现购买逻辑
  // 1. 检查用户登录状态
  // 2. 显示购买套餐选择对话框
  // 3. 处理支付流程
  // 4. 创建订单
}





// 初始化
onMounted(() => {
  loadLocationMap()  // 先加载地区字典
  loadUserInfo()
  loadServers()  // 修复：正确的函数名是loadServers而不是loadServerList
})

</script>

<style scoped>
.page-header .user-info {
  margin-top: 10px;
}

.filter-section {
  margin-bottom: 20px;
  padding: 20px;
  background: var(--el-bg-color-page);
  border-radius: 8px;
}

.servers-table {
  margin-bottom: 20px;
}

.server-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.server-name .el-icon {
  color: var(--el-color-primary);
}

.ip-address {
  display: flex;
  align-items: center;
  gap: 8px;
}

.ip-address .el-icon {
  color: var(--el-color-primary);
}

.status-tags {
  display: flex;
  gap: 4px;
}

.price-info {
  text-align: left;
}

.price {
  font-weight: 600;
  color: var(--el-color-primary);
}

.proxy-info {
  margin-top: 2px;
}

.proxy-info small {
  color: var(--el-color-info);
  font-size: 11px;
}

.server-type {
  display: flex;
  justify-content: center;
}

/* 表格行悬停效果 */
:deep(.el-table__row:hover) {
  background-color: var(--el-fill-color-light);
}

/* 服务器详情样式 */
.server-details {
  padding: 10px 0;
}

.server-stats {
  margin-top: 20px;
}

.server-stats h4 {
  margin-bottom: 10px;
  color: var(--el-text-color-primary);
}

.server-features-detail {
  margin-top: 20px;
}

.server-features-detail h4 {
  margin-bottom: 10px;
  color: var(--el-text-color-primary);
}

.feature-tag {
  margin-right: 8px;
  margin-bottom: 8px;
  background-color: var(--el-fill-color-light);
  color: var(--el-text-color-primary);
  border: 1px solid var(--el-border-color-light);
}

/* 确保特定类型的标签有合适的颜色 */
.feature-tag.el-tag--success {
  background-color: var(--el-color-success-light-9);
  color: var(--el-color-success);
  border-color: var(--el-color-success-light-5);
}

.feature-tag.el-tag--warning {
  background-color: var(--el-color-warning-light-9);
  color: var(--el-color-warning-dark-2);
  border-color: var(--el-color-warning-light-5);
}

/* Ping测试样式 */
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

/* 操作按钮样式 */
.action-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: nowrap;
  align-items: center;
}

.action-buttons .el-button {
  margin: 0;
}



.purchase-form .server-summary {
  margin-bottom: 20px;
  padding: 15px;
  background: var(--el-bg-color-page);
  border-radius: 6px;
}

.purchase-form .server-summary h4 {
  margin: 0 0 5px 0;
}

.total-price {
  font-size: 18px;
  font-weight: bold;
  color: var(--el-color-primary);
}

.discount-info {
  font-size: 12px;
  color: var(--el-color-success);
}

.balance-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.server-details .server-description,
.server-details .server-features-detail {
  margin-top: 20px;
}

.server-details h4 {
  margin-bottom: 10px;
  color: var(--el-text-color-primary);
}

.price-detail {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.price-detail .price {
  font-size: 16px;
  font-weight: bold;
  color: var(--el-color-primary);
}

.price-detail .proxy-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.price-detail .proxy-info small {
  color: var(--el-text-color-regular);
}

/* 端口信息样式 */
.port-info {
  text-align: center;
}

.port-count {
  font-weight: bold;
  color: var(--el-color-primary);
  font-size: 14px;
}

.port-range {
  margin-top: 2px;
  color: var(--el-text-color-secondary);
  font-size: 11px;
}

/* 页面加载遮罩样式 */
.page-container {
  position: relative;
  min-height: 400px;
}
</style>
