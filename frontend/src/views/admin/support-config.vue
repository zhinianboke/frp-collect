<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">售后服务</h1>
      <p class="page-description">配置客服联系方式和服务信息</p>
    </div>

    <!-- 联系方式配置 -->
    <div class="config-section">
      <h2 class="section-title">联系方式配置</h2>
      
      <el-row :gutter="20">
        <el-col :span="12">
          <el-card>
            <template #header>
              <span>QQ客服</span>
            </template>
            <el-form label-width="100px">
              <el-form-item label="启用状态">
                <el-switch v-model="contactConfig.qq_service.enabled" />
              </el-form-item>
              <el-form-item label="QQ号码">
                <el-input
                  v-model="contactConfig.qq_service.qq_number"
                  placeholder="请输入QQ号码"
                />
              </el-form-item>
              <el-form-item label="服务时间">
                <el-input
                  v-model="contactConfig.qq_service.service_time"
                  placeholder="例如：9:00-22:00"
                />
              </el-form-item>
            </el-form>
          </el-card>
        </el-col>

        <el-col :span="12">
          <el-card>
            <template #header>
              <span>微信客服</span>
            </template>
            <el-form label-width="100px">
              <el-form-item label="启用状态">
                <el-switch v-model="contactConfig.wechat_service.enabled" />
              </el-form-item>
              <el-form-item label="微信号">
                <el-input
                  v-model="contactConfig.wechat_service.wechat_id"
                  placeholder="请输入微信号"
                />
              </el-form-item>
              <el-form-item label="服务时间">
                <el-input
                  v-model="contactConfig.wechat_service.service_time"
                  placeholder="例如：9:00-22:00"
                />
              </el-form-item>
            </el-form>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 服务条款配置 -->
    <div class="config-section">
      <h2 class="section-title">服务条款</h2>
      
      <el-card>
        <el-form label-width="120px">
          <el-form-item label="服务协议">
            <el-input
              v-model="serviceConfig.terms_of_service"
              type="textarea"
              :rows="8"
              placeholder="请输入服务协议内容"
            />
          </el-form-item>
          

          <el-form-item label="退款政策">
            <el-input
              v-model="serviceConfig.refund_policy"
              type="textarea"
              :rows="6"
              placeholder="请输入退款政策内容"
            />
          </el-form-item>
          
          <el-form-item label="使用须知">
            <el-input
              v-model="serviceConfig.usage_notice"
              type="textarea"
              :rows="6"
              placeholder="请输入使用须知内容"
            />
          </el-form-item>
        </el-form>
      </el-card>
    </div>

    <!-- 公告配置 -->
    <div class="config-section">
      <h2 class="section-title">公告配置</h2>
      
      <el-card>
        <el-form label-width="120px">
          <el-form-item label="启用公告">
            <el-switch v-model="noticeConfig.enabled" />
          </el-form-item>
          
          <el-form-item label="公告标题">
            <el-input
              v-model="noticeConfig.title"
              placeholder="请输入公告标题"
            />
          </el-form-item>
          
          <el-form-item label="公告内容">
            <el-input
              v-model="noticeConfig.content"
              type="textarea"
              :rows="6"
              placeholder="请输入公告内容"
            />
          </el-form-item>
          
          <el-form-item label="公告类型">
            <el-select v-model="noticeConfig.type" style="width: 200px">
              <el-option label="普通公告" value="info" />
              <el-option label="重要公告" value="warning" />
              <el-option label="紧急公告" value="error" />
            </el-select>
          </el-form-item>
          
          <el-form-item label="显示位置">
            <el-checkbox-group v-model="noticeConfig.positions">
              <el-checkbox label="首页顶部" value="home_top" />
              <el-checkbox label="用户中心" value="user_center" />
            </el-checkbox-group>
          </el-form-item>
        </el-form>
      </el-card>
    </div>

    <!-- 保存按钮 -->
    <div class="action-buttons">
      <el-button type="primary" size="large" @click="saveConfig" :loading="saving">
        保存配置
      </el-button>
      <el-button size="large" @click="resetConfig">
        重置配置
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { request } from '@/api/request'

// 响应式数据
const saving = ref(false)

// 联系方式配置
const contactConfig = reactive({
  qq_service: {
    enabled: false,
    qq_number: '',
    service_time: '9:00-22:00'
  },
  wechat_service: {
    enabled: false,
    wechat_id: '',
    service_time: '9:00-22:00'
  }
})

// 服务条款配置
const serviceConfig = reactive({
  terms_of_service: '',
  refund_policy: '',
  usage_notice: ''
})

// 公告配置
const noticeConfig = reactive({
  enabled: false,
  title: '',
  content: '',
  type: 'info',
  positions: []
})

// 加载配置
const loadConfig = async () => {
  try {
    const response = await request.get('/admin/support-config')

    // 修复：直接使用response而不是response.data
    const data = response.data || response

    if (data && data.qq_service && data.wechat_service) {
      // 更新联系方式配置
      contactConfig.qq_service.enabled = data.qq_service.enabled
      contactConfig.qq_service.qq_number = data.qq_service.qq_number
      contactConfig.qq_service.service_time = data.qq_service.service_time

      contactConfig.wechat_service.enabled = data.wechat_service.enabled
      contactConfig.wechat_service.wechat_id = data.wechat_service.wechat_id
      contactConfig.wechat_service.service_time = data.wechat_service.service_time

      // 更新服务条款配置
      if (data.service_terms) {
        serviceConfig.terms_of_service = data.service_terms.terms_of_service || ''
        serviceConfig.refund_policy = data.service_terms.refund_policy || ''
        serviceConfig.usage_notice = data.service_terms.usage_notice || ''
      }

      // 更新公告配置
      if (data.notice_config) {
        noticeConfig.enabled = data.notice_config.enabled || false
        noticeConfig.title = data.notice_config.title || ''
        noticeConfig.content = data.notice_config.content || ''
        noticeConfig.type = data.notice_config.type || 'info'
        noticeConfig.positions = data.notice_config.positions || []
      }

      console.log('配置更新后:', { contactConfig, serviceConfig, noticeConfig })
      ElMessage.success('配置加载成功')
    } else {
      console.error('数据格式不正确:', data)
      ElMessage.error('数据格式不正确')
    }
  } catch (error) {
    console.error('加载配置失败:', error)
    ElMessage.error('加载配置失败')
  }
}

// 保存配置
const saveConfig = async () => {
  try {
    saving.value = true

    // 组合所有配置数据
    const configData = {
      qq_service: contactConfig.qq_service,
      wechat_service: contactConfig.wechat_service,
      service_terms: serviceConfig,
      notice_config: noticeConfig
    }

    await request.post('/admin/support-config', configData)

    ElMessage.success('配置保存成功')
  } catch (error) {
    console.error('保存配置失败:', error)
    ElMessage.error('保存配置失败')
  } finally {
    saving.value = false
  }
}

// 重置配置
const resetConfig = () => {
  // 重置为默认值
  Object.assign(contactConfig, {
    qq_service: { enabled: false, qq_number: '', service_time: '9:00-22:00' },
    wechat_service: { enabled: false, wechat_id: '', service_time: '9:00-22:00' }
  })
  
  Object.assign(serviceConfig, {
    terms_of_service: '',
    refund_policy: '',
    usage_notice: ''
  })
  
  Object.assign(noticeConfig, {
    enabled: false,
    title: '',
    content: '',
    type: 'info',
    positions: []
  })
  
  ElMessage.success('配置已重置')
}

// 初始化
onMounted(() => {
  loadConfig()
})
</script>

<style scoped>
.config-section {
  margin-bottom: 30px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 20px;
  color: var(--el-text-color-primary);
}

.action-buttons {
  text-align: center;
  margin-top: 30px;
}

.action-buttons .el-button {
  margin: 0 10px;
}
</style>
