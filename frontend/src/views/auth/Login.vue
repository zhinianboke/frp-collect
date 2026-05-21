<template>
  <div class="login-container">
    <div class="login-background">
      <div class="background-overlay"></div>
    </div>
    
    <div class="login-content">
      <div class="login-card">
        <div class="login-header">
          <div class="logo">
            <el-icon class="logo-icon"><Monitor /></el-icon>
            <h1 class="logo-text">FRP代理服务管理系统</h1>
          </div>
          <p class="login-subtitle">欢迎登录，开始您的内网穿透之旅</p>
        </div>

        <el-tabs v-model="activeTab" class="login-tabs">
          <!-- 用户名密码登录 -->
          <el-tab-pane label="账号登录" name="password">
            <el-form
              ref="passwordFormRef"
              :model="passwordForm"
              :rules="passwordRules"
              class="login-form"
              @submit.prevent="handlePasswordLogin"
            >
              <el-form-item prop="username">
                <el-input
                  v-model="passwordForm.username"
                  placeholder="请输入用户名或邮箱"
                  size="large"
                  :prefix-icon="User"
                  clearable
                />
              </el-form-item>
              
              <el-form-item prop="password">
                <el-input
                  v-model="passwordForm.password"
                  type="password"
                  placeholder="请输入密码"
                  size="large"
                  :prefix-icon="Lock"
                  show-password
                  clearable
                  @keyup.enter="handlePasswordLogin"
                />
              </el-form-item>
              
              <el-form-item>
                <div class="form-options">
                  <el-checkbox v-model="passwordForm.remember">
                    记住我
                  </el-checkbox>
                  <el-link type="primary" @click="showForgotPassword">
                    忘记密码？
                  </el-link>
                </div>
              </el-form-item>
              
              <el-form-item>
                <el-button
                  type="primary"
                  size="large"
                  :loading="loading"
                  class="login-btn"
                  @click="handlePasswordLogin"
                >
                  登录
                </el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>

          <!-- 邮箱验证码登录 -->
          <el-tab-pane label="邮箱登录" name="email">
            <el-form
              ref="emailFormRef"
              :model="emailForm"
              :rules="emailRules"
              class="login-form"
              @submit.prevent="handleEmailLogin"
            >
              <el-form-item prop="email">
                <el-input
                  v-model="emailForm.email"
                  placeholder="请输入邮箱地址"
                  size="large"
                  :prefix-icon="Message"
                  clearable
                />
              </el-form-item>
              
              <el-form-item prop="captcha">
                <div class="captcha-row">
                  <el-input
                    v-model="emailForm.captcha"
                    placeholder="请输入图形验证码"
                    size="large"
                    clearable
                  />
                  <div class="captcha-image" @click="refreshCaptcha">
                    <img
                      v-if="captchaImage && !captchaLoading"
                      :src="captchaImage"
                      alt="验证码"
                      @error="handleCaptchaError"
                    />
                    <div v-else-if="captchaLoading" class="captcha-loading">
                      加载中...
                    </div>
                    <div v-else class="captcha-placeholder">
                      点击获取验证码
                    </div>
                  </div>
                </div>
              </el-form-item>
              
              <el-form-item prop="code">
                <div class="code-row">
                  <el-input
                    v-model="emailForm.code"
                    placeholder="请输入邮箱验证码"
                    size="large"
                    clearable
                    @keyup.enter="handleEmailLogin"
                  />
                  <el-button
                    :disabled="codeCountdown > 0"
                    @click="sendEmailCode"
                  >
                    {{ codeCountdown > 0 ? `${codeCountdown}s` : '发送验证码' }}
                  </el-button>
                </div>
              </el-form-item>
              
              <el-form-item>
                <el-button
                  type="primary"
                  size="large"
                  :loading="loading"
                  class="login-btn"
                  @click="handleEmailLogin"
                >
                  登录
                </el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>
        </el-tabs>

        <div class="login-footer">
          <p>还没有账号？<el-link type="primary" @click="showRegister">立即注册</el-link></p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElForm } from 'element-plus'
import { User, Lock, Message, Monitor } from '@element-plus/icons-vue'

import { useAuthStore } from '@/stores/auth'
import { authApi } from '@/api/auth'
import type { LoginForm, EmailLoginForm } from '@/types/auth'
import {
  handleInviteCodeFromUrl,
  buildUrlWithInviteCode
} from '@/utils/inviteCode'

const router = useRouter()
const authStore = useAuthStore()

// 响应式数据
const activeTab = ref('password')
const loading = ref(false)
const captchaImage = ref('')
const captchaId = ref('')
const codeCountdown = ref(0)
const captchaLoading = ref(false)

// 表单引用
const passwordFormRef = ref<InstanceType<typeof ElForm>>()
const emailFormRef = ref<InstanceType<typeof ElForm>>()

// 密码登录表单
const passwordForm = reactive<LoginForm>({
  username: '',
  password: '',
  remember: false
})

// 邮箱登录表单
const emailForm = reactive<EmailLoginForm>({
  email: '',
  code: '',
  captcha: ''
})

// 表单验证规则
const passwordRules = {
  username: [
    { required: true, message: '请输入用户名或邮箱', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ]
}

const emailRules = {
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  captcha: [
    { required: true, message: '请输入图形验证码', trigger: 'blur' }
  ],
  code: [
    { required: true, message: '请输入邮箱验证码', trigger: 'blur' },
    { len: 6, message: '验证码长度为6位', trigger: 'blur' }
  ]
}

// 方法
const handlePasswordLogin = async () => {
  if (!passwordFormRef.value) return

  try {
    // 表单验证
    try {
      await passwordFormRef.value.validate()
    } catch (validationError) {
      // 表单验证失败，不显示错误消息（Element Plus会自动显示字段错误）
      return
    }

    loading.value = true

    await authStore.login(passwordForm)
    ElMessage.success('登录成功')
    router.push('/dashboard')
  } catch (error: any) {
    console.error('密码登录失败:', error)
    // 显示具体的错误信息
    ElMessage({
      message: error.message || '网络错误，请重试',
      type: 'error',
      grouping: true
    })
  } finally {
    loading.value = false
  }
}

const handleEmailLogin = async () => {
  if (!emailFormRef.value) return

  try {
    // 表单验证
    try {
      await emailFormRef.value.validate()
    } catch (validationError) {
      // 表单验证失败，不显示错误消息（Element Plus会自动显示字段错误）
      return
    }

    loading.value = true

    await authStore.emailLogin(emailForm)
    ElMessage.success('登录成功')
    router.push('/dashboard')
  } catch (error: any) {
    console.error('邮箱登录失败:', error)
    // 显示具体的错误信息
    ElMessage({
      message: error.message || '网络错误，请重试',
      type: 'error',
      grouping: true
    })
  } finally {
    loading.value = false
  }
}

const refreshCaptcha = async () => {
  if (captchaLoading.value) return // 防止重复请求

  try {
    captchaLoading.value = true
    const response = await authApi.getCaptcha()
    if (response && response.captcha_image && response.captcha_id) {
      captchaImage.value = response.captcha_image
      captchaId.value = response.captcha_id
    } else {
      throw new Error('验证码数据格式错误')
    }
  } catch (error) {
    console.error('获取验证码失败:', error)
    // 只在用户主动刷新时显示错误消息，避免页面初始化时的干扰
    if (captchaImage.value) {
      ElMessage.error('获取验证码失败，请稍后重试')
    }
  } finally {
    captchaLoading.value = false
  }
}

const handleCaptchaError = () => {
  console.error('验证码图片加载失败')
  // 只在图片已经设置但加载失败时显示警告
  if (captchaImage.value) {
    ElMessage.warning('验证码图片加载失败，请点击刷新')
    // 自动尝试重新获取验证码
    setTimeout(() => {
      refreshCaptcha()
    }, 1000)
  }
}

const sendEmailCode = async () => {
  if (!emailForm.email) {
    ElMessage.warning('请先输入邮箱地址')
    return
  }
  
  if (!emailForm.captcha) {
    ElMessage.warning('请先输入图形验证码')
    return
  }
  
  try {
    const response = await authApi.sendEmailCode({
      email: emailForm.email,
      captcha_id: captchaId.value,
      captcha: emailForm.captcha,
      purpose: "login"
    })

    // 检查响应结果
    if (response.success === false) {
      ElMessage({
        message: response.message,
        type: 'error',
        grouping: true
      })
      refreshCaptcha() // 刷新图形验证码
      return
    }

    ElMessage.success('验证码发送成功')

    // 开始倒计时
    codeCountdown.value = 60
    const timer = setInterval(() => {
      codeCountdown.value--
      if (codeCountdown.value <= 0) {
        clearInterval(timer)
      }
    }, 1000)
  } catch (error: any) {
    console.error('发送验证码网络请求失败:', error)
    ElMessage({
      message: '网络错误，请重试',
      type: 'error',
      grouping: true
    })
    refreshCaptcha() // 刷新图形验证码
  }
}

const showForgotPassword = () => {
  ElMessage.info('请联系管理员重置密码')
}

const showRegister = () => {
  const registerUrl = buildUrlWithInviteCode('/register')
  router.push(registerUrl)
}

// 生命周期
onMounted(async () => {
  // 处理URL中的邀请码
  handleInviteCodeFromUrl()

  // 延迟加载验证码，确保页面完全加载
  await nextTick()
  setTimeout(() => {
    refreshCaptcha()
  }, 100)
})
</script>

<style scoped>
.login-container {
  height: 100vh;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  z-index: 1;
}

.background-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.3);
}

.login-content {
  position: relative;
  z-index: 2;
  width: 100%;
  max-width: 400px;
  padding: 20px;
}

.login-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  padding: 40px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
}

.login-header {
  text-align: center;
  margin-bottom: 32px;
}

.logo {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
}

.logo-icon {
  font-size: 32px;
  color: var(--el-color-primary);
  margin-right: 8px;
}

.logo-text {
  font-size: 24px;
  font-weight: bold;
  color: #333;
  margin: 0;
}

.login-subtitle {
  color: #666;
  font-size: 14px;
  margin: 0;
}

.login-tabs {
  margin-bottom: 24px;
}

.login-form {
  margin-top: 24px;
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.login-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
}

.captcha-row {
  display: flex;
  gap: 12px;
  align-items: center;
}

.captcha-image {
  width: 160px;
  height: 60px;
  cursor: pointer;
  border-radius: 4px;
  border: 1px solid var(--el-border-color);
  background-color: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
}

.captcha-image img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  border-radius: 3px;
}

.captcha-loading,
.captcha-placeholder {
  font-size: 12px;
  color: #909399;
  text-align: center;
}

.captcha-loading {
  color: #409eff;
}

.code-row {
  display: flex;
  gap: 12px;
}

.login-footer {
  text-align: center;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #eee;
}

.login-footer p {
  margin: 0;
  color: #666;
  font-size: 14px;
}

/* 响应式设计 */
@media (max-width: 480px) {
  .login-content {
    padding: 16px;
  }
  
  .login-card {
    padding: 24px;
  }
  
  .logo-text {
    font-size: 20px;
  }
}
</style>
