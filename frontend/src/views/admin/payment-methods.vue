<template>
  <div class="payment-methods-page" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <el-card class="page-header">
      <template #header>
        <div class="header-content">
          <h2>支付方式管理</h2>
          <p>配置3种支付方式，选择对应的支付渠道</p>
        </div>
      </template>
      
      <div class="quick-actions">
        <el-button @click="loadPaymentMethods(true)">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
        <el-button type="info" @click="goToChannelConfig">
          <el-icon><Setting /></el-icon>
          管理支付渠道
        </el-button>
      </div>
    </el-card>

    <!-- 支付方式配置 -->
    <div class="payment-methods-container">
      <el-row :gutter="20">
        <el-col :span="8" v-for="method in paymentMethods" :key="method.type">
          <el-card class="payment-method-card" :class="{ 'enabled': method.is_enabled }">
            <template #header>
              <div class="method-header">
                <div class="method-icon">
                  <el-icon :size="32">
                    <Money v-if="method.type === 'alipay'" />
                    <Wallet v-else-if="method.type === 'wechat'" />
                    <CreditCard v-else />
                  </el-icon>
                </div>
                <div class="method-info">
                  <h3>{{ method.name }}</h3>
                  <el-tag :type="method.is_enabled ? 'success' : 'info'" size="small">
                    {{ method.is_enabled ? '已启用' : '未启用' }}
                  </el-tag>
                </div>
                <div class="method-toggle">
                  <el-switch 
                    v-model="method.is_enabled"
                    @change="togglePaymentMethod(method)"
                  />
                </div>
              </div>
            </template>

            <div class="method-content">
              <div class="channel-selection">
                <el-form-item label="选择支付渠道">
                  <el-select
                    v-model="method.selected_channel_id"
                    placeholder="请选择支付渠道"
                    style="width: 100%"
                    @change="handleChannelChange(method)"
                    :disabled="method.available_channels.length === 0"
                  >
                    <el-option
                      v-for="channel in method.available_channels"
                      :key="channel.id"
                      :label="channel.channel_name"
                      :value="channel.id"
                    >
                      <div class="channel-option">
                        <span>{{ channel.channel_name }}</span>
                        <el-tag size="small" type="warning" effect="plain">{{ getChannelTypeName(channel.channel_type) }}</el-tag>
                      </div>
                    </el-option>
                    <!-- 无可用渠道时的提示 -->
                    <el-option v-if="method.available_channels.length === 0" value="" disabled>
                      <span style="color: var(--el-text-color-placeholder)">暂无可用渠道，请先创建支付渠道</span>
                    </el-option>
                  </el-select>
                </el-form-item>
              </div>

              <!-- 选中渠道信息 -->
              <div v-if="method.selected_channel" class="selected-channel-info">
                <el-divider content-position="left">当前渠道信息</el-divider>
                <div class="channel-details">
                  <div class="detail-item">
                    <span class="label">渠道名称:</span>
                    <span class="value">{{ method.selected_channel.channel_name }}</span>
                  </div>
                  <div class="detail-item">
                    <span class="label">渠道类型:</span>
                    <span class="value">{{ getChannelTypeName(method.selected_channel.channel_type) }}</span>
                  </div>
                  <div class="detail-item">
                    <span class="label">支持方式:</span>
                    <div class="supported-methods">
                      <el-tag
                        v-for="supportedMethod in method.selected_channel.supported_methods"
                        :key="supportedMethod"
                        size="small"
                        type="success"
                        effect="plain"
                      >
                        {{ getPaymentMethodName(supportedMethod) }}
                      </el-tag>
                    </div>
                  </div>
                  <div class="detail-item">
                    <span class="label">渠道状态:</span>
                    <el-tag :type="method.selected_channel.is_enabled ? 'success' : 'danger'" size="small">
                      {{ method.selected_channel.is_enabled ? '已启用' : '已禁用' }}
                    </el-tag>
                  </div>
                </div>
              </div>

              <!-- 操作按钮 -->
              <div class="method-actions-footer">
                <el-button
                  type="primary"
                  @click="savePaymentMethod(method)"
                  :disabled="!method.selected_channel_id"
                  size="small"
                >
                  保存配置
                </el-button>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 支付功能测试区域 -->
    <el-card class="test-section" v-if="hasEnabledMethods">
      <template #header>
        <h3>支付功能测试</h3>
      </template>
      
      <div class="test-content">
        <el-form :model="testForm" label-width="120px" style="max-width: 600px;">
          <el-form-item label="测试金额">
            <el-input-number 
              v-model="testForm.amount" 
              :min="0.01" 
              :max="100" 
              :precision="2"
              style="width: 200px;"
            />
            <span style="margin-left: 8px; color: var(--el-text-color-regular);">元</span>
          </el-form-item>
          
          <el-form-item label="选择支付方式">
            <el-radio-group v-model="testForm.payment_method">
              <el-radio 
                v-for="method in enabledMethods" 
                :key="method.type"
                :label="method.type"
                :disabled="!method.selected_channel_id"
              >
                {{ method.name }}
              </el-radio>
            </el-radio-group>
          </el-form-item>
          
          <el-form-item>
            <el-button 
              type="primary" 
              @click="startPaymentTest"
              :disabled="!testForm.payment_method"
              :loading="testing"
            >
              开始测试支付
            </el-button>
            <el-button @click="resetTestForm">重置</el-button>
          </el-form-item>
        </el-form>
        
        <!-- 测试结果 -->
        <div v-if="testResult" class="test-result">
          <el-divider content-position="left">测试结果</el-divider>
          <el-alert
            :title="testResult.success ? '测试成功' : '测试失败'"
            :type="testResult.success ? 'success' : 'error'"
            :description="testResult.message"
            show-icon
            :closable="false"
          />

          <!-- 微信支付二维码显示 -->
          <div v-if="testResult.qr_code && testResult.payment_type === 'wechat'" class="qr-code-section">
            <el-divider content-position="left">微信支付二维码</el-divider>
            <div class="qr-code-container">
              <div class="qr-code-image">
                <img :src="`data:image/png;base64,${testResult.qr_code}`" alt="微信支付二维码" />
              </div>
              <div class="qr-code-tips">
                <p><el-icon><InfoFilled /></el-icon> 请使用微信扫描二维码完成支付</p>
                <p>支付金额：<strong>¥{{ testResult.amount }}</strong></p>
                <p>订单号：{{ testResult.order_no }}</p>
              </div>
            </div>
          </div>

          <!-- 支付宝当面付二维码显示 -->
          <div v-if="testResult.is_qr_payment && testResult.payment_type === 'alipay_f2f'" class="qr-code-section">
            <el-divider content-position="left">支付宝当面付二维码</el-divider>
            <div class="qr-code-container">
              <div class="qr-code-image">
                <canvas ref="alipayQrCanvas"></canvas>
              </div>
              <div class="qr-code-tips">
                <p><el-icon><InfoFilled /></el-icon> 请使用支付宝扫描二维码完成支付</p>
                <p>支付金额：<strong>¥{{ testResult.amount }}</strong></p>
                <p>订单号：{{ testResult.order_no }}</p>
                <p v-if="testResult.is_demo" style="color: #e6a23c;">
                  <el-icon><Warning /></el-icon> {{ testResult.demo_reason || '演示二维码，仅供测试' }}
                </p>
              </div>
            </div>
          </div>

          <!-- 支付链接（非二维码支付时显示） -->
          <div v-if="testResult.payment_url && !isQrCodePayment" class="payment-url">
            <p><strong>支付链接:</strong></p>
            <el-input
              v-model="testResult.payment_url"
              readonly
              type="textarea"
              :rows="3"
            />
            <div style="margin-top: 8px;">
              <el-button size="small" @click="copyPaymentUrl">复制链接</el-button>
              <el-button size="small" type="primary" @click="openPaymentUrl">打开支付页面</el-button>
            </div>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted, computed, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh, Setting, Money, Wallet, CreditCard, InfoFilled, Warning } from '@element-plus/icons-vue'
import QRCode from 'qrcode'
import { useRouter } from 'vue-router'
import { formatDate } from '@/utils'

// 支付方式和渠道API
import { paymentConfigApi } from '@/api/paymentConfig'
import { getChannelOptions } from '@/api/payment-channels'

const router = useRouter()

// 响应式数据
const paymentMethods = ref([])
const allChannels = ref([])
const loading = ref(false)
const testing = ref(false)
const testResult = ref(null)
const alipayQrCanvas = ref(null)

// 支付方式定义
const methodDefinitions = [
  {
    type: 'alipay',
    name: '支付宝支付',
    description: '用户使用支付宝付款',
    icon: 'Money'
  },
  {
    type: 'wechat',
    name: '微信支付',
    description: '用户使用微信付款',
    icon: 'Wallet'
  },
  {
    type: 'qq',
    name: 'QQ支付',
    description: '用户使用QQ付款',
    icon: 'CreditCard'
  }
]

// 测试表单
const testForm = reactive({
  amount: 0.01,
  payment_method: ''
})

// 计算属性
const hasEnabledMethods = computed(() => {
  return paymentMethods.value.some(method => method.is_enabled && method.selected_channel_id)
})

const enabledMethods = computed(() => {
  return paymentMethods.value.filter(method => method.is_enabled && method.selected_channel_id)
})

// 判断是否为二维码支付
const isQrCodePayment = computed(() => {
  if (!testResult.value) return false
  // 微信支付有 qr_code（base64图片）
  if (testResult.value.qr_code && testResult.value.payment_type === 'wechat') return true
  // 支付宝当面付有 is_qr_payment 标记
  if (testResult.value.is_qr_payment && testResult.value.payment_type === 'alipay_f2f') return true
  return false
})

// 获取支付方式名称
const getPaymentMethodName = (method: string) => {
  const methodNames: Record<string, string> = {
    alipay: '支付宝支付',
    wechat: '微信支付',
    qq: 'QQ支付'
  }
  return methodNames[method] || method
}

// 获取渠道类型名称
const getChannelTypeName = (type: string) => {
  const typeNames: Record<string, string> = {
    alipay: '支付宝官方',
    alipay_f2f: '支付宝当面付',
    wechat: '微信支付官方',
    codepay: '码支付平台',
    epay: '易支付平台'
  }
  return typeNames[type] || type
}

// 加载支付方式配置
const loadPaymentMethods = async (forceRefresh = false) => {
  try {
    loading.value = true

    // 添加时间戳参数避免缓存
    const timestamp = forceRefresh ? Date.now() : undefined
    const params = timestamp ? { _t: timestamp } : {}

    // 加载当前支付配置
    const configResponse = await paymentConfigApi.getPaymentConfigs(params)
    console.log('支付配置API响应:', configResponse)
    const currentConfigs = configResponse.items || []  // 修复：使用 items 字段
    console.log('当前支付配置:', currentConfigs)

    // 加载所有可用渠道
    const channelResponse = await getChannelOptions()
    console.log('渠道API响应:', channelResponse)
    allChannels.value = channelResponse.data || []
    console.log('所有渠道数据:', allChannels.value)

    // 初始化支付方式数据
    paymentMethods.value = methodDefinitions.map(def => {
      const existingConfig = currentConfigs.find(config => config.payment_type === def.type)
      const availableChannels = allChannels.value.filter(channel =>
        channel.supported_methods.includes(def.type)
      )

      console.log(`${def.type} 支付方式:`)
      console.log('  - 现有配置:', existingConfig)
      console.log('  - 可用渠道:', availableChannels)
      console.log('  - 渠道过滤条件:', def.type)

      return {
        ...def,
        id: existingConfig?.id,
        is_enabled: existingConfig?.is_enabled || false,
        selected_channel_id: existingConfig?.channel_id || null,
        available_channels: availableChannels,
        selected_channel: availableChannels.find(c => c.id === existingConfig?.channel_id) || null
      }
    })

    console.log('支付方式配置加载完成:', paymentMethods.value)

  } catch (error) {
    console.error('加载支付方式失败:', error)
    ElMessage.error('加载支付方式失败')
  } finally {
    loading.value = false
  }
}

// 切换支付方式状态
const togglePaymentMethod = async (method: any) => {
  // 如果要启用但没有选择渠道，阻止启用并提示
  if (method.is_enabled && !method.selected_channel_id) {
    ElMessage.warning('请先选择支付渠道')
    // 使用 nextTick 确保 DOM 更新后再重置状态
    await nextTick()
    method.is_enabled = false
    return
  }

  // 如果要禁用，直接保存
  if (!method.is_enabled) {
    await savePaymentMethod(method)
    return
  }

  // 如果要启用且已选择渠道，保存配置
  await savePaymentMethod(method)
}

// 处理渠道变更
const handleChannelChange = async (method: any) => {
  // 重新加载最新的渠道数据以确保状态是最新的
  try {
    const channelResponse = await getChannelOptions()
    const latestChannels = channelResponse.data || []

    // 更新当前方法的可用渠道列表
    const availableChannels = latestChannels.filter(channel =>
      channel.supported_methods.includes(method.type)
    )
    method.available_channels = availableChannels

    // 找到选中的渠道
    const selectedChannel = availableChannels.find(c => c.id === method.selected_channel_id)
    method.selected_channel = selectedChannel

    if (!selectedChannel) {
      ElMessage.warning('选择的渠道不存在或已被删除')
      method.selected_channel_id = null
    } else if (!selectedChannel.is_enabled) {
      ElMessage.warning('选择的渠道未启用，请先在渠道管理中启用该渠道')
    }
  } catch (error) {
    console.error('更新渠道状态失败:', error)
    // 如果更新失败，仍然使用原有逻辑
    const selectedChannel = method.available_channels.find(c => c.id === method.selected_channel_id)
    method.selected_channel = selectedChannel
  }
}

// 保存支付方式配置
const savePaymentMethod = async (method: any) => {
  try {
    const configData = {
      payment_type: method.type,
      channel_type: method.selected_channel?.channel_type || '',
      channel_id: method.selected_channel_id,
      is_enabled: method.is_enabled,
      config_data: {}
    }

    const response = await paymentConfigApi.createOrUpdatePaymentConfig(configData)

    ElMessage.success('支付方式配置保存成功')

    // 更新本地数据以反映保存的结果
    if (response && response.id) {
      method.id = response.id
    }

    // 强制重新加载配置以确保数据同步
    await loadPaymentMethods(true)

  } catch (error) {
    console.error('保存支付方式配置失败:', error)
    ElMessage.error('保存支付方式配置失败')

    // 如果保存失败，恢复之前的状态
    method.is_enabled = !method.is_enabled
  }
}


// 开始支付测试
const startPaymentTest = async () => {
  try {
    testing.value = true
    testResult.value = null

    // 找到选择的支付方式
    const selectedMethod = paymentMethods.value.find(m => m.type === testForm.payment_method)
    if (!selectedMethod) {
      throw new Error('未找到选择的支付方式')
    }

    if (!selectedMethod.selected_channel) {
      throw new Error('支付方式未配置渠道')
    }

    console.log('开始支付测试:', {
      payment_type: testForm.payment_method,
      channel_type: selectedMethod.selected_channel.channel_type,
      amount: testForm.amount,
      subject: '支付功能测试'
    })

    const result = await paymentConfigApi.testPayment({
      payment_type: testForm.payment_method,
      channel_type: selectedMethod.selected_channel.channel_type,
      amount: testForm.amount,
      subject: '支付功能测试'
    })

    testResult.value = {
      success: result.success,
      message: result.message || '支付测试完成',
      payment_url: result.payment_url || null,
      payment_type: result.payment_type,
      channel_type: result.channel_type,
      qr_code: result.qr_code || null,
      amount: result.amount,
      order_no: result.order_no,
      is_qr_payment: result.is_qr_payment || false,
      is_demo: result.is_demo || false,
      demo_reason: result.demo_reason || ''
    }

    // 如果是支付宝当面付，生成二维码
    if (result.is_qr_payment && result.payment_type === 'alipay_f2f' && result.qr_code) {
      await nextTick()
      generateAlipayQrCode(result.qr_code)
    }

  } catch (error) {
    console.error('支付测试失败:', error)
    testResult.value = {
      success: false,
      message: '支付测试失败: ' + (error.response?.data?.detail || error.message)
    }
  } finally {
    testing.value = false
  }
}

// 重置测试表单
const resetTestForm = () => {
  testForm.amount = 0.01
  testForm.payment_method = ''
  testResult.value = null
}

// 生成支付宝当面付二维码
const generateAlipayQrCode = async (qrCodeUrl: string) => {
  try {
    if (!alipayQrCanvas.value) {
      console.error('二维码画布未找到')
      return
    }
    
    await QRCode.toCanvas(alipayQrCanvas.value, qrCodeUrl, {
      width: 200,
      margin: 2,
      color: {
        dark: '#000000',
        light: '#ffffff'
      }
    })
    
    console.log('支付宝当面付二维码生成成功')
  } catch (error) {
    console.error('生成支付宝二维码失败:', error)
    ElMessage.error('生成二维码失败')
  }
}

// 复制支付链接
const copyPaymentUrl = () => {
  if (testResult.value?.payment_url) {
    navigator.clipboard.writeText(testResult.value.payment_url)
    ElMessage.success('支付链接已复制到剪贴板')
  }
}

// 打开支付页面
const openPaymentUrl = () => {
  if (testResult.value?.payment_url) {
    window.open(testResult.value.payment_url, '_blank')
  }
}

// 前往渠道配置页面
const goToChannelConfig = () => {
  router.push({ name: 'PaymentChannels' })
}

// 页面可见性变化时刷新数据
const handleVisibilityChange = () => {
  if (!document.hidden) {
    // 页面变为可见时刷新数据
    loadPaymentMethods()
  }
}

// 初始化
onMounted(() => {
  loadPaymentMethods()

  // 监听页面可见性变化
  document.addEventListener('visibilitychange', handleVisibilityChange)
})

// 清理
onUnmounted(() => {
  document.removeEventListener('visibilitychange', handleVisibilityChange)
})
</script>

<style scoped>
.payment-methods-page {
  padding: 20px;
  position: relative;
  min-height: 400px;
}

.page-header {
  margin-bottom: 20px;
}

.header-content h2 {
  margin: 0 0 8px 0;
  color: var(--el-text-color-primary);
}

.header-content p {
  margin: 0;
  color: var(--el-text-color-regular);
}

.quick-actions {
  margin-top: 16px;
}

/* 支付方式容器 */
.payment-methods-container {
  margin-bottom: 30px;
}

.payment-method-card {
  height: 100%;
  transition: all 0.3s ease;
}

.payment-method-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.payment-method-card.enabled {
  border: 2px solid var(--el-color-success);
}

/* 方式头部 */
.method-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.method-icon {
  color: var(--el-color-primary);
}

.method-info {
  flex: 1;
}

.method-info h3 {
  margin: 0 0 4px 0;
  font-size: 16px;
  font-weight: 600;
  color: var(--el-text-color-primary);
}

.method-toggle {
  margin-left: auto;
}

/* 方式内容 */
.method-content {
  padding: 16px 0;
}

.channel-selection {
  margin-bottom: 16px;
}

.channel-option {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

/* 选中渠道信息 */
.selected-channel-info {
  margin: 16px 0;
}

.channel-details {
  background: var(--el-bg-color-page);
  padding: 12px;
  border-radius: 6px;
}

.detail-item {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.detail-item:last-child {
  margin-bottom: 0;
}

.detail-item .label {
  min-width: 80px;
  font-weight: 500;
  color: var(--el-text-color-regular);
}

.detail-item .value {
  color: var(--el-text-color-primary);
}

.supported-methods {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}

/* 操作按钮 */
.method-actions-footer {
  display: flex;
  gap: 8px;
  margin-top: 16px;
}

.method-actions-footer .el-button {
  flex: 1;
}

/* 测试区域 */
.test-section {
  margin-top: 30px;
}

.test-section h3 {
  margin: 0;
  color: var(--el-text-color-primary);
}

.test-content {
  padding: 16px 0;
}

.test-result {
  margin-top: 20px;
  padding: 16px;
  background: var(--el-bg-color-page);
  border-radius: 6px;
}

.payment-url {
  margin-top: 12px;
}

.payment-url p {
  margin: 0 0 8px 0;
  font-weight: 500;
}

/* 二维码样式 */
.qr-code-section {
  margin-top: 16px;
}

.qr-code-container {
  display: flex;
  gap: 20px;
  align-items: flex-start;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.qr-code-image {
  flex-shrink: 0;
}

.qr-code-image img,
.qr-code-image canvas {
  width: 200px;
  height: 200px;
  border: 1px solid #ddd;
  border-radius: 8px;
  background: white;
  padding: 8px;
}

.qr-code-tips {
  flex: 1;
  padding-left: 16px;
}

.qr-code-tips p {
  margin: 0 0 12px 0;
  display: flex;
  align-items: center;
  gap: 8px;
  color: #666;
}

.qr-code-tips p:first-child {
  color: #409eff;
  font-weight: 500;
  font-size: 16px;
}

.qr-code-tips strong {
  color: #e6a23c;
  font-size: 18px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .payment-methods-page {
    padding: 12px;
  }

  .method-actions-footer {
    flex-direction: column;
  }

  .method-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .method-toggle {
    margin-left: 0;
    align-self: flex-end;
  }
}
</style>
