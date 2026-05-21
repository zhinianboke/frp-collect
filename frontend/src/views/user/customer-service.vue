<template>
  <div class="customer-service-container">
    <div class="service-header">
      <h1>客服服务</h1>
      <p class="service-desc">遇到问题？我们随时为您提供帮助</p>
    </div>

    <div class="service-content">
      <!-- 客服信息卡片 -->
      <div class="service-cards" v-if="hasAnyService">
        <!-- 微信客服 -->
        <div class="service-card wechat-card" v-if="contactConfig.wechat_service?.enabled && contactConfig.wechat_service?.wechat_id">
          <div class="card-header">
            <div class="service-icon wechat-icon">💬</div>
            <h3>微信客服</h3>
          </div>
          <div class="card-content">
            <div class="contact-info">
              <span class="contact-label">微信号：</span>
              <span class="contact-value">{{ contactConfig.wechat_service.wechat_id }}</span>
              <el-button
                size="small"
                type="success"
                @click="copyToClipboard(contactConfig.wechat_service.wechat_id, '微信号')"
                class="copy-btn"
              >
                复制
              </el-button>
            </div>
            <div class="service-tips">
              <p>• 工作时间：{{ contactConfig.wechat_service.service_time || '9:00 - 22:00' }}</p>
              <p>• 响应时间：通常在30分钟内回复</p>
              <p>• 支持图片、文字交流</p>
            </div>
          </div>
        </div>

        <!-- QQ客服 -->
        <div class="service-card qq-card" v-if="contactConfig.qq_service?.enabled && contactConfig.qq_service?.qq_number">
          <div class="card-header">
            <div class="service-icon qq-icon">🐧</div>
            <h3>QQ客服</h3>
          </div>
          <div class="card-content">
            <div class="contact-info">
              <span class="contact-label">QQ号：</span>
              <span class="contact-value">{{ contactConfig.qq_service.qq_number }}</span>
              <el-button
                size="small"
                type="primary"
                @click="copyToClipboard(contactConfig.qq_service.qq_number, 'QQ号')"
                class="copy-btn"
              >
                复制
              </el-button>
            </div>
            <div class="service-tips">
              <p>• 工作时间：{{ contactConfig.qq_service.service_time || '9:00 - 22:00' }}</p>
              <p>• 响应时间：通常在30分钟内回复</p>
              <p>• 支持图片、文字交流</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 无客服配置提示 -->
      <div class="no-service-tip" v-if="!hasAnyService">
        <div class="tip-icon">📞</div>
        <h3>暂无客服联系方式</h3>
        <p>管理员尚未配置客服联系方式，请稍后再试</p>
      </div>

      <!-- 联系说明 -->
      <div class="contact-guide">
        <h2>
          <el-icon><InfoFilled /></el-icon>
          联系客服前请准备
        </h2>
        <div class="guide-content">
          <div class="guide-item">
            <div class="guide-number">1</div>
            <div class="guide-text">
              <h4>详细描述问题</h4>
              <p>请尽量详细描述您遇到的问题，包括具体的错误信息</p>
            </div>
          </div>
          <div class="guide-item">
            <div class="guide-number">2</div>
            <div class="guide-text">
              <h4>提供相关信息</h4>
              <p>如：使用的操作系统、客户端版本、配置文件等</p>
            </div>
          </div>
          <div class="guide-item">
            <div class="guide-number">3</div>
            <div class="guide-text">
              <h4>截图或日志</h4>
              <p>如有可能，请提供相关的截图或错误日志</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 常见问题提示 -->
      <div class="faq-reminder">
        <h2>
          <el-icon><QuestionFilled /></el-icon>
          联系客服前建议
        </h2>
        <div class="reminder-content">
          <div class="reminder-card">
            <div class="reminder-icon">📖</div>
            <div class="reminder-text">
              <h4>查看使用教程</h4>
              <p>大部分问题都可以在使用教程中找到解决方案</p>
              <el-button type="text" @click="goToTutorial">前往教程</el-button>
            </div>
          </div>
          <div class="reminder-card">
            <div class="reminder-icon">⚠️</div>
            <div class="reminder-text">
              <h4>查看特别说明</h4>
              <p>连接问题请先查看特别说明中的故障排除方法</p>
              <el-button type="text" @click="goToSpecialNotes">查看说明</el-button>
            </div>
          </div>
        </div>
      </div>

      <!-- 服务承诺 -->
      <div class="service-promise">
        <h2>
          <el-icon><Medal /></el-icon>
          服务承诺
        </h2>
        <div class="promise-grid">
          <div class="promise-item">
            <div class="promise-icon">⏰</div>
            <h4>快速响应</h4>
            <p>工作时间内30分钟内回复</p>
          </div>
          <div class="promise-item">
            <div class="promise-icon">🎯</div>
            <h4>专业解答</h4>
            <p>技术问题专业详细解答</p>
          </div>
          <div class="promise-item">
            <div class="promise-icon">🔧</div>
            <h4>远程协助</h4>
            <p>必要时提供远程技术支持</p>
          </div>
          <div class="promise-item">
            <div class="promise-icon">💝</div>
            <h4>贴心服务</h4>
            <p>耐心细致的服务态度</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { InfoFilled, QuestionFilled, Medal } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import { ref, computed, onMounted } from 'vue'
import { request } from '@/api/request'

const router = useRouter()

// 页面标题
document.title = '客服服务 - FRP内网穿透'

// 联系方式配置
const contactConfig = ref({
  qq_service: {
    enabled: false,
    qq_number: '',
    service_time: ''
  },
  wechat_service: {
    enabled: false,
    wechat_id: '',
    service_time: ''
  }
})

// 是否有任何可用的客服服务
const hasAnyService = computed(() => {
  return (contactConfig.value.qq_service?.enabled && contactConfig.value.qq_service?.qq_number) ||
         (contactConfig.value.wechat_service?.enabled && contactConfig.value.wechat_service?.wechat_id)
})

// 获取客服配置
const fetchContactConfig = async () => {
  try {
    const response = await request.get('/support-config/public')

    // 修复：直接使用response而不是response.data
    const data = response.data || response

    if (data) {
      contactConfig.value = data
    }
  } catch (error) {
    // 获取客服配置失败
  }
}

// 页面加载时获取配置
onMounted(() => {
  fetchContactConfig()
})

// 复制到剪贴板
const copyToClipboard = async (text: string, type: string) => {
  try {
    await navigator.clipboard.writeText(text)
    ElMessage.success(`${type}已复制到剪贴板`)
  } catch (error) {
    ElMessage.error('复制失败，请手动复制')
  }
}

// 跳转到使用教程
const goToTutorial = () => {
  router.push('/tutorial/system-guide')
}

// 跳转到特别说明
const goToSpecialNotes = () => {
  router.push('/tutorial/special-notes')
}
</script>

<style scoped>
.customer-service-container {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
  background: var(--el-bg-color);
}

.service-header {
  text-align: center;
  margin-bottom: 40px;
  padding: 30px 0;
  background: linear-gradient(135deg, #e8f4fd 0%, #f0f9ff 100%);
  border-radius: 12px;
  border: 1px solid #b3d8ff;
}

.service-header h1 {
  font-size: 32px;
  color: #409eff;
  margin-bottom: 10px;
  font-weight: 600;
}

.service-desc {
  font-size: 16px;
  color: #606266;
  margin: 0;
}

.service-content {
  display: flex;
  flex-direction: column;
  gap: 40px;
}

.service-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 30px;
}

.service-card {
  background: #ffffff;
  border-radius: 16px;
  padding: 30px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  border: 1px solid #ebeef5;
  transition: transform 0.3s, box-shadow 0.3s;
}

.service-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
}

.wechat-card {
  border-left: 4px solid #07c160;
}

.qq-card {
  border-left: 4px solid #1296db;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 20px;
}

.service-icon {
  font-size: 40px;
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
}

.wechat-icon {
  background: linear-gradient(135deg, #07c160, #38d9a9);
}

.qq-icon {
  background: linear-gradient(135deg, #1296db, #40a9ff);
}

.card-header h3 {
  font-size: 24px;
  color: #303133;
  margin: 0;
  font-weight: 600;
}

.contact-info {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 20px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.contact-label {
  font-weight: 600;
  color: #303133;
  font-size: 16px;
}

.contact-value {
  font-family: 'Courier New', monospace;
  font-size: 18px;
  color: #409eff;
  font-weight: bold;
  flex: 1;
}

.copy-btn {
  margin-left: auto;
}

.service-tips {
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
}

.service-tips p {
  margin: 5px 0;
}

.contact-guide, .faq-reminder, .service-promise {
  background: #ffffff;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  border: 1px solid #ebeef5;
}

.contact-guide h2, .faq-reminder h2, .service-promise h2 {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 24px;
  color: #409eff;
  margin-bottom: 20px;
  font-weight: 600;
}

.guide-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.guide-item {
  display: flex;
  gap: 15px;
  align-items: flex-start;
}

.guide-number {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #409eff;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  flex-shrink: 0;
  margin-top: 5px;
}

.guide-text h4 {
  color: #303133;
  margin-bottom: 5px;
  font-weight: 600;
}

.guide-text p {
  color: #606266;
  margin: 0;
  line-height: 1.5;
}

.reminder-content {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
}

.reminder-card {
  display: flex;
  gap: 15px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.reminder-icon {
  font-size: 32px;
  flex-shrink: 0;
}

.reminder-text h4 {
  color: #303133;
  margin-bottom: 8px;
  font-weight: 600;
}

.reminder-text p {
  color: #606266;
  margin-bottom: 10px;
  font-size: 14px;
  line-height: 1.4;
}

.promise-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.promise-item {
  text-align: center;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
  border: 1px solid #e9ecef;
  transition: transform 0.2s;
}

.promise-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.promise-icon {
  font-size: 32px;
  margin-bottom: 10px;
}

.promise-item h4 {
  color: #303133;
  margin-bottom: 8px;
  font-weight: 600;
}

.promise-item p {
  color: #606266;
  margin: 0;
  font-size: 14px;
  line-height: 1.4;
}

.no-service-tip {
  text-align: center;
  padding: 60px 20px;
  background: #ffffff;
  border-radius: 12px;
  border: 1px solid #ebeef5;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.no-service-tip .tip-icon {
  font-size: 64px;
  margin-bottom: 20px;
  opacity: 0.6;
}

.no-service-tip h3 {
  color: #909399;
  margin-bottom: 10px;
  font-size: 20px;
  font-weight: 600;
}

.no-service-tip p {
  color: #c0c4cc;
  margin: 0;
  font-size: 14px;
}

@media (max-width: 768px) {
  .customer-service-container {
    padding: 15px;
  }
  
  .service-header h1 {
    font-size: 24px;
  }
  
  .service-cards {
    grid-template-columns: 1fr;
  }
  
  .service-card {
    padding: 20px;
  }
  
  .contact-info {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
  }
  
  .copy-btn {
    margin-left: 0;
    align-self: flex-start;
  }
  
  .reminder-content {
    grid-template-columns: 1fr;
  }
  
  .promise-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
