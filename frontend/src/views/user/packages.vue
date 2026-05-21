<template>
  <div class="page-container" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <div class="page-header">
      <h1 class="page-title">套餐管理</h1>
      <p class="page-description">管理已购买的服务</p>
    </div>

    <!-- 套餐统计 -->
    <div class="stats-section">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-card class="stats-card clickable" :class="{ active: selectedStatType === 'total' }" @click="handleStatClick('total')">
            <div class="stats-content">
              <div class="stats-value">{{ stats.total_packages }}</div>
              <div class="stats-label">总套餐数</div>
            </div>
            <el-icon class="stats-icon"><Box /></el-icon>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stats-card clickable" :class="{ active: selectedStatType === 'active' }" @click="handleStatClick('active')">
            <div class="stats-content">
              <div class="stats-value">{{ stats.active_packages }}</div>
              <div class="stats-label">活跃套餐</div>
            </div>
            <el-icon class="stats-icon active"><CircleCheck /></el-icon>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stats-card clickable" :class="{ active: selectedStatType === 'expiring' }" @click="handleStatClick('expiring')">
            <div class="stats-content">
              <div class="stats-value">{{ stats.expiring_soon }}</div>
              <div class="stats-label">即将过期</div>
            </div>
            <el-icon class="stats-icon warning"><Warning /></el-icon>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stats-card clickable" :class="{ active: selectedStatType === 'expired' }" @click="handleStatClick('expired')">
            <div class="stats-content">
              <div class="stats-value">{{ stats.expired_packages }}</div>
              <div class="stats-label">已过期</div>
            </div>
            <el-icon class="stats-icon danger"><CircleClose /></el-icon>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 筛选条件 -->
    <div class="filter-section">
      <el-form :model="filterForm" inline>
        <el-form-item label="服务器">
          <el-select v-model="filterForm.server_id" placeholder="请选择服务器" clearable style="width: 150px">
            <el-option
              v-for="server in serverList"
              :key="server.id"
              :label="server.name"
              :value="server.id"
            />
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

    <!-- 套餐列表 -->
    <div class="packages-grid">
      <el-row :gutter="20">
        <el-col
          v-for="pkg in packageList"
          :key="pkg.id"
          :xs="24"
          :sm="12"
          :md="8"
          :lg="6"
        >
          <el-card class="package-card" shadow="hover">
            <div class="package-header">
              <div class="header-left">
                <h3 class="package-name">{{ pkg.server_name || pkg.name }}</h3>
                <el-tag :type="getStatusTagType(pkg.status)" size="small">
                  {{ getStatusText(pkg.status) }}
                </el-tag>
              </div>
              <div class="header-right">
                <el-tag v-if="getPackageStatusTag(pkg)" :type="getPackageStatusTagType(pkg)" size="small" class="status-tag">
                  {{ getPackageStatusTag(pkg) }}
                </el-tag>
                <el-tag v-if="isTrialPackage(pkg)" type="info" size="small" class="trial-tag">
                  试用
                </el-tag>
              </div>
            </div>

            <div class="package-info">
              <div class="info-item">
                <el-icon><Monitor /></el-icon>
                <span>用户名: {{ pkg.username }}</span>
              </div>
              <div class="info-item">
                <el-icon><Monitor /></el-icon>
                <span>密码: {{ pkg.password }}</span>
              </div>
              <div class="info-item">
                <el-icon><Monitor /></el-icon>
                <span>域名: {{ pkg.server_domain || '暂无' }}</span>
              </div>
              <div class="info-item">
                <el-icon><Monitor /></el-icon>
                <span>IP: {{ pkg.server_ip || '暂无' }}</span>
              </div>
              <div class="info-item">
                <el-icon><Calendar /></el-icon>
                <span>生效时间: {{ pkg.vdate || formatDate(pkg.created_at) }}</span>
              </div>
              <div class="info-item">
                <el-icon><Timer /></el-icon>
                <span>到期时间: {{ pkg.mdate || formatDate(pkg.expires_at) }}</span>
              </div>
              <div class="info-item">
                <el-icon><Monitor /></el-icon>
                <span>服务器: {{ pkg.server_name || '未知' }}</span>
              </div>
              <div class="info-item">
                <el-icon><Money /></el-icon>
                <span>套餐价格: ¥{{ pkg.price ? pkg.price.toFixed(2) : '0.00' }}/月</span>
              </div>
            </div>

            <div class="package-progress">
              <div class="progress-label">
                剩余时间: {{ getRemainingDays(pkg.mdate || pkg.expires_at) }}天
              </div>
              <el-progress
                :percentage="getUsagePercentage(pkg.vdate || pkg.created_at, pkg.mdate || pkg.expires_at)"
                :color="getProgressColor(pkg.mdate || pkg.expires_at)"
                :stroke-width="8"
              />
            </div>

            <div class="package-actions">
              <el-button
                type="primary"
                size="small"
                @click="handleViewDetails(pkg)"
              >
                查看详情
              </el-button>
              <el-button
                type="info"
                size="small"
                @click="handleViewChannels(pkg)"
              >
                通道
              </el-button>
              <el-button
                v-if="pkg.status === 'active'"
                type="success"
                size="small"
                @click="handleDownloadConfig(pkg)"
              >
                配置文件
              </el-button>
              <el-button
                type="warning"
                size="small"
                @click="handleRenew(pkg)"
              >
                续费
              </el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 分页 -->
    <div class="pagination-container">
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[8, 16, 24, 32]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadPackages"
        @current-change="loadPackages"
      />
    </div>

    <!-- 续费对话框 -->
    <el-dialog
      v-model="renewDialogVisible"
      title="续费套餐"
      width="500px"
    >
      <div v-if="selectedPackage" class="renew-form">
        <div class="package-summary">
          <h4>{{ selectedPackage.server_name }}</h4>
          <p>当前到期时间: {{ selectedPackage.mdate || formatDate(selectedPackage.expires_at) || '永久' }}</p>
          <p>套餐价格: ¥{{ selectedPackage.price ? selectedPackage.price.toFixed(2) : '0.00' }}/月</p>
        </div>
        
        <el-form :model="renewForm" label-width="100px">
          <el-form-item label="续费时长">
            <el-select v-model="renewForm.duration" style="width: 100%" @change="loadRenewPreview">
              <el-option label="1个月" :value="1" />
              <el-option label="3个月" :value="3" />
              <el-option label="6个月" :value="6" />
              <el-option label="12个月" :value="12" />
            </el-select>
          </el-form-item>
          
          <el-form-item label="续费价格">
            <div class="renew-price" v-loading="loadingPreview">
              ¥{{ renewPreview?.final_amount?.toFixed(2) || calculateRenewPrice() }}
            </div>
          </el-form-item>

          <el-form-item label="新到期时间">
            <div class="new-expire-date" v-loading="loadingPreview">
              {{ renewPreview?.new_expire_date ? formatDate(renewPreview.new_expire_date, 'YYYY-MM-DD') : getNewExpireDate() }}
            </div>
          </el-form-item>

          <el-form-item label="支付方式">
            <div class="payment-methods" v-loading="loadingPaymentMethods">
              <div v-if="availablePaymentMethods.length === 0" class="no-payment-methods">
                <el-empty description="暂无可用的支付方式" />
              </div>
              <div v-else>
                <el-radio-group v-model="renewForm.paymentMethod" class="payment-radio-group" @change="onPaymentMethodChange">
                  <el-radio
                    v-for="method in availablePaymentMethods"
                    :key="method.type"
                    :value="method.type"
                    class="payment-option"
                  >
                    <div class="payment-item">
                      <el-icon class="payment-icon" :class="`${method.type}-icon`">
                        <Money v-if="method.type === 'alipay'" />
                        <CreditCard v-else-if="method.type === 'wechat'" />
                        <Wallet v-else-if="method.type === 'qq'" />
                        <Money v-else />
                      </el-icon>
                      <span class="payment-name">{{ method.name }}</span>
                    </div>
                  </el-radio>
                </el-radio-group>

                <!-- 普通用户不需要选择支付渠道，后端会根据支付方式自动获取管理员配置的渠道 -->
              </div>
            </div>
          </el-form-item>
        </el-form>
      </div>
      
      <template #footer>
        <el-button @click="renewDialogVisible = false">取消</el-button>
        <el-button
          type="primary"
          @click="confirmRenew"
          :disabled="renewing"
        >
          <el-icon v-if="renewing" class="is-loading">
            <Loading />
          </el-icon>
          {{ renewing ? '创建订单中...' : '确认续费' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 支付结果对话框 -->
    <el-dialog
      v-model="paymentDialogVisible"
      title="支付订单"
      width="600px"
      :close-on-click-modal="false"
    >
      <div v-if="paymentResult" class="payment-result">
        <div class="payment-info">
          <h4>{{ paymentResult.package_name || selectedPackage?.server_name }} - 续费订单</h4>
          <p><strong>订单号:</strong> {{ paymentResult.order_no }}</p>
          <p><strong>金额:</strong> ¥{{ paymentResult.amount }}</p>
          <p><strong>支付方式:</strong> {{ getPaymentMethodName(renewForm.paymentMethod) }}</p>
        </div>

        <!-- 二维码支付 - 微信支付和支付宝当面付 -->
        <div v-if="paymentResult.payment_method === 'wechat' || paymentResult.channel_type === 'alipay_f2f'" class="qrcode-payment">
          <div class="qr-code-section">
            <p><strong>{{ getQRCodeTitle() }}:</strong></p>
            <div class="qr-code-container">
              <canvas ref="paymentQrCanvas" class="qr-code-canvas"></canvas>
              <p class="qr-code-tip">{{ getQRCodeTip() }}</p>
              <div v-if="paymentPolling" class="payment-status">
                <el-icon class="is-loading"><Loading /></el-icon>
                <span>等待支付中，支付成功后将自动跳转...</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 其他支付方式 - 跳转支付 -->
        <div v-else class="redirect-payment">
          <div class="payment-tip">
            <p><strong>{{ getPaymentMethodName(renewForm.paymentMethod) }}页面已在新窗口打开</strong></p>
            <p>请在新窗口中完成支付，支付成功后将自动跳转</p>
            <div v-if="paymentPolling" class="payment-status">
              <el-icon class="is-loading"><Loading /></el-icon>
              <span>等待支付中，支付成功后将自动跳转...</span>
            </div>
          </div>
          <el-button
            type="primary"
            size="large"
            @click="openPaymentUrl(paymentResult.payment_url)"
          >
            <el-icon>
              <Money v-if="renewForm.paymentMethod === 'alipay'" />
              <Wallet v-else-if="renewForm.paymentMethod === 'qq'" />
              <CreditCard v-else />
            </el-icon>
            重新打开{{ getPaymentMethodName(renewForm.paymentMethod) }}页面
          </el-button>
        </div>

        <div class="payment-actions">
          <el-button @click="checkOrderPaymentStatus(paymentResult.order_no)">
            查询支付状态
          </el-button>
          <el-button @click="copyPaymentUrl" v-if="paymentResult.payment_url">
            复制支付链接
          </el-button>
        </div>
      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="closePaymentDialog">关闭</el-button>
          <el-button type="primary" @click="loadPackages">刷新套餐状态</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 套餐详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="套餐详情"
      width="600px"
    >
      <div v-if="selectedPackage" class="package-details">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="配置ID">{{ selectedPackage.id }}</el-descriptions-item>
          <el-descriptions-item label="用户名">{{ selectedPackage.username }}</el-descriptions-item>
          <el-descriptions-item label="FRP密码">{{ selectedPackage.password }}</el-descriptions-item>
          <el-descriptions-item label="域名">{{ selectedPackage.server_domain || '暂无' }}</el-descriptions-item>
          <el-descriptions-item label="IP地址">{{ selectedPackage.server_ip || '暂无' }}</el-descriptions-item>
          <el-descriptions-item label="服务器">{{ selectedPackage.server_name }}</el-descriptions-item>
          <el-descriptions-item label="服务器ID">{{ selectedPackage.server_id }}</el-descriptions-item>
          <el-descriptions-item label="套餐价格">
            <span class="price-info">
              ¥{{ selectedPackage.price ? selectedPackage.price.toFixed(2) : '0.00' }}/月
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="延迟">
            <span v-if="pingLoading" class="ping-loading">
              <el-icon class="is-loading"><Loading /></el-icon>
              <span style="margin-left: 8px;">正在测试延迟...</span>
            </span>
            <span v-else-if="pingResult !== null" class="ping-result">
              <el-tag type="success" size="small">{{ pingResult }}ms</el-tag>
            </span>
            <span v-else class="ping-waiting">
              <el-tag type="info" size="small">等待测试</el-tag>
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="生效时间">{{ selectedPackage.vdate || formatDate(selectedPackage.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="到期时间">{{ selectedPackage.mdate || '永久' }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusTagType(selectedPackage.status)">
              {{ getStatusText(selectedPackage.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDate(selectedPackage.created_at) }}</el-descriptions-item>
        </el-descriptions>
        
        <div class="usage-stats" v-if="selectedPackage.usage_stats">
          <h4>使用统计</h4>
          <el-row :gutter="20">
            <el-col :span="8">
              <div class="usage-item">
                <div class="usage-value">{{ selectedPackage.usage_stats.connections }}</div>
                <div class="usage-label">总连接数</div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="usage-item">
                <div class="usage-value">{{ selectedPackage.usage_stats.data_transfer }}GB</div>
                <div class="usage-label">数据传输</div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="usage-item">
                <div class="usage-value">{{ selectedPackage.usage_stats.uptime }}%</div>
                <div class="usage-label">在线时间</div>
              </div>
            </el-col>
          </el-row>
        </div>
      </div>
    </el-dialog>

    <!-- 通道管理对话框 -->
    <el-dialog
      v-model="channelDialogVisible"
      :title="`${selectedPackage?.username || ''} - 通道管理`"
      width="1200px"
    >
      <div class="channel-header">
        <el-button
          v-if="!isPackageExpired(selectedPackage)"
          type="primary"
          @click="addChannelDialogVisible = true"
        >
          <el-icon><Plus /></el-icon>
          添加通道
        </el-button>
        <el-alert
          v-if="isPackageExpired(selectedPackage)"
          title="套餐已过期，无法添加或删除通道"
          type="warning"
          :closable="false"
        />
      </div>

      <el-table
        :data="channelList"
        v-loading="channelLoading"
        style="width: 100%"
      >
        <el-table-column prop="name" label="通道名称" />
        <el-table-column prop="local_ip" label="本地IP" />
        <el-table-column prop="local_port" label="本地端口" />
        <el-table-column prop="remote_port" label="远程端口" />
        <el-table-column label="域名访问" width="200">
          <template #default="{ row }">
            <a 
              v-if="selectedPackage?.server_domain && row.remote_port" 
              :href="`http://${selectedPackage.server_domain}:${row.remote_port}`"
              target="_blank"
              class="access-link"
            >
              {{ selectedPackage.server_domain }}:{{ row.remote_port }}
            </a>
            <span v-else class="text-muted">暂无域名</span>
          </template>
        </el-table-column>
        <el-table-column label="IP访问" width="200">
          <template #default="{ row }">
            <a 
              v-if="selectedPackage?.server_ip && row.remote_port" 
              :href="`http://${selectedPackage.server_ip}:${row.remote_port}`"
              target="_blank"
              class="access-link"
            >
              {{ selectedPackage.server_ip }}:{{ row.remote_port }}
            </a>
            <span v-else class="text-muted">暂无IP</span>
          </template>
        </el-table-column>
        <el-table-column prop="protocol" label="协议类型" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button
              v-if="!isPackageExpired(selectedPackage)"
              type="danger"
              size="small"
              @click="deleteChannelHandler(row)"
            >
              删除
            </el-button>
            <span v-else class="text-muted">只读</span>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 添加通道对话框 -->
    <el-dialog
      v-model="addChannelDialogVisible"
      title="添加通道"
      width="500px"
    >
      <el-form :model="channelForm" label-width="80px">
        <el-form-item label="通道名称" required>
          <el-input v-model="channelForm.name" placeholder="请输入通道名称" />
        </el-form-item>
        <el-form-item label="本地IP">
          <el-input v-model="channelForm.local_ip" placeholder="默认127.0.0.1" />
        </el-form-item>
        <el-form-item label="本地端口" required>
          <el-input-number v-model="channelForm.local_port" :min="1" :max="65535" placeholder="请输入本地端口" />
        </el-form-item>
        <el-form-item label="远程端口">
          <el-input-number v-model="channelForm.remote_port" :min="1" :max="65535" placeholder="留空自动分配" />
          <div class="form-tip">留空将在服务器端口范围内自动分配可用端口</div>
        </el-form-item>
        <el-form-item label="协议类型" required>
          <el-select v-model="channelForm.protocol" placeholder="请选择协议类型">
            <el-option label="TCP" value="tcp" />
            <el-option label="UDP" value="udp" />
            <el-option label="HTTP" value="http" />
            <el-option label="HTTPS" value="https" />
            <el-option label="STCP" value="stcp" />
            <el-option label="SUDP" value="sudp" />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="addChannelDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveChannel">保存</el-button>
      </template>
    </el-dialog>

    <!-- 客户端下载选择对话框 -->
    <el-dialog
      v-model="clientSelectDialogVisible"
      title="选择客户端类型"
      width="500px"
    >
      <div class="client-selection">
        <div class="client-grid">
          <div
            v-for="client in clientTypes"
            :key="client.type"
            class="client-item"
            @click="downloadClientPackage(client.type)"
          >
            <div class="client-icon">
              <el-icon :size="48">
                <component :is="client.icon" />
              </el-icon>
            </div>
            <div class="client-name">{{ client.name }}</div>
            <div class="client-desc">{{ client.description }}</div>
          </div>
        </div>
      </div>

      <template #footer>
        <el-button @click="clientSelectDialogVisible = false">取消</el-button>
      </template>
    </el-dialog>

    <!-- 配置文件对话框 -->
    <el-dialog
      v-model="configDialogVisible"
      title="FRP配置文件"
      width="600px"
    >
      <div class="config-content">
        <el-input
          v-model="configContent"
          type="textarea"
          :rows="20"
          readonly
          placeholder="配置文件内容"
        />
      </div>

      <template #footer>
        <el-button @click="configDialogVisible = false">关闭</el-button>
        <el-button type="primary" @click="copyConfig">复制配置</el-button>
        <el-button type="success" @click="showClientSelection">下载客户端</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, nextTick } from 'vue'
import QRCode from 'qrcode'
import request from '@/api/request'
import { ElMessage, ElMessageBox } from 'element-plus'
import { extractErrorMessage, isApiSuccess, handleApiCall } from '@/utils/error-handler'
import {
  Search, Monitor, Calendar, Timer, Money, Box,
  CircleCheck, Warning, CircleClose, Loading, Plus,
  Iphone, Platform, Cpu, CreditCard, Wallet
} from '@element-plus/icons-vue'
import { formatDate } from '@/utils'
import { frpConfigStatus } from '@/utils/datadict'
import { pingServer } from '@/utils/pingUtils'
import {
  getUserPackages,
  renewPackage,
  suspendPackage,
  resumePackage,
  getPaymentMethods,
  getRenewPreview
} from '@/api/purchase'
import { frpApi } from '@/api/frp'
import { getServers } from '@/api/servers'
import { getChannels, createChannel, deleteChannel } from '@/api/channels'
import { clientDownloadApi } from '@/api/clientDownload'

// 响应式数据
const loading = ref(false)
const renewing = ref(false)
const packageList = ref([])
const originalPackageList = ref([]) // 保存原始数据，用于过滤
const serverList = ref([])
const selectedPackage = ref(null)
const renewDialogVisible = ref(false)
const detailDialogVisible = ref(false)
const paymentDialogVisible = ref(false)
const paymentResult = ref(null)
const paymentQrCanvas = ref(null)
const paymentPolling = ref(false)
const paymentPollingTimer = ref(null)
const pingLoading = ref(false)
const pingResult = ref(null)
const availablePaymentMethods = ref([])
const loadingPaymentMethods = ref(false)
const renewPreview = ref(null)
const loadingPreview = ref(false)

// 通道管理相关
const channelDialogVisible = ref(false)
const channelList = ref([])
const channelLoading = ref(false)
const addChannelDialogVisible = ref(false)
const channelForm = reactive({
  name: '',
  local_ip: '127.0.0.1',
  local_port: null,
  remote_port: null,
  protocol: 'tcp'
})

// 配置文件相关
const configDialogVisible = ref(false)
const configContent = ref('')

// 客户端下载相关
const clientSelectDialogVisible = ref(false)
const clientTypes = reactive([
  {
    type: 'windows',
    name: 'Windows客户端',
    description: '适用于Windows系统',
    icon: 'Monitor'
  },
  {
    type: 'linux',
    name: 'Linux客户端',
    description: '适用于Linux系统',
    icon: 'Platform'
  },
  {
    type: 'android',
    name: '安卓客户端',
    description: '适用于Android系统',
    icon: 'Iphone'
  },
  {
    type: 'mac',
    name: '苹果客户端',
    description: '适用于macOS系统',
    icon: 'Cpu'
  }
])

// 统计数据
const stats = reactive({
  total_packages: 0,
  active_packages: 0,
  expired_packages: 0,
  expiring_soon: 0
})

// 当前选中的统计类型
const selectedStatType = ref('')

// 筛选表单
const filterForm = reactive({
  status: '',
  server_id: ''
})

// 续费表单
const renewForm = reactive({
  duration: 1,
  paymentMethod: '',  // 支付类型
  channelType: ''     // 支付渠道
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 8,
  total: 0
})

// 加载可用支付方式
const loadPaymentMethods = async () => {
  try {
    loadingPaymentMethods.value = true
    const response = await getPaymentMethods()
    console.log('获取支付方式响应:', response)

    if (response.success && response.data) {
      availablePaymentMethods.value = response.data
      console.log('可用支付方式:', response.data)

      // 设置默认支付方式（只设置支付方式，不设置渠道，渠道由后端自动获取）
      if (response.data.length > 0) {
        renewForm.paymentMethod = response.data[0].type
        console.log('默认支付方式:', renewForm.paymentMethod)
      }
    }
  } catch (error) {
    console.error('获取支付方式失败:', error)
    ElMessage.error('获取支付方式失败')
  } finally {
    loadingPaymentMethods.value = false
  }
}

// 加载续费预览信息
const loadRenewPreview = async () => {
  if (!selectedPackage.value) return

  try {
    loadingPreview.value = true
    const response = await getRenewPreview(selectedPackage.value.id, renewForm.duration)

    if (response.success && response.data) {
      renewPreview.value = response.data
    }
  } catch (error) {
    console.error('获取续费预览失败:', error)
    ElMessage.error('获取续费预览失败')
  } finally {
    loadingPreview.value = false
  }
}

// 加载套餐列表
const loadPackages = async () => {
  try {
    loading.value = true

    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      server_id: filterForm.server_id || undefined,
      status: filterForm.status || undefined,
      order_by: 'mdate',
      order_direction: 'desc'
    }

    // 获取FRP配置数据
    console.log('📦 套餐API请求参数:', params) // 调试日志
    const response = await frpApi.getFrpConfigList(params)
    console.log('📦 套餐API响应:', response) // 调试日志

    if (response && response.items) {
      const items = response.items || []

      // 关联服务器域名信息
      await enrichPackagesWithServerInfo(items)

      // 保存原始数据和显示数据
      originalPackageList.value = [...items]
      packageList.value = [...items]
      pagination.total = response.total || 0
      console.log('✅ 套餐数据加载成功:', packageList.value.length, '条记录')

      // 计算统计数据
      calculateStats(items)
    } else if (response && response.data && response.data.items) {
      // 兼容包装在data中的响应格式
      const items = response.data.items || []

      // 关联服务器域名信息
      await enrichPackagesWithServerInfo(items)

      // 保存原始数据和显示数据
      originalPackageList.value = [...items]
      packageList.value = [...items]
      pagination.total = response.data.total || 0
      console.log('✅ 套餐数据加载成功(data格式):', packageList.value.length, '条记录')

      // 计算统计数据
      calculateStats(items)
    } else {
      originalPackageList.value = []
      packageList.value = []
      pagination.total = 0
      resetStats()
      console.log('⚠️ 套餐API返回空数据或格式错误')
    }
  } catch (error: any) {
    console.error('加载套餐列表失败:', error)
    const errorMsg = extractErrorMessage(error, '加载套餐列表失败')
    ElMessage.error(errorMsg)
    packageList.value = []
    pagination.total = 0
    resetStats()
  } finally {
    loading.value = false
  }
}

// 计算统计数据
const calculateStats = (items: any[]) => {
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()) // 当天0点
  const threeDaysLater = new Date(today.getTime() + 3 * 24 * 60 * 60 * 1000) // 3天后

  let totalPackages = items.length
  let activePackages = 0
  let expiredPackages = 0
  let expiringSoon = 0

  items.forEach(item => {
    const expireTime = item.mdate || item.expire_time || item.expires_at
    if (expireTime) {
      const expireDate = new Date(expireTime)
      const expireDateOnly = new Date(expireDate.getFullYear(), expireDate.getMonth(), expireDate.getDate())

      // 已过期套餐：到期日小于当前日期
      if (expireDateOnly < today) {
        expiredPackages++
      }
      // 即将过期套餐：未来3天内到期（包括今天）
      else if (expireDateOnly <= threeDaysLater) {
        expiringSoon++
        activePackages++ // 即将过期的也算活跃
      }
      // 正常活跃套餐：到期日大于3天后
      else {
        activePackages++
      }
    } else {
      // 如果没有到期时间，默认为活跃
      activePackages++
    }
  })

  stats.total_packages = totalPackages
  stats.active_packages = activePackages
  stats.expired_packages = expiredPackages
  stats.expiring_soon = expiringSoon
}

// 重置统计数据
const resetStats = () => {
  stats.total_packages = 0
  stats.active_packages = 0
  stats.expired_packages = 0
  stats.expiring_soon = 0
}

// 筛选
const handleFilter = () => {
  pagination.page = 1
  loadPackages()
}

// 重置筛选
const resetFilter = () => {
  Object.assign(filterForm, {
    status: '',
    server_id: ''
  })
  handleFilter()
}

// 续费
const handleRenew = async (pkg: any) => {
  selectedPackage.value = pkg
  renewForm.duration = 1

  // 加载支付方式和续费预览
  await Promise.all([
    loadPaymentMethods(),
    loadRenewPreview()
  ])

  renewDialogVisible.value = true
}

// 暂停
const handleSuspend = async (pkg: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要暂停套餐"${pkg.server_name}"吗？`,
      '确认暂停',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await suspendPackage(pkg.id)
    ElMessage.success('套餐已暂停')
    loadPackages()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('暂停套餐失败:', error)
      const errorMsg = error.response?.data?.detail || error.message || '暂停套餐失败'
      ElMessage.error(errorMsg)
    }
  }
}

// 恢复
const handleResume = async (pkg: any) => {
  try {
    await resumePackage(pkg.id)
    ElMessage.success('套餐已恢复')
    loadPackages()
  } catch (error: any) {
    console.error('恢复套餐失败:', error)
    const errorMsg = error.response?.data?.detail || error.message || '恢复套餐失败'
    ElMessage.error(errorMsg)
  }
}

// 查看详情
const handleViewDetails = (pkg: any) => {
  selectedPackage.value = pkg
  detailDialogVisible.value = true

  // 重置ping状态并开始加载
  pingResult.value = null
  pingLoading.value = true

  // 自动开始ping测试
  setTimeout(() => {
    testPing()
  }, 500) // 延迟500ms开始测试，让对话框先显示
}

// 生成随机名称
const generateRandomName = () => {
  const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
  let result = ''
  for (let i = 0; i < 7; i++) {
    result += chars.charAt(Math.floor(Math.random() * chars.length))
  }
  return result
}

// 生成配置文件
const handleDownloadConfig = async (pkg: any) => {
  try {
    selectedPackage.value = pkg

    // 先加载通道数据
    await loadChannels()

    // 获取服务器信息
    const server = serverList.value.find(s => s.id === pkg.server_id)
    if (!server) {
      ElMessage.error('无法获取服务器信息')
      return
    }

    // 生成配置文件内容
    let config = `serverAddr = "${server.domain || server.ip}"\n`
    config += `serverPort = ${server.frp_port || 7000}\n`
    config += `user = "${pkg.username}"\n`
    config += `metadatas.token = "${pkg.password}"\n\n`

    // 添加通道配置
    if (channelList.value.length > 0) {
      channelList.value.forEach(channel => {
        config += `[[proxies]]\n`
        config += `name = "${channel.name || generateRandomName()}"\n`
        config += `type = "${channel.protocol}"\n`
        config += `localIP = "${channel.local_ip}"\n`
        config += `localPort = ${channel.local_port}\n`
        config += `remotePort = ${channel.remote_port}\n\n`
      })
    } else {
      // 如果没有通道，提醒用户添加通道
      config += `[[proxies]]\n`
      config += `name = "${generateRandomName()}"\n`
      config += `type = "tcp"\n`
      config += `localIP = "127.0.0.1"\n`
      config += `localPort = 请先添加通道\n`
      config += `remotePort = 请先添加通道\n\n`
    }

    configContent.value = config
    configDialogVisible.value = true

  } catch (error: any) {
    console.error('生成配置文件失败:', error)
    ElMessage.error('生成配置文件失败')
  }
}

// 复制配置
const copyConfig = async () => {
  try {
    await navigator.clipboard.writeText(configContent.value)
    ElMessage.success('配置已复制到剪贴板')
  } catch (error) {
    ElMessage.error('复制失败，请手动复制')
  }
}

// 显示客户端选择对话框
const showClientSelection = () => {
  if (!selectedPackage.value) {
    ElMessage.error('请先选择套餐')
    return
  }
  clientSelectDialogVisible.value = true
}

// 下载客户端配置包
const downloadClientPackage = async (clientType: string) => {
  if (!selectedPackage.value) {
    ElMessage.error('请先选择套餐')
    return
  }

  try {
    ElMessage.info('正在准备客户端包，请稍候...')

    const response = await clientDownloadApi.downloadClient(selectedPackage.value.id, clientType)

    // 创建下载链接
    const blob = new Blob([response.data], { type: 'application/zip' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url

    // 设置文件名
    const clientNames = {
      windows: 'Windows',
      linux: 'Linux',
      android: 'Android',
      mac: 'macOS'
    }
    const filename = `frp_client_${clientNames[clientType] || clientType}_${selectedPackage.value.username}.zip`
    link.download = filename

    // 触发下载
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

    ElMessage.success(`${clientNames[clientType] || clientType}客户端下载成功`)
    clientSelectDialogVisible.value = false

  } catch (error: any) {
    console.error('下载客户端失败:', error)
    ElMessage.error('下载客户端失败，请稍后重试')
  }
}

// 下载配置文件（保留原功能）
const downloadConfig = () => {
  const blob = new Blob([configContent.value], { type: 'text/plain' })
  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `frp-${selectedPackage.value?.username || 'config'}.toml`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(url)

  ElMessage.success('配置文件下载成功')
}

// 测试延迟
const testPing = async () => {
  if (!selectedPackage.value || !selectedPackage.value.server_id) {
    ElMessage.error('无法获取服务器信息')
    pingLoading.value = false
    return
  }

  // 从服务器列表中找到对应的服务器
  const server = serverList.value.find(s => s.id === selectedPackage.value.server_id)
  if (!server || !server.ip) {
    ElMessage.error('无法获取服务器IP地址')
    pingLoading.value = false
    return
  }

  // 设置加载状态
  pingLoading.value = true

  // 使用统一的延迟测试服务
  try {
    const result = await pingServer(server.id)
    pingResult.value = result.avg > 0 ? result.avg : null
  } catch (error) {
    console.error('延迟测试失败:', error)
    pingResult.value = null
    ElMessage.error('延迟测试失败，请稍后重试')
  } finally {
    pingLoading.value = false
  }
}

// 统计卡片点击处理
const handleStatClick = (type: string) => {
  selectedStatType.value = selectedStatType.value === type ? '' : type
  filterPackagesByType()
}

// 根据统计类型过滤套餐
const filterPackagesByType = () => {
  if (!selectedStatType.value) {
    // 如果没有选中类型，显示所有套餐
    packageList.value = [...originalPackageList.value]
    return
  }

  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const threeDaysLater = new Date(today.getTime() + 3 * 24 * 60 * 60 * 1000)

  // 从原始数据中过滤
  const allPackages = originalPackageList.value
  let filteredPackages = []

  switch (selectedStatType.value) {
    case 'total':
      filteredPackages = [...allPackages]
      break
    case 'active':
      filteredPackages = allPackages.filter(pkg => {
        const expireTime = pkg.mdate || pkg.expire_time || pkg.expires_at
        if (!expireTime) return true
        const expireDate = new Date(expireTime)
        const expireDateOnly = new Date(expireDate.getFullYear(), expireDate.getMonth(), expireDate.getDate())
        return expireDateOnly >= today
      })
      break
    case 'expiring':
      filteredPackages = allPackages.filter(pkg => {
        const expireTime = pkg.mdate || pkg.expire_time || pkg.expires_at
        if (!expireTime) return false
        const expireDate = new Date(expireTime)
        const expireDateOnly = new Date(expireDate.getFullYear(), expireDate.getMonth(), expireDate.getDate())
        return expireDateOnly >= today && expireDateOnly <= threeDaysLater
      })
      break
    case 'expired':
      filteredPackages = allPackages.filter(pkg => {
        const expireTime = pkg.mdate || pkg.expire_time || pkg.expires_at
        if (!expireTime) return false
        const expireDate = new Date(expireTime)
        const expireDateOnly = new Date(expireDate.getFullYear(), expireDate.getMonth(), expireDate.getDate())
        return expireDateOnly < today
      })
      break
    default:
      filteredPackages = [...allPackages]
  }

  packageList.value = filteredPackages
  console.log(`📊 按类型 ${selectedStatType.value} 过滤后的套餐数量:`, filteredPackages.length)
}

// 加载通道列表
const loadChannels = async () => {
  if (!selectedPackage.value) return

  channelLoading.value = true
  try {
    console.log('🔄 开始加载通道列表，套餐ID:', selectedPackage.value.id)

    const response = await getChannels(selectedPackage.value.id.toString())
    console.log('📡 通道API响应:', response)

    if (response && response.items) {
      channelList.value = response.items || []
      console.log('✅ 通道列表加载成功，数量:', channelList.value.length)
    } else {
      channelList.value = []
      console.log('⚠️ 通道API返回空数据')
    }
  } catch (error: any) {
    console.error('加载通道列表失败:', error)
    const errorMsg = error.response?.data?.detail || error.message || '加载通道列表失败'
    ElMessage.error(errorMsg)
    channelList.value = []
  } finally {
    channelLoading.value = false
  }
}

// 保存通道
const saveChannel = async () => {
  if (!selectedPackage.value) return

  // 验证表单
  if (!channelForm.name) {
    ElMessage.error('请填写通道名称')
    return
  }

  if (!channelForm.local_port || channelForm.local_port <= 0) {
    ElMessage.error('请填写有效的本地端口')
    return
  }

  try {
    const channelData = {
      name: channelForm.name,
      local_ip: channelForm.local_ip,
      local_port: channelForm.local_port,
      protocol: channelForm.protocol,
      package_code: selectedPackage.value.id.toString(),
      server_id: selectedPackage.value.server_id
    }

    // 只有当远程端口有值时才添加到请求数据中
    if (channelForm.remote_port) {
      channelData.remote_port = channelForm.remote_port
    }

    console.log('💾 保存通道数据:', channelData)

    const response = await createChannel(channelData)
    console.log('✅ 通道创建API响应:', response)

    // 根据 success 字段判断是否成功
    if (response.success) {
      ElMessage.success(response.message || '通道添加成功')
      addChannelDialogVisible.value = false

      // 重置表单
      Object.assign(channelForm, {
        name: '',
        local_ip: '127.0.0.1',
        local_port: null,
        remote_port: null,
        protocol: 'tcp'
      })

      // 重新加载通道列表
      await loadChannels()
    } else {
      ElMessage.error(response.message || '通道添加失败')
    }

  } catch (error: any) {
    console.error('保存通道失败:', error)
    if (!error.response) {
      ElMessage.error('网络错误，请稍后重试')
    }
  }
}

// 删除通道
const deleteChannelHandler = async (channel: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除通道"${channel.name}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    console.log('🗑️ 删除通道:', channel.name, 'ID:', channel.id)

    await deleteChannel(channel.id)
    console.log('✅ 通道删除API调用成功')

    ElMessage.success('通道删除成功')

    // 重新加载通道列表
    await loadChannels()

  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除通道失败:', error)
      const errorMsg = error.response?.data?.detail || error.message || '删除通道失败'
      ElMessage.error(errorMsg)
    }
  }
}

// 查看通道
const handleViewChannels = (pkg: any) => {
  selectedPackage.value = pkg
  channelDialogVisible.value = true
  loadChannels()
}

// 切换状态
const handleToggleStatus = async (pkg: any) => {
  try {
    const newStatus = pkg.status === 'active' ? 'inactive' : 'active'
    const action = newStatus === 'active' ? '启用' : '暂停'

    await ElMessageBox.confirm(
      `确定要${action}配置"${pkg.username}"吗？`,
      `确认${action}`,
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    // 这里需要调用切换状态的API
    // await toggleFrpConfigStatus(pkg.id, newStatus)
    ElMessage.success(`配置已${action}`)
    loadPackages()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('切换状态失败:', error)
      const errorMsg = error.response?.data?.detail || error.message || '切换状态失败'
      ElMessage.error(errorMsg)
    }
  }
}

// 确认续费
const confirmRenew = async () => {
  // 验证支付方式是否已选择
  if (!renewForm.paymentMethod) {
    ElMessage.warning('请选择支付方式')
    return
  }

  renewing.value = true

  // 构建续费请求数据
  // 普通用户只需要选择支付方式（如"支付宝"），后端会根据管理员配置自动获取对应的支付渠道
  const renewData = {
    duration: renewForm.duration,
    amount: renewPreview.value?.final_amount || calculateRenewPrice(),
    payment_method: renewForm.paymentMethod
    // 不传递 channel_type，后端根据 payment_method 自动查找管理员配置的渠道
  }
  console.log('发送续费请求:', renewData)

  try {
    // 调用续费API
    const response = await renewPackage(selectedPackage.value.id, renewData)

    console.log('续费API响应:', response)
    console.log('续费API响应 - channel_type:', response?.data?.channel_type)
    console.log('续费API响应 - payment_method:', response?.data?.payment_method)

    // 检查响应数据结构 - 新的数据结构在response.data中
    if (response && response.success && response.data) {
      const data = response.data
      console.log('支付渠道类型:', data.channel_type, '是否为当面付:', data.channel_type === 'alipay_f2f')

      if (data.payment_url) {
        // 保存支付结果
        paymentResult.value = {
          order_no: data.order_no,
          amount: data.amount,
          payment_url: data.payment_url,
          package_name: selectedPackage.value?.server_name,
          channel_type: data.channel_type,
          payment_method: data.payment_method
        }

        ElMessage.success('订单创建成功！')

        // 关闭续费对话框，打开支付对话框
        renewDialogVisible.value = false
        paymentDialogVisible.value = true

        // 根据支付渠道类型处理支付界面
        if (renewForm.paymentMethod === 'wechat' || data.channel_type === 'alipay_f2f') {
          // 微信支付和支付宝当面付显示二维码
          await nextTick()
          await generatePaymentQRCode(data.payment_url)
          startPaymentPolling(data.order_no)
        } else {
          // 其他支付方式（支付宝普通、QQ支付、码支付）都直接跳转到新页面
          window.open(data.payment_url, '_blank')
          startPaymentPolling(data.order_no)
        }
      } else {
        ElMessage.success('续费成功！')
        renewDialogVisible.value = false
        loadPackages()
      }
    } else {
      console.error('API响应数据结构异常:', response)
      ElMessage.error('服务器响应异常，请重试')
    }

  } catch (error: any) {
    console.error('续费失败:', error)
    const errorMsg = error.response?.data?.detail || error.message || '续费失败，请重试'
    ElMessage.error(errorMsg)
  } finally {
    renewing.value = false
  }
}

// 支付方式变化处理
const onPaymentMethodChange = (paymentMethod: string) => {
  console.log('支付方式变化:', paymentMethod)
  const selectedMethod = availablePaymentMethods.value.find(m => m.type === paymentMethod)
  console.log('选中的支付方式:', selectedMethod)
  if (selectedMethod && selectedMethod.channels && selectedMethod.channels.length > 0) {
    // 自动选择第一个可用渠道
    renewForm.channelType = selectedMethod.channels[0].channel_type
    console.log('自动选择渠道:', renewForm.channelType)
  }
}

// 获取选中的支付方式
const getSelectedPaymentMethod = () => {
  return availablePaymentMethods.value.find(m => m.type === renewForm.paymentMethod)
}

// 获取二维码标题
const getQRCodeTitle = () => {
  if (renewForm.paymentMethod === 'wechat') {
    return '微信支付二维码'
  } else if (renewForm.paymentMethod === 'alipay' && renewForm.channelType === 'alipay_f2f') {
    return '支付宝当面付二维码'
  }
  return '支付二维码'
}

// 获取二维码提示
const getQRCodeTip = () => {
  if (renewForm.paymentMethod === 'wechat') {
    return '请使用微信扫描上方二维码完成支付'
  } else if (renewForm.paymentMethod === 'alipay' && renewForm.channelType === 'alipay_f2f') {
    return '请使用支付宝扫描上方二维码完成支付'
  }
  return '请扫描上方二维码完成支付'
}

// 获取支付方式名称
const getPaymentMethodName = (method: string) => {
  const methodNames = {
    alipay: '支付宝',
    wechat: '微信支付',
    qq: 'QQ支付',
    codepay: '码支付'
  }
  return methodNames[method] || method
}

// 生成支付二维码
const generatePaymentQRCode = async (url: string) => {
  try {
    if (!paymentQrCanvas.value) {
      console.error('支付二维码画布元素不存在')
      return
    }

    // 生成二维码到canvas
    await QRCode.toCanvas(paymentQrCanvas.value, url, {
      width: 200,
      height: 200,
      margin: 2,
      color: {
        dark: '#000000',
        light: '#FFFFFF'
      }
    })

    console.log('支付二维码生成成功:', url)
  } catch (error) {
    console.error('支付二维码生成失败:', error)
    ElMessage.error('二维码生成失败')
  }
}



// 打开支付URL
const openPaymentUrl = (paymentUrl: string) => {
  if (paymentUrl) {
    window.open(paymentUrl, '_blank')
  } else {
    ElMessage.warning('支付URL不存在')
  }
}

// 复制支付链接
const copyPaymentUrl = async () => {
  try {
    if (paymentResult.value?.payment_url) {
      await navigator.clipboard.writeText(paymentResult.value.payment_url)
      ElMessage.success('支付链接已复制到剪贴板')
    }
  } catch (error) {
    console.error('复制失败:', error)
    ElMessage.error('复制失败，请手动复制')
  }
}

// 查询订单支付状态
const checkOrderPaymentStatus = async (orderNo: string) => {
  try {
    // 这里可以调用查询支付状态的API
    ElMessage.info('正在查询支付状态...')
    // TODO: 实现支付状态查询API
    console.log('查询订单支付状态:', orderNo)
  } catch (error) {
    console.error('查询支付状态失败:', error)
    ElMessage.error('查询失败，请重试')
  }
}

// 开始支付状态轮询（微信支付专用）
const startPaymentPolling = (orderNo: string) => {
  paymentPolling.value = true

  // 清除之前的定时器
  if (paymentPollingTimer.value) {
    clearInterval(paymentPollingTimer.value)
  }

  // 每3秒查询一次支付状态
  paymentPollingTimer.value = setInterval(async () => {
    try {
      // 调用支付状态查询API
      const response = await checkPaymentStatusAPI(orderNo)

      if (response && response.status === 'paid') {
        // 支付成功
        stopPaymentPolling()
        ElMessage.success('支付成功！正在跳转到套餐管理页面...')

        // 关闭支付对话框
        paymentDialogVisible.value = false

        // 延迟1秒后跳转到套餐管理页面
        setTimeout(() => {
          // 刷新套餐数据
          loadPackages()
          ElMessage.success('套餐已续费成功！')
        }, 1000)

      } else if (response && response.status === 'failed') {
        // 支付失败
        stopPaymentPolling()
        ElMessage.error('支付失败，请重试')
      }
      // 如果是pending状态，继续轮询

    } catch (error) {
      console.error('查询支付状态失败:', error)
      // 不停止轮询，继续尝试
    }
  }, 3000)

  // 5分钟后自动停止轮询
  setTimeout(() => {
    if (paymentPolling.value) {
      stopPaymentPolling()
      ElMessage.warning('支付超时，请手动刷新页面查看支付结果')
    }
  }, 300000) // 5分钟
}

// 停止支付状态轮询
const stopPaymentPolling = () => {
  paymentPolling.value = false
  if (paymentPollingTimer.value) {
    clearInterval(paymentPollingTimer.value)
    paymentPollingTimer.value = null
  }
}

// 支付状态查询API
const checkPaymentStatusAPI = async (orderNo: string) => {
  try {
    // 使用与其他接口相同的调用方式
    const data = await request({
      url: `/user/orders/${orderNo}/status`,
      method: 'get'
    })

    console.log(`查询订单 ${orderNo} 状态: ${data.status}`)
    return data

  } catch (error) {
    console.error('支付状态查询API调用失败:', error)
    // 如果API调用失败，返回pending状态继续轮询
    return { status: 'pending' }
  }
}

// 关闭支付对话框
const closePaymentDialog = () => {
  // 停止支付轮询
  stopPaymentPolling()
  // 关闭对话框
  paymentDialogVisible.value = false
}

// 计算续费价格（不含折扣）
const calculateRenewPrice = () => {
  if (!selectedPackage.value) return 0

  // 使用套餐的实际价格
  const basePrice = selectedPackage.value.price || 0
  const duration = renewForm.duration
  const total = basePrice * duration

  return Math.round(total * 100) / 100
}

// 移除了折扣功能

// 获取新到期时间
const getNewExpireDate = () => {
  if (!selectedPackage.value) return ''

  // 使用mdate或expires_at，如果都没有则使用当前时间
  const expireTime = selectedPackage.value.mdate || selectedPackage.value.expires_at
  let currentExpire

  if (expireTime) {
    currentExpire = new Date(expireTime)
    // 检查日期是否有效
    if (isNaN(currentExpire.getTime())) {
      currentExpire = new Date() // 如果日期无效，使用当前时间
    }
  } else {
    currentExpire = new Date() // 如果没有到期时间，使用当前时间
  }

  const newExpire = new Date(currentExpire)
  newExpire.setMonth(newExpire.getMonth() + renewForm.duration)

  return formatDate(newExpire, 'YYYY-MM-DD')
}

// 获取剩余天数
const getRemainingDays = (expireDate: string) => {
  if (!expireDate) return 0

  const now = new Date()
  const expire = new Date(expireDate)

  // 将时间设置为当天的开始，便于比较
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const expireDay = new Date(expire.getFullYear(), expire.getMonth(), expire.getDate())

  const diffTime = expireDay.getTime() - today.getTime()
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))

  // 如果是当天到期(diffDays = 0)，显示1天；如果已过期，显示0天
  if (diffDays === 0) {
    return 1 // 当天到期显示1天
  } else if (diffDays < 0) {
    return 0 // 已过期显示0天
  } else {
    return diffDays // 未来的天数
  }
}

// 获取使用百分比
const getUsagePercentage = (startDate: string, endDate: string) => {
  if (!startDate || !endDate) return 0

  const now = new Date()
  const start = new Date(startDate)
  const end = new Date(endDate)

  // 将时间设置为当天的开始，与剩余天数计算保持一致
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const startDay = new Date(start.getFullYear(), start.getMonth(), start.getDate())
  const endDay = new Date(end.getFullYear(), end.getMonth(), end.getDate())

  const totalDays = Math.ceil((endDay.getTime() - startDay.getTime()) / (1000 * 60 * 60 * 24))
  const usedDays = Math.ceil((today.getTime() - startDay.getTime()) / (1000 * 60 * 60 * 24))

  // 如果是当天到期，进度条应该显示接近100%但不是100%
  if (today.getTime() === endDay.getTime()) {
    console.log(`📊 当天到期进度条: 95% (剩余天数应为1天)`)
    return 95 // 当天到期显示95%，表示还有一点时间
  }

  // 如果已过期，显示100%
  if (today.getTime() > endDay.getTime()) {
    console.log(`📊 已过期进度条: 100% (剩余天数应为0天)`)
    return 100
  }

  // 正常情况下的百分比计算
  const percentage = totalDays > 0 ? Math.round((usedDays / totalDays) * 100) : 0
  console.log(`📊 正常进度条: ${percentage}% (总天数: ${totalDays}, 已用天数: ${usedDays})`)
  return Math.min(100, Math.max(0, percentage))
}

// 获取进度条颜色
const getProgressColor = (expireDate: string) => {
  const remainingDays = getRemainingDays(expireDate)
  if (remainingDays <= 7) return '#f56c6c'
  if (remainingDays <= 30) return '#e6a23c'
  return '#67c23a'
}

// 获取状态标签类型
const getStatusTagType = (status: string) => {
  return frpConfigStatus.getStatusTagType(status)
}

// 状态文本映射（用于响应式显示）
const statusTextMap = ref<Record<string, string>>({})

// 获取状态文本
const getStatusText = (status: string) => {
  return statusTextMap.value[status] || status
}

// 初始化状态映射
const initStatusMap = async () => {
  try {
    statusTextMap.value = await frpConfigStatus.createStatusMap()
  } catch (error) {
    console.error('初始化状态映射失败:', error)
    // 降级到硬编码映射
    statusTextMap.value = {
      active: '正常',
      inactive: '未激活',
      expired: '已过期',
      suspended: '已暂停',
      disabled: '已禁用'
    }
  }
}

// 获取套餐状态标签
const getPackageStatusTag = (pkg: any) => {
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const threeDaysLater = new Date(today.getTime() + 3 * 24 * 60 * 60 * 1000)

  const expireTime = pkg.mdate || pkg.expire_time || pkg.expires_at
  if (!expireTime) return ''

  const expireDate = new Date(expireTime)
  const expireDateOnly = new Date(expireDate.getFullYear(), expireDate.getMonth(), expireDate.getDate())

  // 已过期
  if (expireDateOnly < today) {
    return '已到期'
  }
  // 即将到期（未来3天内）
  else if (expireDateOnly <= threeDaysLater) {
    return '即将到期'
  }
  // 正常
  else {
    return '正常'
  }
}

// 获取套餐状态标签类型
const getPackageStatusTagType = (pkg: any) => {
  const tag = getPackageStatusTag(pkg)
  switch (tag) {
    case '正常':
      return 'success'
    case '即将到期':
      return 'warning'
    case '已到期':
      return 'danger'
    default:
      return 'info'
  }
}

// 判断是否为试用套餐
const isTrialPackage = (pkg: any) => {
  const vdate = pkg.vdate || pkg.start_date
  const mdate = pkg.mdate || pkg.expire_date

  if (!vdate || !mdate) return false

  const startDate = new Date(vdate)
  const endDate = new Date(mdate)

  // 如果开始日期和结束日期是同一天，则认为是试用
  const startDateOnly = new Date(startDate.getFullYear(), startDate.getMonth(), startDate.getDate())
  const endDateOnly = new Date(endDate.getFullYear(), endDate.getMonth(), endDate.getDate())

  return startDateOnly.getTime() === endDateOnly.getTime()
}

// 判断套餐是否已过期
const isPackageExpired = (pkg: any) => {
  if (!pkg) return false

  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())

  const expireTime = pkg.mdate || pkg.expire_time || pkg.expires_at
  if (!expireTime) return false

  const expireDate = new Date(expireTime)
  const expireDateOnly = new Date(expireDate.getFullYear(), expireDate.getMonth(), expireDate.getDate())

  return expireDateOnly < today
}

// 关联套餐与服务器信息
const enrichPackagesWithServerInfo = async (packages: any[]) => {
  try {
    // 确保服务器列表已加载
    if (serverList.value.length === 0) {
      await loadServers()
    }

    // 为每个套餐关联服务器域名和IP
    packages.forEach(pkg => {
      const server = serverList.value.find(s => s.id === pkg.server_id)
      if (server) {
        pkg.server_domain = server.domain || '暂无'
        pkg.server_ip = server.ip || '暂无'
        console.log(`✅ 套餐 ${pkg.username} 关联域名: ${pkg.server_domain}, IP: ${pkg.server_ip}`)
      } else {
        pkg.server_domain = '暂无'
        pkg.server_ip = '暂无'
        console.log(`⚠️ 套餐 ${pkg.username} 未找到对应服务器`)
      }
    })
  } catch (error) {
    console.error('关联服务器信息失败:', error)
  }
}

// 加载服务器列表
const loadServers = async () => {
  try {
    const response = await getServers({ page: 1, page_size: 1000 })
    console.log('🖥️ 服务器API响应:', response) // 调试日志

    if (response && response.items) {
      serverList.value = response.items || []
      console.log('✅ 服务器数据加载成功:', serverList.value.length, '个服务器')
    } else {
      serverList.value = []
      console.log('⚠️ 服务器API返回空数据或格式错误')
    }
  } catch (error: any) {
    console.error('加载服务器列表失败:', error)
    serverList.value = []
  }
}

// 初始化
onMounted(async () => {
  await initStatusMap()
  loadServers()
  loadPackages()
})
</script>

<style scoped>
.stats-section {
  margin-bottom: 30px;
}

.stats-card {
  position: relative;
  overflow: hidden;
}

.stats-content {
  padding: 10px 0;
}

.stats-value {
  font-size: 28px;
  font-weight: bold;
  color: var(--el-text-color-primary);
  margin-bottom: 5px;
}

.stats-label {
  font-size: 14px;
  color: var(--el-text-color-regular);
}

.stats-icon {
  position: absolute;
  right: 20px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 40px;
  opacity: 0.3;
  color: var(--el-color-primary);
}

.stats-icon.active {
  color: #67c23a;
}

.stats-icon.warning {
  color: #e6a23c;
}

.stats-icon.money {
  color: #f56c6c;
}

.filter-section {
  margin-bottom: 20px;
  padding: 20px;
  background: var(--el-bg-color-page);
  border-radius: 8px;
}

.packages-grid {
  margin-bottom: 20px;
}

.package-card {
  margin-bottom: 32px;
  height: 100%;
}

.package-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.package-name {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.package-info {
  margin-bottom: 15px;
}

.info-item {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  font-size: 14px;
  color: var(--el-text-color-regular);
}

.info-item .el-icon {
  margin-right: 8px;
  color: var(--el-color-primary);
}

.package-progress {
  margin-bottom: 20px;
}

.progress-label {
  margin-bottom: 8px;
  font-size: 14px;
  color: var(--el-text-color-regular);
}

.package-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.package-actions .el-button {
  flex: 1;
  min-width: 60px;
}

.renew-form .package-summary {
  margin-bottom: 20px;
  padding: 15px;
  background: var(--el-bg-color-page);
  border-radius: 6px;
}

.renew-form .package-summary h4 {
  margin: 0 0 5px 0;
}

.renew-price {
  font-size: 18px;
  font-weight: bold;
  color: var(--el-color-primary);
}

/* 移除了折扣相关样式 */

.new-expire-date {
  font-weight: bold;
  color: var(--el-color-success);
}

.usage-stats {
  margin-top: 20px;
}

.usage-stats h4 {
  margin-bottom: 15px;
  color: var(--el-text-color-primary);
}

.usage-item {
  text-align: center;
  padding: 15px;
  background: var(--el-bg-color-page);
  border-radius: 6px;
}

.usage-value {
  font-size: 24px;
  font-weight: bold;
  color: var(--el-color-primary);
  margin-bottom: 5px;
}

.usage-label {
  font-size: 14px;
  color: var(--el-text-color-regular);
}

/* 延迟测试样式 */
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

.ping-loading {
  display: flex;
  align-items: center;
  color: var(--el-color-primary);
  font-weight: 500;
}

.ping-result {
  display: flex;
  align-items: center;
}

.ping-waiting {
  display: flex;
  align-items: center;
}

/* 统计卡片可点击样式 */
.stats-card.clickable {
  cursor: pointer;
  transition: all 0.3s ease;
}

.stats-card.clickable:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.stats-card.clickable.active {
  border: 2px solid var(--el-color-primary);
  box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.2);
}

/* 套餐头部样式 */
.package-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.header-right {
  display: flex;
  gap: 4px;
  flex-direction: column;
  align-items: flex-end;
}

.status-tag,
.trial-tag {
  margin-bottom: 2px;
}

/* 通道管理样式 */
.channel-header {
  margin-bottom: 16px;
  display: flex;
  justify-content: flex-end;
}

.text-muted {
  color: var(--el-text-color-placeholder);
  font-size: 12px;
}

/* 客户端选择样式 */
.client-selection {
  padding: 20px 0;
}

.client-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.client-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
  border: 2px solid var(--el-border-color);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  background: var(--el-bg-color);
}

.client-item:hover {
  border-color: var(--el-color-primary);
  background: var(--el-color-primary-light-9);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.client-icon {
  margin-bottom: 12px;
  color: var(--el-color-primary);
}

.client-name {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 8px;
  color: var(--el-text-color-primary);
}

.client-desc {
  font-size: 12px;
  color: var(--el-text-color-regular);
  text-align: center;
}

/* 配置文件样式 */
.config-content {
  margin-bottom: 16px;
}

.config-content .el-textarea__inner {
  font-family: 'Courier New', monospace;
  font-size: 12px;
  line-height: 1.4;
}

/* 表单提示样式 */
.form-tip {
  font-size: 12px;
  color: var(--el-text-color-regular);
  margin-top: 4px;
  line-height: 1.4;
}

/* 支付方式选择样式 */
.payment-methods {
  margin-top: 10px;
}

/* 支付提示样式 */
.payment-tip {
  text-align: center;
  padding: 20px;
  background: var(--el-bg-color-page);
  border-radius: 8px;
  margin-bottom: 20px;
}

.payment-tip p {
  margin: 8px 0;
  color: var(--el-text-color-regular);
}

.payment-tip p:first-child {
  font-weight: bold;
  color: var(--el-text-color-primary);
  font-size: 16px;
}

.payment-radio-group {
  display: flex;
  flex-direction: column;
  gap: 12px;
  align-items: flex-start;
}

.payment-option {
  margin: 0;
  padding: 12px;
  border: 2px solid #e4e7ed;
  border-radius: 8px;
  transition: all 0.3s ease;
  cursor: pointer;
  width: 100%;
  max-width: 300px;
}

.payment-option:hover {
  border-color: #409eff;
  background-color: #f0f9ff;
}

.payment-option.is-checked {
  border-color: #409eff;
  background-color: #f0f9ff;
}

.payment-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.payment-icon {
  font-size: 20px;
}

.alipay-icon {
  color: #1677ff;
}

.wechat-icon {
  color: #07c160;
}

.qq-icon {
  color: #12b7f5;
}

.codepay-icon {
  color: #ff6b35;
}

.payment-name {
  font-size: 14px;
  font-weight: 500;
}

.price-info {
  display: flex;
  align-items: center;
  font-weight: 600;
  color: #e6a23c;
}

/* 支付结果样式 */
.payment-result {
  text-align: center;
}

.payment-info {
  margin-bottom: 20px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  text-align: left;
}

.payment-info h4 {
  margin: 0 0 12px 0;
  color: var(--el-text-color-primary);
}

.payment-info p {
  margin: 8px 0;
  color: var(--el-text-color-regular);
}

.alipay-payment {
  margin: 20px 0;
}

.wechat-payment {
  margin: 20px 0;
}

.qr-code-section {
  margin-top: 15px;
}

.qr-code-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px dashed #d0d7de;
  margin: 16px 0;
}

.qr-code-canvas {
  border: 1px solid #e1e4e8;
  border-radius: 4px;
  background: white;
}

.qr-code-tip {
  margin: 10px 0 0 0;
  color: #666;
  font-size: 14px;
  text-align: center;
}

.payment-actions {
  margin-top: 20px;
  display: flex;
  justify-content: center;
  gap: 12px;
}

/* 支付状态样式 */
.payment-status {
  margin-top: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: var(--el-color-primary);
  font-size: 14px;
}

.payment-status .el-icon {
  font-size: 16px;
}

/* 页面加载遮罩样式 */
.page-container {
  position: relative;
  min-height: 400px;
}

/* 访问链接样式 */
.access-link {
  color: var(--el-color-primary);
  text-decoration: none;
  font-size: 13px;
  font-weight: 500;
  transition: color 0.2s ease;
}

.access-link:hover {
  color: var(--el-color-primary-light-3);
  text-decoration: underline;
}

.text-muted {
  color: var(--el-text-color-placeholder);
  font-size: 12px;
}
</style>
