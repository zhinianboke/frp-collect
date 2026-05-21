<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">FRP配置状态数据字典测试</h1>
      <p class="page-description">测试FRP配置状态数据字典功能</p>
    </div>

    <el-card class="test-card">
      <template #header>
        <div class="card-header">
          <span>状态映射测试</span>
          <el-button type="primary" @click="loadStatusMap">重新加载</el-button>
        </div>
      </template>

      <div v-if="loading" class="loading">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span>加载中...</span>
      </div>

      <div v-else>
        <h3>状态选项列表</h3>
        <el-table :data="statusOptions" style="width: 100%; margin-bottom: 20px;">
          <el-table-column prop="order" label="排序" width="80" />
          <el-table-column prop="value" label="状态代码" width="120" />
          <el-table-column prop="label" label="显示文本" width="120" />
          <el-table-column label="标签样式" width="120">
            <template #default="{ row }">
              <el-tag :type="getStatusTagType(row.value)">
                {{ row.label }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>

        <h3>状态映射测试</h3>
        <div class="status-test">
          <div v-for="status in testStatuses" :key="status" class="status-item">
            <span class="status-code">{{ status }}</span>
            <el-icon><ArrowRight /></el-icon>
            <el-tag :type="getStatusTagType(status)">
              {{ getStatusText(status) }}
            </el-tag>
          </div>
        </div>

        <h3>实时状态转换测试</h3>
        <div class="real-time-test">
          <el-select v-model="selectedStatus" placeholder="选择状态" style="width: 200px;">
            <el-option
              v-for="option in statusOptions"
              :key="option.value"
              :label="option.label"
              :value="option.value"
            />
          </el-select>
          <span style="margin: 0 20px;">→</span>
          <el-tag v-if="selectedStatus" :type="getStatusTagType(selectedStatus)" size="large">
            {{ getStatusText(selectedStatus) }}
          </el-tag>
        </div>

        <h3>API响应数据</h3>
        <el-card class="api-response">
          <pre>{{ JSON.stringify(apiResponse, null, 2) }}</pre>
        </el-card>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Loading, ArrowRight } from '@element-plus/icons-vue'
import { frpConfigStatus } from '@/utils/datadict'

// 响应式数据
const loading = ref(false)
const statusOptions = ref<any[]>([])
const statusTextMap = ref<Record<string, string>>({})
const selectedStatus = ref('')
const apiResponse = ref<any>(null)

// 测试状态列表
const testStatuses = ['active', 'inactive', 'expired', 'disabled', 'suspended', 'unknown', 'pending']

// 获取状态文本
const getStatusText = (status: string) => {
  return statusTextMap.value[status] || status
}

// 获取状态标签类型
const getStatusTagType = (status: string) => {
  return frpConfigStatus.getStatusTagType(status)
}

// 加载状态映射
const loadStatusMap = async () => {
  try {
    loading.value = true
    
    // 获取状态选项
    const options = await frpConfigStatus.getStatusOptions()
    statusOptions.value = options.map((item: any) => ({
      order: item.order_no,
      value: item.item_code,
      label: item.item_value
    }))
    
    // 创建状态映射
    statusTextMap.value = await frpConfigStatus.createStatusMap()
    
    // 保存API响应数据用于调试
    apiResponse.value = {
      statusOptions: options,
      statusMap: statusTextMap.value,
      timestamp: new Date().toISOString()
    }
    
    ElMessage.success('状态映射加载成功')
    
  } catch (error: any) {
    console.error('加载状态映射失败:', error)
    ElMessage.error('加载状态映射失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

// 初始化
onMounted(() => {
  loadStatusMap()
})
</script>

<style scoped>
.test-card {
  margin: 20px 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.loading {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  gap: 10px;
}

.status-test {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
  margin-bottom: 30px;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px;
  border: 1px solid var(--el-border-color);
  border-radius: 6px;
  background: var(--el-bg-color-page);
}

.status-code {
  font-family: monospace;
  font-weight: bold;
  color: var(--el-text-color-primary);
  min-width: 80px;
}

.real-time-test {
  display: flex;
  align-items: center;
  margin-bottom: 30px;
  padding: 20px;
  border: 1px solid var(--el-border-color);
  border-radius: 6px;
  background: var(--el-bg-color-page);
}

.api-response {
  margin-top: 20px;
}

.api-response pre {
  background: var(--el-bg-color-page);
  padding: 15px;
  border-radius: 4px;
  font-size: 12px;
  line-height: 1.4;
  max-height: 300px;
  overflow-y: auto;
}

h3 {
  margin: 20px 0 10px 0;
  color: var(--el-text-color-primary);
  border-bottom: 1px solid var(--el-border-color);
  padding-bottom: 5px;
}
</style>
