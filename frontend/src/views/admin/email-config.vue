<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">邮箱配置管理</h1>
      <p class="page-description">管理系统邮件发送配置，支持多个SMTP服务器配置</p>
    </div>

    <!-- 搜索筛选 -->
    <div class="search-container">
      <el-form :model="searchForm" inline>
        <el-form-item label="配置名称">
          <el-input 
            v-model="searchForm.config_name" 
            placeholder="请输入配置名称" 
            clearable 
            style="width: 200px" 
          />
        </el-form-item>
        <el-form-item label="SMTP服务器">
          <el-input 
            v-model="searchForm.smtp_host" 
            placeholder="请输入SMTP服务器" 
            clearable 
            style="width: 200px" 
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.is_active" placeholder="请选择状态" clearable style="width: 120px">
            <el-option label="启用" :value="true" />
            <el-option label="禁用" :value="false" />
          </el-select>
        </el-form-item>
        <el-form-item label="默认配置">
          <el-select v-model="searchForm.is_default" placeholder="请选择" clearable style="width: 120px">
            <el-option label="是" :value="true" />
            <el-option label="否" :value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetSearch">重置</el-button>
          <el-button type="success" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            添加配置
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 配置列表 -->
    <div class="table-container">
      <el-table 
        :data="configList" 
        v-loading="loading"
        stripe
        border
        style="width: 100%"
      >
        <el-table-column prop="config_name" label="配置名称" min-width="120">
          <template #default="{ row }">
            <span>{{ row.config_name || '未命名' }}</span>
            <el-tag v-if="row.is_default" type="success" size="small" style="margin-left: 8px">
              默认
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column prop="smtp_host" label="SMTP服务器" min-width="150" />
        
        <el-table-column prop="smtp_port" label="端口" width="80" />
        
        <el-table-column label="加密方式" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.smtp_use_tls" type="primary" size="small">TLS</el-tag>
            <el-tag v-else-if="row.smtp_use_ssl" type="warning" size="small">SSL</el-tag>
            <el-tag v-else type="info" size="small">无</el-tag>
          </template>
        </el-table-column>
        
        <el-table-column prop="smtp_user" label="用户名" min-width="150" />
        
        <el-table-column prop="from_name" label="发件人名称" min-width="120" />
        
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="测试状态" width="100">
          <template #default="{ row }">
            <el-tag 
              v-if="row.test_status" 
              :type="row.test_status === 'success' ? 'success' : 'danger'" 
              size="small"
            >
              {{ row.test_status === 'success' ? '成功' : '失败' }}
            </el-tag>
            <span v-else class="text-gray-400">未测试</span>
          </template>
        </el-table-column>
        
        <el-table-column prop="last_test_at" label="最后测试时间" width="160" />
        
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleEdit(row)">
              编辑
            </el-button>
            <el-button type="warning" size="small" @click="handleTest(row)">
              测试
            </el-button>
            <el-button 
              v-if="!row.is_default" 
              type="success" 
              size="small" 
              @click="handleSetDefault(row)"
            >
              设为默认
            </el-button>
            <el-button 
              v-if="!row.is_default" 
              type="danger" 
              size="small" 
              @click="handleDelete(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.page_size"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadConfigs"
          @current-change="loadConfigs"
        />
      </div>
    </div>

    <!-- 添加/编辑配置对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑邮箱配置' : '添加邮箱配置'"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="120px"
      >
        <el-form-item label="配置名称" prop="config_name">
          <el-input v-model="formData.config_name" placeholder="请输入配置名称" />
        </el-form-item>
        
        <el-form-item label="SMTP服务器" prop="smtp_host">
          <el-input v-model="formData.smtp_host" placeholder="如：smtp.gmail.com" />
        </el-form-item>
        
        <el-form-item label="SMTP端口" prop="smtp_port">
          <el-input-number 
            v-model="formData.smtp_port" 
            :min="1" 
            :max="65535" 
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="加密方式">
          <el-radio-group v-model="encryptionType">
            <el-radio value="tls">TLS (推荐)</el-radio>
            <el-radio value="ssl">SSL</el-radio>
            <el-radio value="none">无加密</el-radio>
          </el-radio-group>
        </el-form-item>
        
        <el-form-item label="用户名" prop="smtp_user">
          <el-input v-model="formData.smtp_user" placeholder="SMTP登录用户名" />
        </el-form-item>
        
        <el-form-item label="密码" prop="smtp_password">
          <el-input 
            v-model="formData.smtp_password" 
            type="password" 
            placeholder="SMTP登录密码"
            show-password
          />
        </el-form-item>
        
        <el-form-item label="发件人邮箱">
          <el-input 
            v-model="formData.from_email" 
            placeholder="留空则使用用户名作为发件人邮箱" 
          />
        </el-form-item>
        
        <el-form-item label="发件人名称" prop="from_name">
          <el-input v-model="formData.from_name" placeholder="邮件中显示的发件人名称" />
        </el-form-item>
        
        <el-form-item label="配置描述">
          <el-input 
            v-model="formData.description" 
            type="textarea" 
            :rows="3"
            placeholder="配置说明（可选）"
          />
        </el-form-item>
        
        <el-form-item>
          <el-checkbox v-model="formData.is_active">启用此配置</el-checkbox>
          <el-checkbox v-model="formData.is_default">设为默认配置</el-checkbox>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          {{ isEdit ? '更新' : '创建' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 测试邮件对话框 -->
    <el-dialog
      v-model="testDialogVisible"
      title="测试邮箱配置"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="testFormRef"
        :model="testFormData"
        :rules="testFormRules"
        label-width="100px"
      >
        <el-form-item label="测试邮箱" prop="test_email">
          <el-input v-model="testFormData.test_email" placeholder="请输入接收测试邮件的邮箱" />
        </el-form-item>
        
        <el-form-item label="邮件主题" prop="test_subject">
          <el-input v-model="testFormData.test_subject" />
        </el-form-item>
        
        <el-form-item label="邮件内容">
          <el-input 
            v-model="testFormData.test_content" 
            type="textarea" 
            :rows="4"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="testDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleTestSubmit" :loading="testing">
          发送测试邮件
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import {
  emailConfigApi,
  type EmailConfig,
  type EmailConfigCreateRequest,
  type EmailConfigUpdateRequest,
  type EmailTestRequest
} from '@/api/email-config'

// 响应式数据
const loading = ref(false)
const submitting = ref(false)
const testing = ref(false)
const dialogVisible = ref(false)
const testDialogVisible = ref(false)
const isEdit = ref(false)
const configList = ref<EmailConfig[]>([])
const currentConfig = ref<EmailConfig | null>(null)

// 搜索表单
const searchForm = reactive({
  config_name: '',
  smtp_host: '',
  is_active: undefined as boolean | undefined,
  is_default: undefined as boolean | undefined
})

// 分页
const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

// 表单数据
const formData = reactive<EmailConfigCreateRequest>({
  smtp_host: '',
  smtp_port: 587,
  smtp_use_tls: true,
  smtp_use_ssl: false,
  smtp_user: '',
  smtp_password: '',
  from_email: '',
  from_name: 'FRP代理服务',
  config_name: '',
  description: '',
  is_active: true,
  is_default: false
})

// 测试表单数据
const testFormData = reactive<EmailTestRequest>({
  test_email: '',
  test_subject: '邮箱配置测试',
  test_content: '这是一封测试邮件，用于验证邮箱配置是否正确。如果您收到此邮件，说明邮箱配置成功！'
})

// 加密方式
const encryptionType = ref('tls')

// 表单引用
const formRef = ref<FormInstance>()
const testFormRef = ref<FormInstance>()

// 表单验证规则
const formRules: FormRules = {
  config_name: [
    { required: true, message: '请输入配置名称', trigger: 'blur' }
  ],
  smtp_host: [
    { required: true, message: '请输入SMTP服务器地址', trigger: 'blur' }
  ],
  smtp_port: [
    { required: true, message: '请输入SMTP端口', trigger: 'blur' },
    { type: 'number', min: 1, max: 65535, message: '端口号必须在1-65535之间', trigger: 'blur' }
  ],
  smtp_user: [
    { required: true, message: '请输入SMTP用户名', trigger: 'blur' }
  ],
  smtp_password: [
    { required: true, message: '请输入SMTP密码', trigger: 'blur' }
  ],
  from_name: [
    { required: true, message: '请输入发件人名称', trigger: 'blur' }
  ]
}

// 测试表单验证规则
const testFormRules: FormRules = {
  test_email: [
    { required: true, message: '请输入测试邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  test_subject: [
    { required: true, message: '请输入邮件主题', trigger: 'blur' }
  ]
}

// 监听加密方式变化
const updateEncryption = () => {
  switch (encryptionType.value) {
    case 'tls':
      formData.smtp_use_tls = true
      formData.smtp_use_ssl = false
      if (formData.smtp_port === 465 || formData.smtp_port === 25) {
        formData.smtp_port = 587
      }
      break
    case 'ssl':
      formData.smtp_use_tls = false
      formData.smtp_use_ssl = true
      if (formData.smtp_port === 587 || formData.smtp_port === 25) {
        formData.smtp_port = 465
      }
      break
    case 'none':
      formData.smtp_use_tls = false
      formData.smtp_use_ssl = false
      if (formData.smtp_port === 587 || formData.smtp_port === 465) {
        formData.smtp_port = 25
      }
      break
  }
}

// 加载配置列表
const loadConfigs = async () => {
  try {
    loading.value = true
    const response = await emailConfigApi.getEmailConfigs({
      page: pagination.page,
      page_size: pagination.page_size,
      ...searchForm
    })

    configList.value = response.items
    pagination.total = response.total
  } catch (error) {
    console.error('加载邮箱配置失败:', error)
    ElMessage.error('加载邮箱配置失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  loadConfigs()
}

// 重置搜索
const resetSearch = () => {
  Object.assign(searchForm, {
    config_name: '',
    smtp_host: '',
    is_active: undefined,
    is_default: undefined
  })
  handleSearch()
}

// 添加配置
const handleAdd = () => {
  isEdit.value = false
  resetForm()
  dialogVisible.value = true
}

// 编辑配置
const handleEdit = async (config: EmailConfig) => {
  try {
    isEdit.value = true
    currentConfig.value = config

    // 获取完整配置信息（包含密码）
    const fullConfig = await emailConfigApi.getEmailConfig(config.id!)

    // 填充表单
    Object.assign(formData, {
      smtp_host: fullConfig.smtp_host,
      smtp_port: fullConfig.smtp_port,
      smtp_use_tls: fullConfig.smtp_use_tls,
      smtp_use_ssl: fullConfig.smtp_use_ssl,
      smtp_user: fullConfig.smtp_user,
      smtp_password: fullConfig.smtp_password,
      from_email: fullConfig.from_email || '',
      from_name: fullConfig.from_name,
      config_name: fullConfig.config_name || '',
      description: fullConfig.description || '',
      is_active: fullConfig.is_active,
      is_default: fullConfig.is_default
    })

    // 设置加密方式
    if (fullConfig.smtp_use_tls) {
      encryptionType.value = 'tls'
    } else if (fullConfig.smtp_use_ssl) {
      encryptionType.value = 'ssl'
    } else {
      encryptionType.value = 'none'
    }

    dialogVisible.value = true
  } catch (error) {
    console.error('获取配置详情失败:', error)
    ElMessage.error('获取配置详情失败')
  }
}

// 删除配置
const handleDelete = async (config: EmailConfig) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除邮箱配置"${config.config_name || config.smtp_host}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await emailConfigApi.deleteEmailConfig(config.id!)
    ElMessage.success('删除成功')
    loadConfigs()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除配置失败:', error)
      ElMessage.error('删除配置失败')
    }
  }
}

// 测试配置
const handleTest = (config: EmailConfig) => {
  currentConfig.value = config
  testFormData.test_email = ''
  testDialogVisible.value = true
}

// 设置默认配置
const handleSetDefault = async (config: EmailConfig) => {
  try {
    await emailConfigApi.setDefaultConfig({ config_id: config.id! })
    ElMessage.success('默认配置设置成功')
    loadConfigs()
  } catch (error) {
    console.error('设置默认配置失败:', error)
    ElMessage.error('设置默认配置失败')
  }
}

// 提交表单
const handleSubmit = async () => {
  if (!formRef.value) return

  try {
    await formRef.value.validate()
    submitting.value = true

    // 更新加密设置
    updateEncryption()

    if (isEdit.value && currentConfig.value) {
      // 更新配置
      await emailConfigApi.updateEmailConfig(currentConfig.value.id!, formData as EmailConfigUpdateRequest)
      ElMessage.success('更新成功')
    } else {
      // 创建配置
      await emailConfigApi.createEmailConfig(formData)
      ElMessage.success('创建成功')
    }

    dialogVisible.value = false
    loadConfigs()
  } catch (error) {
    console.error('保存配置失败:', error)
    ElMessage.error('保存配置失败')
  } finally {
    submitting.value = false
  }
}

// 提交测试
const handleTestSubmit = async () => {
  if (!testFormRef.value || !currentConfig.value) return

  try {
    await testFormRef.value.validate()
    testing.value = true

    const response = await emailConfigApi.testEmailConfig(currentConfig.value.id!, testFormData)

    if (response.success) {
      ElMessage.success('测试邮件发送成功！请检查邮箱')
    } else {
      ElMessage.error(`测试失败：${response.message}`)
    }

    testDialogVisible.value = false
    loadConfigs() // 刷新列表以更新测试状态
  } catch (error) {
    console.error('测试邮件发送失败:', error)
    ElMessage.error('测试邮件发送失败')
  } finally {
    testing.value = false
  }
}

// 重置表单
const resetForm = () => {
  Object.assign(formData, {
    smtp_host: '',
    smtp_port: 587,
    smtp_use_tls: true,
    smtp_use_ssl: false,
    smtp_user: '',
    smtp_password: '',
    from_email: '',
    from_name: 'FRP代理服务',
    config_name: '',
    description: '',
    is_active: true,
    is_default: false
  })
  encryptionType.value = 'tls'
  formRef.value?.clearValidate()
}

// 生命周期
onMounted(() => {
  loadConfigs()
})
</script>

<style scoped>
.page-container {
  padding: 24px;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px 0;
}

.page-description {
  color: #6b7280;
  margin: 0;
  font-size: 14px;
}

.search-container {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.table-container {
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.pagination-container {
  padding: 20px;
  display: flex;
  justify-content: flex-end;
  border-top: 1px solid #f3f4f6;
}

.text-gray-400 {
  color: #9ca3af;
}

:deep(.el-table) {
  border: none;
}

:deep(.el-table th) {
  background-color: #f9fafb;
  color: #374151;
  font-weight: 600;
}

:deep(.el-table td) {
  border-bottom: 1px solid #f3f4f6;
}

:deep(.el-table tr:hover > td) {
  background-color: #f9fafb;
}

:deep(.el-dialog__header) {
  padding: 20px 20px 10px;
  border-bottom: 1px solid #f3f4f6;
}

:deep(.el-dialog__body) {
  padding: 20px;
}

:deep(.el-dialog__footer) {
  padding: 10px 20px 20px;
  border-top: 1px solid #f3f4f6;
}

:deep(.el-form-item__label) {
  font-weight: 500;
  color: #374151;
}

:deep(.el-button + .el-button) {
  margin-left: 8px;
}

:deep(.el-tag + .el-tag) {
  margin-left: 4px;
}
</style>
