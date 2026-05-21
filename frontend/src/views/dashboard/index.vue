<template>
  <div class="dashboard-container" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <div class="dashboard-header">
      <h1 class="page-title">仪表板</h1>
      <p class="page-subtitle">欢迎回来，{{ userName }}！</p>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon servers">
          <el-icon><Monitor /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalServers }}</div>
          <div class="stat-label">服务器总数</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon orders">
          <el-icon><Document /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalOrders }}</div>
          <div class="stat-label">订单总数</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon configs">
          <el-icon><Setting /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalPackages }}</div>
          <div class="stat-label">套餐总数</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon balance">
          <el-icon><Wallet /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">¥{{ userBalance }}</div>
          <div class="stat-label">账户余额</div>
        </div>
      </div>
    </div>

    <!-- 图表区域 -->
    <div class="charts-grid">
      <!-- 订单趋势图 -->
      <div class="chart-card">
        <div class="chart-header">
          <h3>订单趋势</h3>
          <el-radio-group v-model="orderChartPeriod" size="small">
            <el-radio-button label="7d">7天</el-radio-button>
            <el-radio-button label="30d">30天</el-radio-button>
            <el-radio-button label="90d">90天</el-radio-button>
          </el-radio-group>
        </div>
        <div class="chart-content">
          <v-chart
            class="chart"
            :option="orderChartOption"
            :loading="chartLoading"
          />
        </div>
      </div>

      <!-- 服务器状态分布 -->
      <div class="chart-card">
        <div class="chart-header">
          <h3>服务器状态</h3>
        </div>
        <div class="chart-content">
          <v-chart
            class="chart"
            :option="serverStatusOption"
            :loading="chartLoading"
          />
        </div>
      </div>
    </div>

    <!-- 快速操作 -->
    <div class="quick-actions">
      <h3>快速操作</h3>
      <div class="action-grid">
        <div class="action-card" @click="goToServers">
          <el-icon class="action-icon"><Monitor /></el-icon>
          <div class="action-title">{{ isUser ? '浏览服务器' : '服务器管理' }}</div>
          <div class="action-desc">{{ isUser ? '查看可购买的服务器' : '管理服务器配置' }}</div>
        </div>

        <div class="action-card" @click="goToOrdersOrUsers">
          <el-icon class="action-icon"><component :is="isUser ? 'Document' : 'User'" /></el-icon>
          <div class="action-title">{{ isUser ? '我的订单' : '用户管理' }}</div>
          <div class="action-desc">{{ isUser ? '查看订单记录' : '管理系统用户' }}</div>
        </div>

        <div class="action-card" @click="goToConfigsOrFinance">
          <el-icon class="action-icon"><component :is="isUser ? 'Setting' : 'Wallet'" /></el-icon>
          <div class="action-title">{{ isUser ? '套餐管理' : '财务管理' }}</div>
          <div class="action-desc">{{ isUser ? '管理我的套餐' : '管理财务数据' }}</div>
        </div>

        <div class="action-card" @click="goToProfile">
          <el-icon class="action-icon"><User /></el-icon>
          <div class="action-title">个人中心</div>
          <div class="action-desc">修改个人信息</div>
        </div>
      </div>
    </div>

    <!-- 最近活动 -->
    <div class="recent-activities">
      <h3>最近活动</h3>
      <el-timeline>
        <el-timeline-item
          v-for="activity in recentActivities"
          :key="activity.id"
          :timestamp="activity.time"
          :type="activity.type"
        >
          {{ activity.description }}
        </el-timeline-item>
      </el-timeline>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, PieChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
} from 'echarts/components'
import VChart from 'vue-echarts'
import {
  Monitor, Document, Setting, Wallet, User
} from '@element-plus/icons-vue'

import { useAuthStore } from '@/stores/auth'
import { getServers } from '@/api/servers'
import { getUserPackages } from '@/api/purchase'
import { getDashboardStats, getOrderTrends } from '@/api/dashboard'

// 注册ECharts组件
use([
  CanvasRenderer,
  LineChart,
  PieChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
])

const router = useRouter()
const authStore = useAuthStore()

// 响应式数据
const loading = ref(false)
const chartLoading = ref(false)
const orderChartPeriod = ref('7d')

// 统计数据
const stats = reactive({
  totalServers: 0,
  totalOrders: 0,
  totalPackages: 0,
  activeServers: 0,
  inactiveServers: 0
})

// 订单趋势数据
const orderTrends = ref([])
const orderTrendDates = computed(() => orderTrends.value.map(item => item.date))
const orderTrendCounts = computed(() => orderTrends.value.map(item => item.count))
const orderTrendAmounts = computed(() => orderTrends.value.map(item => item.amount))

// 最近活动
const recentActivities = ref([
  {
    id: 1,
    description: '创建了新的FRP配置',
    time: '2024-01-15 14:30',
    type: 'primary'
  },
  {
    id: 2,
    description: '购买了服务器套餐',
    time: '2024-01-15 10:20',
    type: 'success'
  },
  {
    id: 3,
    description: '登录系统',
    time: '2024-01-15 09:00',
    type: 'info'
  }
])

// 计算属性
const userName = computed(() => authStore.userName)
const userBalance = computed(() => authStore.user?.balance?.toFixed(2) || '0.00')
const userRole = computed(() => authStore.userRole)
const isUser = computed(() => userRole.value === 'USER')
const isAdmin = computed(() => authStore.isAdmin)
const isSuperAdmin = computed(() => authStore.isSuperAdmin)

// 订单趋势图配置
const orderChartOption = computed(() => ({
  title: {
    text: '订单趋势',
    left: 'center',
    textStyle: {
      fontSize: 14
    }
  },
  tooltip: {
    trigger: 'axis',
    formatter: (params) => {
      const date = params[0].axisValue
      let result = `${date}<br/>`
      params.forEach(param => {
        if (param.seriesName === '订单数量') {
          result += `${param.marker} ${param.seriesName}: ${param.value} 单<br/>`
        } else {
          result += `${param.marker} ${param.seriesName}: ¥${param.value.toFixed(2)}<br/>`
        }
      })
      return result
    }
  },
  legend: {
    data: ['订单数量', '订单金额'],
    bottom: 0
  },
  grid: {
    left: '3%',
    right: '4%',
    bottom: '15%',
    containLabel: true
  },
  xAxis: {
    type: 'category',
    data: orderTrendDates.value,
    axisLabel: {
      formatter: (value) => {
        // 将日期格式化为 MM-DD
        const date = new Date(value)
        return `${date.getMonth() + 1}-${date.getDate()}`
      }
    }
  },
  yAxis: [
    {
      type: 'value',
      name: '订单数量',
      position: 'left',
      axisLabel: {
        formatter: '{value} 单'
      }
    },
    {
      type: 'value',
      name: '订单金额',
      position: 'right',
      axisLabel: {
        formatter: '¥{value}'
      }
    }
  ],
  series: [
    {
      name: '订单数量',
      type: 'line',
      yAxisIndex: 0,
      data: orderTrendCounts.value,
      smooth: true,
      itemStyle: {
        color: '#409EFF'
      },
      lineStyle: {
        width: 2
      }
    },
    {
      name: '订单金额',
      type: 'line',
      yAxisIndex: 1,
      data: orderTrendAmounts.value,
      smooth: true,
      itemStyle: {
        color: '#67C23A'
      },
      lineStyle: {
        width: 2
      }
    }
  ]
}))

// 服务器状态分布图配置
const serverStatusOption = computed(() => ({
  title: {
    text: '服务器状态分布',
    left: 'center',
    textStyle: {
      fontSize: 14
    }
  },
  tooltip: {
    trigger: 'item',
    formatter: '{a} <br/>{b}: {c} ({d}%)'
  },
  legend: {
    bottom: '0%',
    left: 'center'
  },
  series: [
    {
      name: '服务器状态',
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['50%', '45%'],
      data: [
        { value: 15, name: '在线', itemStyle: { color: '#67C23A' } },
        { value: 3, name: '离线', itemStyle: { color: '#F56C6C' } },
        { value: 2, name: '维护', itemStyle: { color: '#E6A23C' } }
      ]
    }
  ]
}))

// 方法
const loadDashboardData = async () => {
  try {
    if (isUser.value) {
      // 普通用户：加载用户相关数据
      await loadUserDashboardData()
    } else if (isAdmin.value || isSuperAdmin.value) {
      // 管理员：加载管理员相关数据
      await loadAdminDashboardData()
    }
  } catch (error) {
    console.error('加载仪表板数据失败:', error)
  }
}

// 加载订单趋势数据
const loadOrderTrends = async () => {
  try {
    chartLoading.value = true
    const days = orderChartPeriod.value === '7d' ? 7 : orderChartPeriod.value === '30d' ? 30 : 90
    const data = await getOrderTrends({ days })
    
    if (data && Array.isArray(data)) {
      orderTrends.value = data
      console.log('📈 订单趋势数据加载成功:', orderTrends.value)
    }
  } catch (error) {
    console.error('加载订单趋势数据失败:', error)
    orderTrends.value = []
  } finally {
    chartLoading.value = false
  }
}

// 加载普通用户仪表板数据
const loadUserDashboardData = async () => {
  try {
    loading.value = true
    // 调用后端API获取真实的统计数据
    const data = await getDashboardStats()
    
    console.log('📊 API返回数据:', data)
    
    if (data) {
      stats.totalServers = data.total_servers || 0
      stats.totalOrders = data.total_orders || 0
      stats.totalPackages = data.total_configs || 0
      stats.activeServers = data.active_servers || 0
      stats.inactiveServers = stats.totalServers - stats.activeServers
      
      console.log('✅ 普通用户仪表盘数据加载成功:', stats)
    }
    
    // 加载订单趋势数据
    await loadOrderTrends()
  } catch (error) {
    console.error('加载普通用户仪表盘数据失败:', error)
    // 加载失败时使用默认值
    stats.totalServers = 0
    stats.totalOrders = 0
    stats.totalPackages = 0
    stats.activeServers = 0
    stats.inactiveServers = 0
  } finally {
    loading.value = false
  }
}

// 加载管理员仪表板数据
const loadAdminDashboardData = async () => {
  try {
    loading.value = true
    // 调用后端API获取真实的统计数据
    const data = await getDashboardStats()
    
    console.log('📊 API返回数据:', data)
    
    if (data) {
      stats.totalServers = data.total_servers || 0
      stats.totalOrders = data.total_orders || 0
      stats.totalPackages = data.total_configs || 0
      stats.activeServers = data.active_servers || 0
      stats.inactiveServers = stats.totalServers - stats.activeServers
      
      console.log('✅ 管理员仪表盘数据加载成功:', stats)
    }
    
    // 加载订单趋势数据
    await loadOrderTrends()
  } catch (error) {
    console.error('加载管理员仪表盘数据失败:', error)
    // 加载失败时使用默认值
    stats.totalServers = 0
    stats.totalOrders = 0
    stats.totalPackages = 0
    stats.activeServers = 0
    stats.inactiveServers = 0
  } finally {
    loading.value = false
  }
}

const goToServers = () => {
  if (isUser.value) {
    router.push('/available-servers')
  } else {
    router.push('/servers')
  }
}

const goToOrdersOrUsers = () => {
  if (isUser.value) {
    router.push('/orders')  // 普通用户 → 订单管理
  } else if (isSuperAdmin.value) {
    router.push('/users')   // 超级管理员 → 用户管理
  } else {
    router.push('/managed-users')  // 普通管理员 → 用户管理
  }
}

const goToConfigsOrFinance = () => {
  if (isUser.value) {
    router.push('/packages')   // 普通用户 → 套餐管理
  } else {
    router.push('/finance')    // 管理员 → 财务管理
  }
}

const goToProfile = () => {
  router.push('/profile')
}

// 监听订单趋势时间段变化
watch(orderChartPeriod, () => {
  loadOrderTrends()
})

// 生命周期
onMounted(() => {
  loadDashboardData()
})
</script>

<style scoped>
.dashboard-container {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;
}

.dashboard-header {
  margin-bottom: 32px;
}

.page-title {
  font-size: 28px;
  font-weight: bold;
  color: #333;
  margin: 0 0 8px 0;
}

.page-subtitle {
  font-size: 16px;
  color: #666;
  margin: 0;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: white;
}

.stat-icon.servers {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stat-icon.orders {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stat-icon.configs {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stat-icon.balance {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #333;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
}

.chart-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.chart-header h3 {
  font-size: 18px;
  font-weight: bold;
  color: #333;
  margin: 0;
}

.chart-content {
  height: 300px;
}

.chart {
  height: 100%;
  width: 100%;
}

.quick-actions {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 32px;
}

.quick-actions h3 {
  font-size: 18px;
  font-weight: bold;
  color: #333;
  margin: 0 0 16px 0;
}

.action-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.action-card {
  padding: 20px;
  border: 1px solid #eee;
  border-radius: 8px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.action-card:hover {
  border-color: var(--el-color-primary);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.15);
}

.action-icon {
  font-size: 32px;
  color: var(--el-color-primary);
  margin-bottom: 12px;
}

.action-title {
  font-size: 16px;
  font-weight: bold;
  color: #333;
  margin-bottom: 8px;
}

.action-desc {
  font-size: 14px;
  color: #666;
}

.recent-activities {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.recent-activities h3 {
  font-size: 18px;
  font-weight: bold;
  color: #333;
  margin: 0 0 16px 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .dashboard-container {
    padding: 16px;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .charts-grid {
    grid-template-columns: 1fr;
  }
  
  .action-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .action-grid {
    grid-template-columns: 1fr;
  }
}

/* 页面加载遮罩样式 */
.dashboard-container {
  position: relative;
  min-height: 400px;
}
</style>
