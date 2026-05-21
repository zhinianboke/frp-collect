<template>
  <div class="payment-channels-page">
    <el-card class="page-header">
      <template #header>
        <div class="header-content">
          <h2>支付渠道管理</h2>
          <p>配置和管理支付渠道，每种渠道类型可以创建多个配置</p>
        </div>
      </template>
      
      <div class="quick-actions">
        <el-button type="primary" @click="showCreateDialog = true">
          <el-icon><Plus /></el-icon>
          新建渠道
        </el-button>
        <el-button @click="refreshChannels">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </el-card>

    <!-- 渠道类型列表 -->
    <div class="channel-types-section">
      <h3>支付渠道类型</h3>
      <el-row :gutter="20" class="channel-types-grid">
        <el-col 
          v-for="channelType in channelTypes" 
          :key="channelType.type"
          :xs="24" :sm="12" :md="8" :lg="6"
          class="channel-type-col"
        >
          <el-card 
            class="channel-type-card"
            shadow="hover"
            @click="showChannelsByType(channelType.type)"
          >
            <div class="channel-type-content">
              <div class="channel-type-icon">
                <el-icon :size="32">
                  <Money v-if="channelType.type === 'alipay' || channelType.type === 'alipay_f2f'" />
                  <Wallet v-else-if="channelType.type === 'wechat'" />
                  <CreditCard v-else />
                </el-icon>
              </div>
              <h4>{{ channelType.name }}</h4>
              <p>{{ channelType.description }}</p>
              <div class="channel-type-stats">
                <el-tag size="small" type="warning" effect="plain">
                  {{ getChannelCountByType(channelType.type) }} 个配置
                </el-tag>
                <el-tag
                  v-for="method in channelType.supportedMethods"
                  :key="method"
                  size="small"
                  type="success"
                  effect="plain"
                >
                  {{ getPaymentMethodName(method) }}
                </el-tag>
              </div>
            </div>
            <div class="channel-type-actions">
              <el-button 
                type="primary" 
                size="small"
                @click.stop="createChannel(channelType.type)"
              >
                新建配置
              </el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 渠道配置列表 -->
    <div v-if="selectedChannelType" class="channels-section">
      <div class="section-header">
        <h3>{{ getChannelTypeName(selectedChannelType) }} - 配置列表</h3>
        <el-button @click="selectedChannelType = null">返回</el-button>
      </div>
      
      <el-table :data="filteredChannels" stripe>
        <el-table-column prop="channel_name" label="配置名称" />
        <el-table-column prop="remark" label="备注" />
        <el-table-column label="支持支付方式">
          <template #default="{ row }">
            <el-tag
              v-for="method in row.supported_methods"
              :key="method"
              size="small"
              type="success"
              effect="plain"
              style="margin-right: 4px;"
            >
              {{ getPaymentMethodName(method) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-switch 
              v-model="row.is_enabled"
              @change="toggleChannelStatus(row)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="editChannel(row)">编辑</el-button>
            <el-button
              size="small"
              type="danger"
              @click="deleteChannel(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 创建/编辑渠道对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      :title="editingChannel ? '编辑渠道配置' : '新建渠道配置'"
      width="900px"
      :close-on-click-modal="false"
    >
      <el-form :model="channelForm" :rules="channelRules" ref="channelFormRef" label-width="120px" class="channel-config-form">
        <el-form-item label="渠道类型" prop="channel_type">
          <el-select 
            v-model="channelForm.channel_type" 
            placeholder="请选择渠道类型"
            @change="onChannelTypeChange"
            :disabled="!!editingChannel"
          >
            <el-option 
              v-for="type in channelTypes" 
              :key="type.type"
              :label="type.name"
              :value="type.type"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="配置名称" prop="channel_name">
          <el-input v-model="channelForm.channel_name" placeholder="请输入配置名称" />
        </el-form-item>
        
        <el-form-item label="支持支付方式" prop="supported_methods">
          <el-checkbox-group v-model="channelForm.supported_methods">
            <el-checkbox
              v-for="method in availableMethods"
              :key="method.value"
              :label="method.value"
              :disabled="!method.available"
            >
              {{ method.label }}
            </el-checkbox>
          </el-checkbox-group>
        </el-form-item>

        <!-- 动态配置字段 -->
        <div v-if="currentTemplate">
          <el-divider content-position="left">
            <h4>{{ currentTemplate.channel_name }} - 配置参数</h4>
          </el-divider>

          <!-- 必填字段 -->
          <div v-if="currentTemplate.required_fields && currentTemplate.required_fields.length > 0">
            <div class="section-title required-section">
              <span class="section-label">必填参数</span>
            </div>
            <el-form-item
              v-for="field in currentTemplate.required_fields"
              :key="field"
              :label="currentTemplate.field_descriptions[field]"
              :prop="`config_data.${field}`"
              :rules="[{ required: true, message: `请输入${currentTemplate.field_descriptions[field]}` }]"
            >
              <el-input
                v-model="channelForm.config_data[field]"
                :placeholder="`请输入${currentTemplate.field_descriptions[field]}`"
                :type="isLargeTextField(field) ? 'textarea' : 'text'"
                :rows="isLargeTextField(field) ? 4 : undefined"
                :resize="isLargeTextField(field) ? 'vertical' : undefined"
              />
              <div class="field-tip" v-if="getFieldTip(field)">
                <small>{{ getFieldTip(field) }}</small>
              </div>
            </el-form-item>
          </div>

          <!-- 可选字段 -->
          <div v-if="currentTemplate.optional_fields && currentTemplate.optional_fields.length > 0">
            <div class="section-title optional-section">
              <span class="section-label">可选参数</span>
            </div>
            <el-form-item
              v-for="field in currentTemplate.optional_fields"
              :key="field"
              :label="currentTemplate.field_descriptions[field]"
            >
              <el-input
                v-model="channelForm.config_data[field]"
                :placeholder="getFieldPlaceholder(field, currentTemplate)"
                :type="isLargeTextField(field) ? 'textarea' : 'text'"
                :rows="isLargeTextField(field) ? 4 : undefined"
                :resize="isLargeTextField(field) ? 'vertical' : undefined"
              />
              <div class="field-tip" v-if="getFieldTip(field)">
                <small>{{ getFieldTip(field) }}</small>
              </div>
            </el-form-item>
          </div>
        </div>

        <el-form-item label="备注说明">
          <el-input
            v-model="channelForm.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入备注说明"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="cancelEdit">取消</el-button>
        <el-button type="primary" @click="saveChannel" :loading="saving">
          {{ editingChannel ? '更新' : '创建' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Refresh, Money, Wallet, CreditCard } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'

// 支付渠道API
import {
  getPaymentChannels,
  createPaymentChannel,
  updatePaymentChannel,
  deletePaymentChannel,
  togglePaymentChannel,
  getChannelTemplates,
  testPaymentChannel
} from '@/api/payment-channels'

const router = useRouter()

// 响应式数据
const channels = ref([])
const channelTemplates = ref({})
const loading = ref(false)
const saving = ref(false)
const selectedChannelType = ref(null)

// 对话框状态
const showCreateDialog = ref(false)

// 编辑状态
const editingChannel = ref(null)

// 表单引用
const channelFormRef = ref(null)

// 支付渠道类型定义
const channelTypes = ref([
  {
    type: 'alipay',
    name: '支付宝',
    description: '支付宝官方接口',
    supportedMethods: ['alipay']
  },
  {
    type: 'alipay_f2f',
    name: '支付宝当面付',
    description: '支付宝扫码支付',
    supportedMethods: ['alipay']
  },
  {
    type: 'wechat',
    name: '微信支付',
    description: '微信官方接口',
    supportedMethods: ['wechat']
  },
  {
    type: 'codepay',
    name: '码支付',
    description: '第三方聚合支付',
    supportedMethods: ['alipay', 'wechat', 'qq']
  },
  {
    type: 'epay',
    name: '易支付',
    description: '第三方聚合支付',
    supportedMethods: ['alipay', 'wechat', 'qq']
  }
])

// 表单数据
const channelForm = reactive({
  channel_type: '',
  channel_name: '',
  supported_methods: [],
  config_data: {},
  remark: ''
})

// 表单验证规则
const channelRules = {
  channel_type: [
    { required: true, message: '请选择渠道类型', trigger: 'change' }
  ],
  channel_name: [
    { required: true, message: '请输入配置名称', trigger: 'blur' },
    { min: 1, max: 100, message: '配置名称长度在 1 到 100 个字符', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        // 检查是否与现有渠道重名（排除正在编辑的渠道）
        const existingChannel = channels.value.find(channel =>
          channel.channel_name === value &&
          (!editingChannel.value || channel.id !== editingChannel.value.id)
        )
        if (existingChannel) {
          callback(new Error('渠道名称已存在，请使用不同的名称'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ],
  supported_methods: [
    { required: true, type: 'array', min: 1, message: '请至少选择一种支付方式', trigger: 'change' }
  ]
}

// 计算属性
const filteredChannels = computed(() => {
  if (!selectedChannelType.value) return []
  return channels.value.filter(channel => channel.channel_type === selectedChannelType.value)
})

const currentTemplate = computed(() => {
  if (!channelForm.channel_type) return null
  return channelTemplates.value[channelForm.channel_type] || null
})

const availableMethods = computed(() => {
  if (!channelForm.channel_type) return []
  const channelType = channelTypes.value.find(t => t.type === channelForm.channel_type)
  if (!channelType) return []

  return [
    { value: 'alipay', label: '支付宝支付', available: channelType.supportedMethods.includes('alipay') },
    { value: 'wechat', label: '微信支付', available: channelType.supportedMethods.includes('wechat') },
    { value: 'qq', label: 'QQ支付', available: channelType.supportedMethods.includes('qq') }
  ]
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
  const channel = channelTypes.value.find(c => c.type === type)
  return channel ? channel.name : type
}

// 获取指定类型的渠道数量
const getChannelCountByType = (type: string) => {
  return channels.value.filter(channel => channel.channel_type === type).length
}

// 获取字段提示信息
const getFieldTip = (field: string) => {
  const tips: Record<string, string> = {
    app_id: '从支付宝/微信开发者平台获取，码支付为商户ID',
    private_key: '应用私钥，完整的RSA私钥字符串，包含BEGIN和END标记',
    alipay_public_key: '支付宝公钥，完整的RSA公钥字符串，用于验签',
    mch_id: '商户号，从支付平台获取',
    api_key: '商户密钥，完整的密钥字符串，用于签名验证',
    gateway_url: '默认使用官方网关地址',
    notify_url: '支付成功后的异步通知地址',
    return_url: '支付完成后的页面跳转地址',
    api_url: '第三方支付平台的API地址',
    app_secret: '应用密钥，完整的密钥字符串，请妥善保管，码支付为商户秘钥',
    partner_id: '合作伙伴ID',
    partner_key: '合作伙伴密钥，完整的密钥字符串'
  }
  return tips[field] || ''
}

// 获取字段占位符
const getFieldPlaceholder = (field: string, template: any) => {
  const description = template.field_descriptions[field]
  const defaultValue = template.default_values?.[field]

  if (defaultValue) {
    return `${description}（默认：${defaultValue}）`
  }
  return `请输入${description}（可选）`
}

// 判断是否为大文本字段
const isLargeTextField = (field: string) => {
  const largeTextFields = ['private_key', 'alipay_public_key', 'api_key', 'app_secret', 'partner_key']
  return largeTextFields.includes(field)
}

// 重置表单
const resetChannelForm = () => {
  channelForm.channel_type = ''
  channelForm.channel_name = ''
  channelForm.supported_methods = []
  channelForm.config_data = {}
  channelForm.remark = ''
  editingChannel.value = null
}

// 取消编辑
const cancelEdit = () => {
  showCreateDialog.value = false
  resetChannelForm()
  // 清除表单验证
  if (channelFormRef.value) {
    channelFormRef.value.clearValidate()
  }
}

// 加载渠道列表
const loadChannels = async () => {
  try {
    loading.value = true
    const response = await getPaymentChannels()
    // 后端直接返回 PaymentChannelListResponse，不是包装在 data 中
    channels.value = response.channels || []
  } catch (error) {
    console.error('加载支付渠道失败:', error)
    ElMessage.error('加载支付渠道失败')
    // 如果API调用失败，使用空数组
    channels.value = []
  } finally {
    loading.value = false
  }
}

// 刷新渠道列表
const refreshChannels = async () => {
  ElMessage.info('正在刷新渠道列表...')
  await loadChannels()
  ElMessage.success('渠道列表已刷新')
}

// 加载渠道模板
const loadChannelTemplates = async () => {
  try {
    const response = await getChannelTemplates()
    channelTemplates.value = response.data || {}
  } catch (error) {
    console.error('加载渠道模板失败:', error)
    // 如果API调用失败，使用默认模板
    channelTemplates.value = {
      alipay: {
        channel_name: '支付宝官方',
        supported_methods: ['alipay'],
        required_fields: ['app_id', 'private_key', 'alipay_public_key'],
        optional_fields: ['gateway_url', 'notify_url', 'return_url'],
        field_descriptions: {
          app_id: '支付宝应用ID',
          private_key: '应用私钥',
          alipay_public_key: '支付宝公钥',
          gateway_url: '支付宝网关地址',
          notify_url: '异步通知地址',
          return_url: '同步返回地址'
        },
        default_values: {
          gateway_url: 'https://openapi.alipay.com/gateway.do',
          notify_url: 'http://localhost:8043/api/v1/payment/notify/alipay',
          return_url: 'http://localhost:3023/packages'
        }
      },
      alipay_f2f: {
        channel_name: '支付宝当面付',
        supported_methods: ['alipay'],
        required_fields: ['app_id', 'private_key', 'alipay_public_key'],
        optional_fields: ['gateway_url', 'notify_url'],
        field_descriptions: {
          app_id: '支付宝应用ID',
          private_key: '应用私钥',
          alipay_public_key: '支付宝公钥',
          gateway_url: '支付宝网关地址',
          notify_url: '异步通知地址'
        },
        default_values: {
          gateway_url: 'https://openapi.alipay.com/gateway.do',
          notify_url: 'http://localhost:8043/api/v1/payment/notify/alipay'
        }
      },
      wechat: {
        channel_name: '微信支付官方',
        supported_methods: ['wechat'],
        required_fields: ['app_id', 'mch_id', 'api_key'],
        optional_fields: ['notify_url'],
        field_descriptions: {
          app_id: '微信应用ID',
          mch_id: '商户号',
          api_key: '商户密钥',
          notify_url: '异步通知地址'
        },
        default_values: {
          notify_url: 'http://localhost:8043/api/v1/payment/notify/wechat'
        }
      },
      codepay: {
        channel_name: '码支付平台',
        supported_methods: ['alipay', 'wechat', 'qq'],
        required_fields: ['api_url', 'app_id', 'app_secret'],
        optional_fields: ['notify_url'],
        field_descriptions: {
          api_url: '码支付API地址',
          app_id: '商户ID',
          app_secret: '商户秘钥',
          notify_url: '异步通知地址'
        },
        default_values: {
          notify_url: 'http://localhost:8043/api/v1/payment/notify/codepay'
        }
      },
      epay: {
        channel_name: '易支付平台',
        supported_methods: ['alipay', 'wechat', 'qq'],
        required_fields: ['api_url', 'partner_id', 'partner_key'],
        optional_fields: ['notify_url'],
        field_descriptions: {
          api_url: '易支付API地址',
          partner_id: '商户ID',
          partner_key: '商户密钥',
          notify_url: '异步通知地址'
        },
        default_values: {
          notify_url: 'http://localhost:8043/api/v1/payment/notify/epay'
        }
      }
    }
  }
}

// 显示指定类型的渠道
const showChannelsByType = (type: string) => {
  selectedChannelType.value = type
}

// 创建渠道
const createChannel = async (type: string) => {
  // 先重新加载渠道数据，确保数据是最新的
  await loadChannels()

  editingChannel.value = null
  channelForm.channel_type = type
  channelForm.channel_name = ''
  channelForm.supported_methods = []
  channelForm.config_data = {}
  channelForm.remark = ''

  // 设置默认支持的支付方式和配置
  const channelType = channelTypes.value.find(t => t.type === type)
  const template = channelTemplates.value[type]

  if (channelType && template) {
    channelForm.supported_methods = [...channelType.supportedMethods]

    // 生成唯一的渠道名称
    let baseName = channelType.name
    let channelName = baseName
    let counter = 1

    // 检查名称是否已存在，如果存在则添加数字后缀
    while (channels.value.some(channel => channel.channel_name === channelName)) {
      counter++
      channelName = `${baseName}-${counter}`
    }

    channelForm.channel_name = channelName

    // 初始化配置数据，包含默认值
    const configData = {}

    // 设置必填字段为空
    template.required_fields.forEach(field => {
      configData[field] = ''
    })

    // 设置可选字段，如果有默认值则使用默认值
    template.optional_fields.forEach(field => {
      configData[field] = template.default_values?.[field] || ''
    })

    channelForm.config_data = configData
  }

  showCreateDialog.value = true
}

// 编辑渠道
const editChannel = (channel: any) => {
  editingChannel.value = channel
  channelForm.channel_type = channel.channel_type
  channelForm.channel_name = channel.channel_name
  channelForm.supported_methods = [...channel.supported_methods]
  channelForm.config_data = { ...channel.config_data } || {}
  channelForm.remark = channel.remark || ''

  // 确保配置数据完整性，补充缺失字段并设置默认值
  const template = channelTemplates.value[channel.channel_type]
  if (template) {
    // 补充缺失的必填字段
    template.required_fields.forEach(field => {
      if (!(field in channelForm.config_data)) {
        channelForm.config_data[field] = ''
      }
    })
    // 补充缺失的可选字段，使用默认值
    template.optional_fields.forEach(field => {
      if (!(field in channelForm.config_data)) {
        channelForm.config_data[field] = template.default_values?.[field] || ''
      }
    })
  }

  showCreateDialog.value = true
}

// 渠道类型变化
const onChannelTypeChange = () => {
  const channelType = channelTypes.value.find(t => t.type === channelForm.channel_type)
  const template = channelTemplates.value[channelForm.channel_type]

  if (channelType && template) {
    channelForm.supported_methods = [...channelType.supportedMethods]
    channelForm.channel_name = channelType.name

    // 初始化配置数据
    const configData = {}

    // 设置必填字段为空
    template.required_fields.forEach(field => {
      configData[field] = ''
    })

    // 设置可选字段，如果有默认值则使用默认值
    template.optional_fields.forEach(field => {
      configData[field] = template.default_values?.[field] || ''
    })

    channelForm.config_data = configData
  }
}

// 保存渠道
const saveChannel = async () => {
  // 表单验证
  if (!channelFormRef.value) return

  try {
    await channelFormRef.value.validate()
    saving.value = true

    const channelData = {
      channel_name: channelForm.channel_name,
      channel_type: channelForm.channel_type,
      supported_methods: channelForm.supported_methods,
      config_data: channelForm.config_data,
      remark: channelForm.remark,
      is_enabled: true,
      sort_order: channels.value.length + 1
    }

    if (editingChannel.value) {
      // 更新现有渠道
      await updatePaymentChannel(editingChannel.value.id, channelData)
      ElMessage.success('渠道更新成功')
    } else {
      // 创建新渠道
      await createPaymentChannel(channelData)
      ElMessage.success('渠道创建成功')
    }

    showCreateDialog.value = false
    // 重置表单
    resetChannelForm()
    // 重新加载列表
    loadChannels()
  } catch (error) {
    console.error('保存渠道失败:', error)

    // 处理特定错误
    if (error.response?.data?.detail?.includes('渠道名称已存在')) {
      ElMessage.error('渠道名称已存在，请使用不同的名称')
    } else if (error.response?.status === 400 && error.response?.data?.detail) {
      ElMessage.error(error.response.data.detail)
    } else if (error.response?.data?.detail) {
      ElMessage.error(`保存失败: ${error.response.data.detail}`)
    } else {
      ElMessage.error('保存渠道失败')
    }
  } finally {
    saving.value = false
  }
}

// 切换渠道状态
const toggleChannelStatus = async (channel: any) => {
  try {
    await togglePaymentChannel(channel.id)
    const status = channel.is_enabled ? '启用' : '禁用'
    ElMessage.success(`渠道已${status}`)
    // 重新加载列表以获取最新状态
    loadChannels()
  } catch (error) {
    console.error('切换渠道状态失败:', error)
    ElMessage.error('切换渠道状态失败')
    // 恢复状态
    channel.is_enabled = !channel.is_enabled
  }
}

// 删除渠道
const deleteChannel = async (channel: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除渠道 "${channel.channel_name}" 吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await deletePaymentChannel(channel.id)
    ElMessage.success('渠道删除成功')
    // 重新加载列表
    loadChannels()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除渠道失败:', error)
      ElMessage.error('删除渠道失败')
    }
  }
}



// 初始化
onMounted(() => {
  loadChannels()
  loadChannelTemplates()
})
</script>

<style scoped>
.payment-channels-page {
  padding: 20px;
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

/* 渠道类型网格 */
.channel-types-section {
  margin-bottom: 30px;
}

.channel-types-section h3 {
  margin: 0 0 16px 0;
  color: var(--el-text-color-primary);
}

.channel-types-grid {
  margin-top: 16px;
}

.channel-type-col {
  margin-bottom: 20px;
}

.channel-type-card {
  height: 100%;
  cursor: pointer;
  transition: all 0.3s ease;
}

.channel-type-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.channel-type-content {
  text-align: center;
  padding: 20px 16px 16px;
}

.channel-type-icon {
  margin-bottom: 12px;
  color: var(--el-color-primary);
}

.channel-type-content h4 {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: var(--el-text-color-primary);
}

.channel-type-content p {
  margin: 0 0 16px 0;
  font-size: 14px;
  color: var(--el-text-color-regular);
}

.channel-type-stats {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  justify-content: center;
  margin-bottom: 16px;
}

.channel-type-stats .el-tag {
  font-weight: 500;
}

.channel-type-stats .el-tag--success {
  background-color: var(--el-color-success-light-9);
  border-color: var(--el-color-success-light-7);
  color: var(--el-color-success-dark-2);
}

.channel-type-stats .el-tag--warning {
  background-color: var(--el-color-warning-light-9);
  border-color: var(--el-color-warning-light-7);
  color: var(--el-color-warning-dark-2);
}

.channel-type-actions {
  padding: 0 16px 16px;
}

.channel-type-actions .el-button {
  width: 100%;
}

/* 渠道配置列表 */
.channels-section {
  margin-top: 30px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.section-header h3 {
  margin: 0;
  color: var(--el-text-color-primary);
}

/* 表格中的标签样式 */
.el-table .el-tag {
  font-weight: 500;
}

.el-table .el-tag--success.is-plain {
  background-color: var(--el-color-success-light-9);
  border-color: var(--el-color-success-light-5);
  color: var(--el-color-success-dark-2);
}

/* 配置表单样式 */
.field-tip {
  margin-top: 4px;
  color: var(--el-text-color-regular);
  font-size: 12px;
}

.field-tip small {
  color: var(--el-text-color-secondary);
  background: var(--el-bg-color-page);
  padding: 2px 6px;
  border-radius: 4px;
  border-left: 3px solid var(--el-color-primary);
}

/* 大文本字段样式 */
.el-textarea__inner {
  font-family: 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.4;
}

/* 表单项间距 */
.el-form-item {
  margin-bottom: 20px;
}

.el-form-item__label {
  font-weight: 500;
}

/* 配置参数分组标题 */
.section-title {
  margin: 20px 0 12px 0;
  padding: 8px 12px;
  border-radius: 6px;
  background: var(--el-bg-color-page);
  border-left: 4px solid;
}

.section-title.required-section {
  border-left-color: var(--el-color-danger);
  background: var(--el-color-danger-light-9);
}

.section-title.optional-section {
  border-left-color: var(--el-color-primary);
  background: var(--el-color-primary-light-9);
}

.section-label {
  font-size: 14px;
  font-weight: 600;
  color: var(--el-text-color-primary);
  display: inline-block;
  line-height: 1.4;
}

/* 对话框样式优化 */
.channel-config-form {
  margin-top: 0;
}

.channel-config-form .el-form-item:first-child {
  margin-top: 0;
}

/* 确保标题不被遮挡 */
.channel-config-form .section-title:first-child {
  margin-top: 0;
}

/* 表单样式优化 */
.channel-config-form {
  padding: 0;
}

.channel-config-form .el-form-item {
  margin-bottom: 18px;
}

.channel-config-form .el-form-item__label {
  padding-bottom: 6px;
  font-weight: 500;
  color: var(--el-text-color-primary);
}

/* 分组之间的间距 */
.channel-config-form .section-title + .el-form-item {
  margin-top: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .payment-channels-page {
    padding: 12px;
  }

  .channel-type-content {
    padding: 16px 12px 12px;
  }

  .channel-type-stats {
    flex-direction: column;
    align-items: center;
  }
}
</style>
