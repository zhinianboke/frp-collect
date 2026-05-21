<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">服务器管理</h1>
      <p class="page-description">管理自有和对接服务器</p>
    </div>

    <!-- 搜索筛选和操作按钮 -->
    <div class="search-container">
      <el-row :gutter="20" justify="space-between" align="middle">
        <el-col :span="20">
          <el-form :model="searchForm" inline>
            <el-form-item label="服务器名称">
              <el-input
                v-model="searchForm.name"
                placeholder="请输入服务器名称"
                clearable
                @keyup.enter="handleSearch"
              />
            </el-form-item>
            <el-form-item label="位置">
              <ServerLocationSelect
                v-model="searchForm.location"
                placeholder="请选择位置"
                style="width: 120px"
              />
            </el-form-item>
            <el-form-item label="状态">
              <el-select v-model="searchForm.status" placeholder="请选择状态" clearable style="width: 120px">
                <el-option label="正常" value="active" />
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
        </el-col>
        <el-col :span="4" style="text-align: right">
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            添加服务器
          </el-button>
        </el-col>
      </el-row>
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
        <el-table-column prop="name" label="服务器名称" min-width="150" />
        <el-table-column prop="ip" label="IP地址" width="140" />
        <el-table-column prop="frp_port" label="FRP端口" width="100" />
        <el-table-column prop="frp_dashboard_port" label="控制面板端口" width="120" />
        <el-table-column prop="port_range" label="端口范围" width="120" />
        <el-table-column label="位置" width="120">
          <template #default="{ row }">
            {{ locationLabel(row.location) }}
          </template>
        </el-table-column>
        <el-table-column label="带宽" width="120">
          <template #default="{ row }">
            {{ formatBandwidth(row.upload_bandwidth, row.download_bandwidth) }}
          </template>
        </el-table-column>
        <el-table-column label="价格" width="200">
          <template #default="{ row }">
            <div class="price-info">
              <div>成本: ¥{{ parseFloat(row.cost_price || 0).toFixed(2) }}/月</div>
              <div v-if="row.proxy_price">对接: ¥{{ parseFloat(row.proxy_price || 0).toFixed(2) }}/月</div>
              <div>售价: ¥{{ parseFloat(row.sale_price || 0).toFixed(2) }}/月</div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusTagType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="剩余端口" width="120">
          <template #default="{ row }">
            <span v-if="row.port_stats">
              {{ row.port_stats.available_ports }}/{{ row.port_stats.total_ports }}
            </span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="360" fixed="right">
          <template #default="{ row }">
            <el-button type="info" size="small" @click="handleViewDetails(row)">
              详情
            </el-button>
            <el-button type="primary" size="small" @click="handleEdit(row)">
              编辑
            </el-button>
            <el-button
              :type="row.is_listed ? 'warning' : 'success'"
              size="small"
              @click="handleToggleListing(row)"
            >
              {{ row.is_listed ? '下架' : '上架' }}
            </el-button>
            <el-button
              type="success"
              size="small"
              @click="createPackage(row)"
              :disabled="creatingPackage[row.id]"
              style="margin-left: 4px;"
            >
              <el-icon v-if="creatingPackage[row.id]" class="is-loading" style="margin-right: 4px;">
                <Loading />
              </el-icon>
              创建套餐
            </el-button>
            <el-button type="danger" size="small" @click="handleDelete(row)">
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
          @size-change="loadServers"
          @current-change="loadServers"
        />
      </div>
    </div>

    <!-- 服务器编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑服务器' : '添加服务器'"
      width="800px"
      @close="resetForm"
    >
      <el-form
        ref="serverFormRef"
        :model="serverForm"
        :rules="serverRules"
        label-width="140px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="服务器名称" prop="name">
              <el-input v-model="serverForm.name" placeholder="请输入服务器名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="IP地址" prop="ip">
              <el-input v-model="serverForm.ip" placeholder="请输入IP地址" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="FRP服务端口" prop="frp_port">
              <el-input-number
                v-model="serverForm.frp_port"
                :min="1"
                :max="65535"
                placeholder="请输入FRP服务端口"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="FRP控制面板端口" prop="frp_dashboard_port">
              <el-input-number
                v-model="serverForm.frp_dashboard_port"
                :min="1"
                :max="65535"
                placeholder="请输入控制面板端口"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="FRP控制面板用户名" prop="frp_dashboard_user">
              <el-input v-model="serverForm.frp_dashboard_user" placeholder="请输入控制面板用户名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="FRP控制面板密码" prop="frp_dashboard_pwd">
              <el-input
                v-model="serverForm.frp_dashboard_pwd"
                type="password"
                placeholder="请输入控制面板密码"
                show-password
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="端口范围" prop="port_range">
              <el-input v-model="serverForm.port_range" placeholder="例如: 10000-20000" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="域名" prop="domain">
              <el-input v-model="serverForm.domain" placeholder="请输入域名（可选）" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="上行带宽(Mbps)" prop="upload_bandwidth">
              <el-input-number
                v-model="serverForm.upload_bandwidth"
                :min="1"
                placeholder="请输入上行带宽"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="下行带宽(Mbps)" prop="download_bandwidth">
              <el-input-number
                v-model="serverForm.download_bandwidth"
                :min="1"
                placeholder="请输入下行带宽"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="成本价格(每月)" prop="cost_price">
              <el-input-number
                v-model="serverForm.cost_price"
                :min="0"
                :precision="2"
                placeholder="请输入成本价格"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="对接价格(每月)" prop="proxy_price">
              <el-input-number
                v-model="serverForm.proxy_price"
                :min="0"
                :precision="2"
                placeholder="请输入对接价格"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="是否可对接" prop="is_proxy">
              <el-radio-group v-model="serverForm.is_proxy">
                <el-radio :label="true">是</el-radio>
                <el-radio :label="false">否</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="服务器到期日" prop="expire_date">
              <SimpleDateTimePicker
                v-model="serverForm.expire_date"
                placeholder="请选择服务器到期日期"
                :disable-past="true"
                @change="handleExpireDateChange"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="售价(每月)" prop="sale_price">
              <el-input-number
                v-model="serverForm.sale_price"
                :min="0"
                :precision="2"
                placeholder="请输入售价"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <!-- 空列，保持布局平衡 -->
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="服务器位置" prop="location">
              <ServerLocationSelect v-model="serverForm.location" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="服务器状态" prop="status">
              <el-select v-model="serverForm.status" placeholder="请选择状态" style="width: 100%">
                <el-option label="正常" value="active" />
                <el-option label="维护中" value="maintenance" />
                <el-option label="离线" value="inactive" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="服务器描述" prop="description">
          <el-input
            v-model="serverForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入服务器描述"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave" :disabled="saving">
          <el-icon v-if="saving" class="is-loading"><Loading /></el-icon>
          {{ isEdit ? '更新' : '创建' }}
        </el-button>
      </template>
    </el-dialog>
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
          <el-descriptions-item label="是否可对接">
            <el-tag :type="selectedServer.is_proxy ? 'success' : 'info'">
              {{ selectedServer.is_proxy ? '是' : '否' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="服务器到期日">{{ selectedServer.expire_date ? formatDate(selectedServer.expire_date) : '未设置' }}</el-descriptions-item>
          <el-descriptions-item label="运行时间">{{ selectedServer.uptime ? selectedServer.uptime + '%' : '未知' }}</el-descriptions-item>
          <el-descriptions-item label="响应时间">
            <span v-if="pingLoading">
              <el-icon class="is-loading"><Loading /></el-icon>
              测试中...
            </span>
            <span v-else-if="pingResult !== null">
              {{ pingResult }}ms
            </span>
            <span v-else-if="selectedServer.response_time">
              {{ selectedServer.response_time }}ms
              <el-button type="text" size="small" @click="testPing" style="margin-left: 8px;">重新测试</el-button>
            </span>
            <span v-else>
              <el-button type="text" size="small" @click="testPing">测试延迟</el-button>
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusTagType(selectedServer.status)">
              {{ getStatusText(selectedServer.status) }}
            </el-tag>
          </el-descriptions-item>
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
import { ref, reactive, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, Loading } from '@element-plus/icons-vue'
import { formatDate } from '@/utils'
import { pingServer } from '@/utils/pingUtils'
import { getLocationName } from '@/utils/locationUtils'
import ServerLocationSelect from '@/components/ServerLocationSelect.vue'
import SimpleDateTimePicker from '@/components/SimpleDateTimePicker.vue'
import {
  getServers,
  createServer,
  updateServer,
  deleteServer,
  getServerDetail,
  toggleServerListing
} from '@/api/servers'
import { extractErrorMessage, isApiSuccess, handleApiCall } from '@/utils/error-handler'
import { useAuthStore } from '@/stores/auth'
import request from '@/utils/request'
import axios from 'axios'
import { getDictOptions as getDictOptionsCached } from '@/utils/datadict'


// 响应式数据
const loading = ref(false)
const saving = ref(false)
const serverList = ref([])
const selectedServer = ref(null)
const dialogVisible = ref(false)
const detailDialogVisible = ref(false)
const isEdit = ref(false)
const serverFormRef = ref()
const pingLoading = ref(false)
const pingResult = ref(null)
const creatingPackage = ref<Record<number, boolean>>({})

// 时间选择器分离数据
const serverDatePart = ref('')
const serverTimePart = ref('')

// 日期时间选择器配置
const dateTimeShortcuts = [
  {
    text: '今天',
    value: () => {
      const now = new Date()
      now.setHours(23, 59, 59, 999)
      return now
    }
  },
  {
    text: '明天',
    value: () => {
      const tomorrow = new Date()
      tomorrow.setDate(tomorrow.getDate() + 1)
      tomorrow.setHours(23, 59, 59, 999)
      return tomorrow
    }
  },
  {
    text: '1周后',
    value: () => {
      const date = new Date()
      date.setDate(date.getDate() + 7)
      date.setHours(23, 59, 59, 999)
      return date
    }
  },
  {
    text: '1个月后',
    value: () => {
      const date = new Date()
      date.setMonth(date.getMonth() + 1)
      date.setHours(23, 59, 59, 999)
      return date
    }
  },
  {
    text: '3个月后',
    value: () => {
      const date = new Date()
      date.setMonth(date.getMonth() + 3)
      date.setHours(23, 59, 59, 999)
      return date
    }
  },
  {
    text: '6个月后',
    value: () => {
      const date = new Date()
      date.setMonth(date.getMonth() + 6)
      date.setHours(23, 59, 59, 999)
      return date
    }
  },
  {
    text: '1年后',
    value: () => {
      const date = new Date()
      date.setFullYear(date.getFullYear() + 1)
      date.setHours(23, 59, 59, 999)
      return date
    }
  }
]

// 禁用过去的日期
const disabledDate = (time: Date) => {
  return time.getTime() < Date.now() - 24 * 60 * 60 * 1000
}

// 默认时间设置为23:59:59
const defaultTime = new Date(2000, 1, 1, 23, 59, 59)

// 位置字典映射（code -> label）
const locationMap = ref<Record<string, string>>({})
const locationLabel = (code: string) => (code ? (locationMap.value[code] || code) : '-')
const loadLocationMap = async () => {
  try {
    const options: any[] = await getDictOptionsCached('server_location')
    const map: Record<string, string> = {}
    ;(options || []).forEach((o: any) => { map[o.item_code] = o.item_value })
    locationMap.value = map
  } catch (e) {
    // 忽略错误，保持回退为原code
    locationMap.value = {}
  }
}

// 获取auth store
const authStore = useAuthStore()

// 搜索表单
const searchForm = reactive({
  name: '',
  location: '',
  status: ''
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 服务器表单
const serverForm = reactive({
  id: null,
  name: '',
  ip: '',
  frp_port: 7000,
  frp_dashboard_port: 7500,
  frp_dashboard_user: '',
  frp_dashboard_pwd: '',
  port_range: '',
  domain: '',
  upload_bandwidth: null,
  download_bandwidth: null,
  cost_price: 0,
  proxy_price: null,
  sale_price: null,
  location: '',
  status: 'active',
  description: '',
  is_proxy: false,
  expire_date: null
})

// 表单验证规则
const serverRules = {
  name: [{ required: true, message: '请输入服务器名称', trigger: 'blur' }],
  ip: [
    { required: true, message: '请输入IP地址', trigger: 'blur' },
    { pattern: /^(\d{1,3}\.){3}\d{1,3}$/, message: '请输入正确的IP地址格式', trigger: 'blur' }
  ],
  frp_port: [{ required: true, message: '请输入FRP服务端口', trigger: 'blur' }],
  frp_dashboard_port: [{ required: true, message: '请输入FRP控制面板端口', trigger: 'blur' }],
  location: [{ required: true, message: '请输入服务器位置', trigger: 'blur' }]
}

// 加载服务器列表
const loadServers = async () => {
  try {
    loading.value = true

    const params = {
      name: searchForm.name || undefined,
      location: searchForm.location || undefined,
      status: searchForm.status || undefined,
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
    serverList.value = []
    pagination.total = 0
  } finally {
    loading.value = false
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
    location: '',
    status: ''
  })
  handleSearch()
}

// 添加服务器
const handleAdd = () => {
  isEdit.value = false
  resetForm()
  dialogVisible.value = true
}

// 编辑服务器
const handleEdit = async (server: any) => {
  try {
    isEdit.value = true

    // 获取完整的服务器详情，确保包含所有字段
    const response = await getServerDetail(server.id)
    const serverDetail = response

    Object.assign(serverForm, {
      ...serverDetail,
      // 规范到期日为字符串格式，匹配 value-format，避免面板滚动问题
      expire_date: serverDetail.expire_date ? formatDate(serverDetail.expire_date) : null,
      // 将字符串类型的数字字段转换为数字类型
      frp_port: Number(serverDetail.frp_port) || 7000,
      frp_dashboard_port: Number(serverDetail.frp_dashboard_port) || 7500,
      upload_bandwidth: serverDetail.upload_bandwidth ? Number(serverDetail.upload_bandwidth) : null,
      download_bandwidth: serverDetail.download_bandwidth ? Number(serverDetail.download_bandwidth) : null,
      cost_price: serverDetail.cost_price ? Number(serverDetail.cost_price) : null,
      proxy_price: serverDetail.proxy_price ? Number(serverDetail.proxy_price) : null,
      sale_price: serverDetail.sale_price ? Number(serverDetail.sale_price) : null
    })

    // 分离日期和时间
    splitDateTime(serverForm.expire_date)

    dialogVisible.value = true
  } catch (error: any) {
    console.error('获取服务器详情失败:', error)
    // 如果获取详情失败，使用表格中的数据
    Object.assign(serverForm, {
      ...server,
      // 规范到期日为字符串格式
      expire_date: server.expire_date ? formatDate(server.expire_date) : null,
      // 将字符串类型的数字字段转换为数字类型
      frp_port: Number(server.frp_port) || 7000,
      frp_dashboard_port: Number(server.frp_dashboard_port) || 7500,
      upload_bandwidth: server.upload_bandwidth ? Number(server.upload_bandwidth) : null,
      download_bandwidth: server.download_bandwidth ? Number(server.download_bandwidth) : null,
      cost_price: server.cost_price ? Number(server.cost_price) : null,
      proxy_price: server.proxy_price ? Number(server.proxy_price) : null,
      sale_price: server.sale_price ? Number(server.sale_price) : null
    })

    // 分离日期和时间
    splitDateTime(serverForm.expire_date)
    dialogVisible.value = true
  }
}

// 查看详情
const handleViewDetails = async (server: any) => {
  try {
    const response = await getServerDetail(server.id)
    selectedServer.value = response
    detailDialogVisible.value = true

    // 重置ping状态
    pingResult.value = null
    pingLoading.value = false

    // 如果没有历史响应时间，自动开始ping测试
    if (!response.response_time) {
      setTimeout(() => {
        testPing()
      }, 500) // 延迟500ms开始测试，让对话框先显示
    }
  } catch (error: any) {
    console.error('获取服务器详情失败:', error)
    const errorMsg = extractErrorMessage(error, '获取服务器详情失败')
    ElMessage.error(errorMsg)
  }
}

// 测试ping延迟
const testPing = async () => {
  if (!selectedServer.value || !selectedServer.value.ip) {
    ElMessage.error('无法获取服务器IP地址')
    return
  }

  pingLoading.value = true

  try {
    // 使用统一的延迟测试服务
    const result = await pingServer(selectedServer.value.id)
    pingResult.value = result.avg > 0 ? result.avg : null
  } catch (error) {
    console.error('延迟测试失败:', error)
    pingResult.value = null
  } finally {
    pingLoading.value = false
  }
}

// 处理到期日期变化
const handleExpireDateChange = (value: string | null) => {
  console.log('到期日期变化:', value)
  // 值已经通过 v-model 自动更新到 serverForm.expire_date
  // 这里可以添加额外的处理逻辑，比如验证或格式化
}

// 更新到期日期
const updateExpireDate = () => {
  if (serverDatePart.value && serverTimePart.value) {
    serverForm.expire_date = `${serverDatePart.value} ${serverTimePart.value}:00`
  } else if (serverDatePart.value) {
    serverForm.expire_date = `${serverDatePart.value} 23:59:59`
  } else {
    serverForm.expire_date = null
  }
}

// 格式化显示日期
const formatDisplayDate = (dateStr: string) => {
  if (!dateStr) return ''
  try {
    const date = new Date(dateStr)
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hour = String(date.getHours()).padStart(2, '0')
    const minute = String(date.getMinutes()).padStart(2, '0')
    return `${year}年${month}月${day}日 ${hour}:${minute}`
  } catch (error) {
    return dateStr
  }
}

// 分离日期时间
const splitDateTime = (dateTimeStr: string) => {
  if (!dateTimeStr) {
    serverDatePart.value = ''
    serverTimePart.value = ''
    return
  }

  try {
    const parts = dateTimeStr.split(' ')
    if (parts.length >= 2) {
      serverDatePart.value = parts[0]
      const timePart = parts[1].substring(0, 5) // 只取 HH:mm
      serverTimePart.value = timePart
    } else {
      serverDatePart.value = parts[0]
      serverTimePart.value = ''
    }
  } catch (error) {
    serverDatePart.value = ''
    serverTimePart.value = ''
  }
}

// 删除服务器
const handleDelete = async (server: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除服务器"${server.name}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await deleteServer(server.id)
    ElMessage.success('服务器删除成功')
    loadServers()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除服务器失败:', error)
      const errorMsg = extractErrorMessage(error, '删除服务器失败')
      ElMessage.error(errorMsg)
    }
  }
}

// 保存服务器
const handleSave = async () => {
  if (!serverFormRef.value) return

  try {
    await serverFormRef.value.validate()
    saving.value = true

    // 准备提交的数据
    const submitData = {
      name: serverForm.name,
      ip: serverForm.ip,
      frp_port: serverForm.frp_port,
      frp_dashboard_port: serverForm.frp_dashboard_port,
      frp_dashboard_user: serverForm.frp_dashboard_user || undefined,
      frp_dashboard_pwd: serverForm.frp_dashboard_pwd || undefined,
      port_range: serverForm.port_range || undefined,
      domain: serverForm.domain || undefined,
      upload_bandwidth: serverForm.upload_bandwidth || undefined,
      download_bandwidth: serverForm.download_bandwidth || undefined,
      cost_price: serverForm.cost_price || 0,
      proxy_price: serverForm.proxy_price || undefined,
      sale_price: serverForm.sale_price || undefined,
      is_proxy: serverForm.is_proxy,  // 添加是否可对接字段
      location: serverForm.location,
      status: serverForm.status,
      description: serverForm.description || undefined,
      expire_date: serverForm.expire_date || undefined
    }

    if (isEdit.value && serverForm.id) {
      // 更新服务器
      await updateServer(serverForm.id, submitData)
      ElMessage.success('服务器更新成功')
    } else {
      // 创建服务器
      await createServer(submitData)
      ElMessage.success('服务器创建成功')
    }

    dialogVisible.value = false
    loadServers()
  } catch (error: any) {
    console.error('保存服务器失败:', error)
    const errorMsg = extractErrorMessage(error, '保存服务器失败')
    ElMessage.error(errorMsg)
  } finally {
    saving.value = false
  }
}

// 重置表单
const resetForm = () => {
  Object.assign(serverForm, {
    id: null,
    name: '',
    ip: '',
    frp_port: 7000,
    frp_dashboard_port: 7500,
    frp_dashboard_user: '',
    frp_dashboard_pwd: '',
    port_range: '',
    domain: '',
    upload_bandwidth: null,
    download_bandwidth: null,
    cost_price: 0,
    proxy_price: null,
    sale_price: null,
    location: '',
    status: 'active',
    description: '',
    is_proxy: false,
    expire_date: null
  })

  // 重置时间选择器
  serverDatePart.value = ''
  serverTimePart.value = ''

  if (serverFormRef.value) {
    serverFormRef.value.clearValidate()
  }
}

// 切换上架/下架状态
const handleToggleListing = async (server: any) => {
  try {
    const action = server.is_listed ? '下架' : '上架'
    await ElMessageBox.confirm(
      `确定要${action}服务器"${server.name}"吗？`,
      `确认${action}`,
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    const response = await toggleServerListing(server.id)
    ElMessage.success(response.message)
    loadServers()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('切换服务器状态失败:', error)
      const errorMsg = extractErrorMessage(error, '操作失败')
      ElMessage.error(errorMsg)
    }
  }
}

// 获取状态标签类型
const getStatusTagType = (status: string) => {
  const statusMap: Record<string, string> = {
    active: 'success',
    inactive: 'danger',
    maintenance: 'warning',
    // 兼容大写格式
    ACTIVE: 'success',
    INACTIVE: 'danger',
    MAINTENANCE: 'warning'
  }
  return statusMap[status] || 'info'
}

// 获取状态文本
const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    active: '正常',
    inactive: '离线',
    maintenance: '维护中',
    // 兼容大写格式
    ACTIVE: '正常',
    INACTIVE: '离线',
    MAINTENANCE: '维护中'
  }
  return statusMap[status] || '未知'
}

// 格式化带宽显示
const formatBandwidth = (upload: number, download: number) => {
  if (!upload && !download) return '不限制'
  if (upload && download) return `${upload}/${download}Mbps`
  if (upload) return `上行${upload}Mbps`
  if (download) return `下行${download}Mbps`
  return '不限制'
}

// 创建套餐
const createPackage = async (server: any) => {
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

    // 获取当前用户的数据库token（frp_users表中的token字段）
    const userToken = authStore.user?.token
    if (!userToken) {
      ElMessage.error('无法获取用户token，请重新登录')
      return
    }

    console.log('🚀 开始创建套餐', {
      serverId: server.id,
      serverName: server.name,
      token: userToken.substring(0, 8) + '...'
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
    // 清除加载状态
    creatingPackage.value[server.id] = false
  }
}

// 防止时间选择器滚轮事件
const preventTimePickerScroll = () => {
  // 延迟执行，确保DOM已渲染
  nextTick(() => {
    const timePickerElements = document.querySelectorAll('.datetime-picker-wrapper .el-date-editor')
    timePickerElements.forEach(element => {
      element.addEventListener('wheel', (e) => {
        e.preventDefault()
        e.stopPropagation()
      }, { passive: false })

      element.addEventListener('mousewheel', (e) => {
        e.preventDefault()
        e.stopPropagation()
      }, { passive: false })

      element.addEventListener('DOMMouseScroll', (e) => {
        e.preventDefault()
        e.stopPropagation()
      }, { passive: false })
    })
  })
}

// 初始化
onMounted(() => {
  loadServers()
  loadLocationMap()
  preventTimePickerScroll()
})
</script>

<style scoped>
.search-container {
  margin-bottom: 20px;
  padding: 16px;
  background: var(--el-bg-color-page);
  border-radius: 8px;
  border: 1px solid var(--el-border-color-light);
}

.price-info {
  font-size: 12px;
  line-height: 1.4;
}

.price-info div {
  margin-bottom: 2px;
}

.server-details {
  max-height: 500px;
  overflow-y: auto;
}

.server-details h4 {
  margin-bottom: 10px;
  color: var(--el-text-color-primary);
}

/* Ping测试样式 */
.is-loading {
  animation: rotating 2s linear infinite;
}

@keyframes rotating {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

/* 防止时间选择器滚轮事件 */
.datetime-picker-wrapper {
  position: relative;
}

.datetime-picker-wrapper :deep(.el-date-editor) {
  pointer-events: auto;
}

.datetime-picker-wrapper :deep(.el-picker-panel__time-wrap) {
  overflow: hidden !important;
}

.datetime-picker-wrapper :deep(.el-time-spinner__wrapper) {
  overflow: hidden !important;
}

.datetime-picker-wrapper :deep(.el-scrollbar__wrap) {
  overflow: hidden !important;
}

.datetime-picker-wrapper :deep(.el-time-spinner__list) {
  overflow: hidden !important;
}
</style>
