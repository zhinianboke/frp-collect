<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">TCP链接管理</h1>
      <p class="page-description">管理TCP协议类型的链接配置</p>
      <el-alert
        v-if="!searchForm.package_id"
        title="请先选择套餐"
        type="info"
        description="需要先选择一个套餐，然后点击搜索按钮来查看该套餐的TCP链接"
        show-icon
        :closable="false"
        style="margin-top: 10px"
      />
    </div>

    <div class="links-container">
    <!-- 搜索筛选 -->
    <div class="search-container">
      <el-form :model="searchForm" inline>
        <el-form-item label="选择套餐" prop="package_id">
          <el-select
            v-model="searchForm.package_id"
            placeholder="请先选择套餐"
            clearable
            style="width: 250px"
            @change="handlePackageChange"
            :loading="packagesLoading"
          >
            <el-option
              v-for="pkg in packageList"
              :key="pkg.id"
              :label="`${pkg.username} - ${pkg.server_name}`"
              :value="pkg.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item v-if="searchForm.package_id" label="连接状态">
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
            :disabled="!searchForm.package_id || !serverCookies || cookiesLoading"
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
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { getUserPackages } from '@/api/purchase'
import { getServerCookies, getServerLinks } from '@/api/frp-cookies'

// 响应式数据
const loading = ref(false)
const linkList = ref([])
const packageList = ref([])
const packagesLoading = ref(false)
const cookiesLoading = ref(false)
const serverCookies = ref(null)
const currentServerId = ref(null)

// 搜索表单
const searchForm = reactive({
  package_id: null,
  name: '',
  status: ''
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 加载链接列表
const loadLinks = async () => {
  // 检查是否选择了套餐
  if (!searchForm.package_id) {
    ElMessage.warning('请先选择套餐')
    return
  }

  // 检查是否有cookies
  if (!serverCookies.value) {
    ElMessage.warning('请等待服务器连接完成')
    return
  }

  // 检查是否有服务器ID
  if (!currentServerId.value) {
    ElMessage.warning('无法获取服务器信息')
    return
  }

  try {
    loading.value = true

    // 使用服务器ID获取真实的FRP链接数据，传递套餐ID进行后端过滤
    const response = await getServerLinks(currentServerId.value, 'tcp', searchForm.package_id)

    if (response.success) {
      let links = response.data.links || []

      // 应用前端筛选
      if (searchForm.name) {
        links = links.filter(link =>
          link.name && link.name.toLowerCase().includes(searchForm.name.toLowerCase())
        )
      }

      if (searchForm.status) {
        links = links.filter(link => link.status === searchForm.status)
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

// 加载套餐列表
const loadPackages = async () => {
  try {
    packagesLoading.value = true
    const response = await getUserPackages()

    if (response && response.items) {
      packageList.value = response.items || []
    } else {
      packageList.value = []
    }
  } catch (error: any) {
    ElMessage.error('加载套餐列表失败')
    packageList.value = []
  } finally {
    packagesLoading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  loadLinks()
}

// 套餐选择变化
const handlePackageChange = async () => {
  // 清空链接列表和cookies
  linkList.value = []
  pagination.total = 0
  serverCookies.value = null
  currentServerId.value = null

  // 如果选择了套餐，获取套餐对应的服务器ID和cookies
  if (searchForm.package_id) {
    const selectedPackage = packageList.value.find(pkg => pkg.id === searchForm.package_id)
    if (selectedPackage && selectedPackage.server_id) {
      currentServerId.value = selectedPackage.server_id
      await getCookiesForServer(selectedPackage.server_id)
    } else {
      ElMessage.warning('该套餐没有关联的服务器')
    }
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
    package_id: null,
    name: '',
    status: ''
  })
  linkList.value = []
  pagination.total = 0
  serverCookies.value = null
  currentServerId.value = null
  packagePorts.value = []
}

// 初始化
onMounted(async () => {
  loadPackages()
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

