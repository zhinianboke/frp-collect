<template>
  <div class="register-container">
    <div class="register-card">
      <div class="register-header">
        <h2>用户注册</h2>
        <p>创建您的账户</p>
      </div>

      <el-form
        ref="registerFormRef"
        :model="registerForm"
        :rules="registerRules"
        class="register-form"
        @submit.prevent="handleRegister"
      >
        <el-form-item prop="username">
          <el-input
            v-model="registerForm.username"
            placeholder="请输入用户名"
            size="large"
            :prefix-icon="User"
          />
        </el-form-item>

        <el-form-item prop="email">
          <el-input
            v-model="registerForm.email"
            placeholder="请输入邮箱"
            size="large"
            :prefix-icon="Message"
          />
        </el-form-item>

        <el-form-item prop="password">
          <el-input
            v-model="registerForm.password"
            type="password"
            placeholder="请输入密码"
            size="large"
            :prefix-icon="Lock"
            show-password
          />
        </el-form-item>

        <el-form-item prop="confirmPassword">
          <el-input
            v-model="registerForm.confirmPassword"
            type="password"
            placeholder="请确认密码"
            size="large"
            :prefix-icon="Lock"
            show-password
          />
        </el-form-item>

        <el-form-item prop="phone">
          <el-input
            v-model="registerForm.phone"
            placeholder="请输入手机号（可选）"
            size="large"
            :prefix-icon="Phone"
          />
        </el-form-item>

        <!-- 图形验证码 -->
        <el-form-item prop="captcha">
          <div class="captcha-container">
            <el-input
              v-model="registerForm.captcha"
              placeholder="请输入图形验证码"
              size="large"
              style="flex: 1; margin-right: 10px;"
            />
            <div class="captcha-image" @click="refreshCaptcha">
              <img
                v-if="captchaImage"
                :src="captchaImage"
                alt="验证码"
                style="width: 160px; height: 60px; cursor: pointer; object-fit: contain;"
              />
              <div v-else class="captcha-loading">
                <span>加载中...</span>
              </div>
            </div>
          </div>
          <div class="captcha-tip">
            <span>点击图片刷新验证码</span>
          </div>
        </el-form-item>

        <!-- 邮箱验证码 -->
        <el-form-item prop="emailCode">
          <div class="email-code-container">
            <el-input
              v-model="registerForm.emailCode"
              placeholder="请输入邮箱验证码"
              size="large"
              style="flex: 1; margin-right: 10px;"
            />
            <el-button
              type="primary"
              size="large"
              :disabled="!canSendEmailCode || emailCodeCountdown > 0"
              :loading="sendingEmailCode"
              @click="sendEmailCode"
              style="width: 120px;"
            >
              {{ emailCodeButtonText }}
            </el-button>
          </div>
          <div v-if="emailCodeTip" class="email-code-tip">
            <span>{{ emailCodeTip }}</span>
          </div>
        </el-form-item>

        <el-form-item prop="userType">
          <el-radio-group v-model="registerForm.is_seller" size="large">
            <el-radio :label="false">买家（普通用户）</el-radio>
            <el-radio :label="true">卖家（管理员）</el-radio>
          </el-radio-group>
        </el-form-item>

        <!-- 邀请码显示（仅买家需要） -->
        <el-form-item v-if="!registerForm.is_seller" prop="inviteCode" label="邀请码">
          <el-input
            v-model="registerForm.inviteCode"
            size="large"
            placeholder="系统将使用默认邀请码"
            readonly
          >
            <template #prefix>
              <el-icon><Message /></el-icon>
            </template>
          </el-input>
          <div v-if="inviteCodeStatus.message" class="invite-code-tip" :class="inviteCodeStatus.class">
            <span>{{ inviteCodeStatus.message }}</span>
          </div>
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            size="large"
            class="register-btn"
            :loading="loading"
            @click="handleRegister"
          >
            注册
          </el-button>
        </el-form-item>
      </el-form>

      <div class="register-footer">
        <p>已有账号？<el-link type="primary" @click="goToLogin">立即登录</el-link></p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElForm } from 'element-plus'
import { User, Lock, Message, Phone } from '@element-plus/icons-vue'
import { register, validateInviteCode, authApi } from '@/api/auth'
import {
  handleInviteCodeFromUrl,
  buildUrlWithInviteCode,
  getCurrentInviteCode,
  clearInviteCodeFromStorage
} from '@/utils/inviteCode'

const router = useRouter()
const registerFormRef = ref<InstanceType<typeof ElForm>>()
const loading = ref(false)
const currentInviteCode = ref<string | null>(null)
const inviteCodeStatus = ref({
  message: '正在验证邀请码...',
  class: 'validating'
})

// 验证码相关
const captchaImage = ref<string>('')
const captchaId = ref<string>('')
const sendingEmailCode = ref(false)
const emailCodeCountdown = ref(0)
const emailCodeTip = ref('')
const loadingCaptcha = ref(false)

// 注册表单数据
const registerForm = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  phone: '',
  is_seller: false,
  inviteCode: '',
  captcha: '',
  emailCode: ''
})

// 计算属性
const canSendEmailCode = computed(() => {
  return registerForm.email &&
         registerForm.captcha &&
         captchaId.value &&
         /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(registerForm.email)
})

const emailCodeButtonText = computed(() => {
  if (emailCodeCountdown.value > 0) {
    return `${emailCodeCountdown.value}s`
  }
  return sendingEmailCode.value ? '发送中...' : '发送验证码'
})

// 表单验证规则
const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度在 6 到 20 个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule: any, value: string, callback: Function) => {
        if (value !== registerForm.password) {
          callback(new Error('两次输入密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ],
  phone: [
    {
      pattern: /^1[3-9]\d{9}$/,
      message: '请输入正确的手机号格式',
      trigger: 'blur'
    }
  ],
  inviteCode: [
    {
      required: false, // 邀请码为可选，为空时使用默认邀请码
      validator: (rule: any, value: string, callback: Function) => {
        // 如果是卖家（管理员），不需要邀请码
        if (registerForm.is_seller) {
          callback()
          return
        }
        // 如果是买家，邀请码可为空（将使用默认邀请码）
        callback()
      },
      trigger: 'blur'
    }
  ],
  captcha: [
    { required: true, message: '请输入图形验证码', trigger: 'blur' },
    { min: 4, max: 6, message: '验证码长度为4-6位', trigger: 'blur' }
  ],
  emailCode: [
    { required: true, message: '请输入邮箱验证码', trigger: 'blur' },
    { len: 6, message: '邮箱验证码为6位数字', trigger: 'blur' }
  ]
}

// 获取图形验证码
const refreshCaptcha = async () => {
  if (loadingCaptcha.value) {
    console.log('验证码正在加载中，跳过重复请求')
    return
  }

  try {
    loadingCaptcha.value = true
    const response = await authApi.getCaptcha()
    captchaImage.value = response.captcha_image
    captchaId.value = response.captcha_id
    console.log('验证码加载成功:', response.captcha_id)
  } catch (error) {
    console.error('获取验证码失败:', error)
    ElMessage({
      message: '获取验证码失败',
      type: 'error',
      grouping: true
    })
  } finally {
    loadingCaptcha.value = false
  }
}

// 发送邮箱验证码
const sendEmailCode = async () => {
  if (!canSendEmailCode.value) {
    ElMessage.warning('请先输入邮箱和图形验证码')
    return
  }

  try {
    sendingEmailCode.value = true
    emailCodeTip.value = ''

    const response = await authApi.sendEmailCode({
      email: registerForm.email,
      captcha_id: captchaId.value,
      captcha: registerForm.captcha
    })

    // 检查响应结果
    if (response.success === false) {
      // 验证码错误等业务逻辑错误，不是网络错误
      ElMessage({
        message: response.message,
        type: 'error',
        grouping: true
      })
      emailCodeTip.value = ''

      // 刷新图形验证码
      await refreshCaptcha()
      registerForm.captcha = ''
      return
    }

    ElMessage.success('验证码已发送，请查收邮件')

    // 开始倒计时
    emailCodeCountdown.value = 60
    const timer = setInterval(() => {
      emailCodeCountdown.value--
      if (emailCodeCountdown.value <= 0) {
        clearInterval(timer)
      }
    }, 1000)

    emailCodeTip.value = '验证码已发送，请查收邮件'

    // 发送成功后不刷新图形验证码，保持当前验证码可用

  } catch (error: any) {
    console.error('发送验证码失败:', error)

    // 获取错误信息
    let errorMsg = '发送验证码失败'
    if (error.response?.data) {
      if (error.response.data.detail) {
        errorMsg = error.response.data.detail
      } else if (error.response.data.message) {
        errorMsg = error.response.data.message
      }
    } else if (error.message) {
      errorMsg = error.message
    }

    // 只显示一次错误消息（使用去重机制）
    ElMessage({
      message: errorMsg,
      type: 'error',
      grouping: true  // 启用消息去重
    })
    emailCodeTip.value = ''

    // 发送失败也要刷新图形验证码
    await refreshCaptcha()
    registerForm.captcha = ''
  } finally {
    sendingEmailCode.value = false
  }
}

// 处理注册
const handleRegister = async () => {
  if (!registerFormRef.value) return

  // 防止重复提交
  if (loading.value) return

  try {
    // 如果是买家，邀请码可为空（后端会使用默认邀请码）
    // 不需要额外验证

    // 表单验证
    try {
      await registerFormRef.value.validate()
    } catch (validationError) {
      // 表单验证失败，不显示错误消息（Element Plus会自动显示字段错误）
      return
    }

    loading.value = true

    const registerData = {
      username: registerForm.username,
      email: registerForm.email,
      password: registerForm.password,
      confirm_password: registerForm.confirmPassword,
      captcha_id: captchaId.value,
      captcha: registerForm.captcha,
      email_code: registerForm.emailCode,
      phone: registerForm.phone || undefined,
      is_seller: registerForm.is_seller,
      // 卖家不需要邀请码，买家需要邀请码
      invitecode: registerForm.is_seller ? undefined : (registerForm.inviteCode?.trim() || undefined)
    }

    // 使用带验证码验证的注册接口
    const response = await authApi.register(registerData)

    // 检查响应结果
    if (response.success === false) {
      // 注册失败，显示错误消息
      ElMessage({
        message: response.message,
        type: 'error',
        grouping: true
      })

      // 根据错误类型决定是否刷新验证码
      // 只有邮箱验证码错误才清空邮箱验证码，图形验证码错误只清空图形验证码
      const isEmailCodeError = response.message.includes('邮箱验证码')
      const isCaptchaError = response.message.includes('图形验证码') || response.message.includes('captcha')

      if (isEmailCodeError) {
        // 邮箱验证码错误，只清空邮箱验证码
        registerForm.emailCode = ''
      }

      if (isCaptchaError) {
        // 图形验证码错误，刷新图形验证码
        await refreshCaptcha()
        registerForm.captcha = ''
      }
      return
    }

    // 注册成功
    ElMessage.success('注册成功！请登录')

    // 注册成功后清除邀请码
    clearInviteCodeFromStorage()

    // 跳转到登录页面
    router.push('/login')
  } catch (error: any) {
    console.error('注册网络请求失败:', error)
    // 网络错误或其他异常（不是表单验证错误）
    ElMessage({
      message: '网络错误，请重试',
      type: 'error',
      grouping: true
    })
  } finally {
    loading.value = false
  }
}

// 跳转到登录页
const goToLogin = () => {
  const loginUrl = buildUrlWithInviteCode('/login')
  router.push(loginUrl)
}

// 验证邀请码
const validateCurrentInviteCode = async () => {
  if (!currentInviteCode.value) return

  try {
    inviteCodeStatus.value = {
      message: '正在验证邀请码...',
      class: 'validating'
    }

    const result = await validateInviteCode(currentInviteCode.value)

    if (result.valid) {
      inviteCodeStatus.value = {
        message: `邀请码有效，来自管理员: ${result.admin_info?.username}`,
        class: 'valid'
      }
    } else {
      inviteCodeStatus.value = {
        message: result.message,
        class: 'invalid'
      }
    }
  } catch (error) {
    inviteCodeStatus.value = {
      message: '邀请码验证失败',
      class: 'invalid'
    }
  }
}

// 处理邀请码输入失焦事件
const handleInviteCodeBlur = async () => {
  if (registerForm.inviteCode && registerForm.inviteCode.trim()) {
    try {
      inviteCodeStatus.value = {
        message: '正在验证邀请码...',
        class: 'validating'
      }

      const result = await validateInviteCode(registerForm.inviteCode.trim())

      if (result.valid) {
        inviteCodeStatus.value = {
          message: `邀请码有效，来自管理员: ${result.admin_info?.username}`,
          class: 'valid'
        }
      } else {
        inviteCodeStatus.value = {
          message: result.message || '邀请码无效',
          class: 'invalid'
        }
      }
    } catch (error) {
      inviteCodeStatus.value = {
        message: '邀请码验证失败',
        class: 'invalid'
      }
    }
  } else {
    inviteCodeStatus.value = {
      message: '',
      class: ''
    }
  }
}

// 默认邀请码常量
const DEFAULT_INVITE_CODE = '73aea9886c394c8d'

// 监听用户类型变化，自动填充默认邀请码
watch(() => registerForm.is_seller, (isSeller) => {
  if (!isSeller) {
    // 如果选择了买家，且没有邀请码，则填入默认邀请码
    if (!registerForm.inviteCode || !registerForm.inviteCode.trim()) {
      registerForm.inviteCode = DEFAULT_INVITE_CODE
      inviteCodeStatus.value = {
        message: '使用默认邀请码',
        class: 'validating'
      }
    }
  } else {
    // 如果选择了卖家，清空邀请码提示
    inviteCodeStatus.value = {
      message: '',
      class: ''
    }
  }
})

// 生命周期
onMounted(async () => {
  // 获取图形验证码
  await refreshCaptcha()

  // 处理URL中的邀请码
  handleInviteCodeFromUrl()

  // 获取当前邀请码
  currentInviteCode.value = getCurrentInviteCode()

  // 如果有邀请码，自动填入表单
  if (currentInviteCode.value) {
    registerForm.inviteCode = currentInviteCode.value
    await validateCurrentInviteCode()
  } else if (!registerForm.is_seller) {
    // 如果是买家且没有邀请码，填入默认邀请码
    registerForm.inviteCode = DEFAULT_INVITE_CODE
    inviteCodeStatus.value = {
      message: '使用默认邀请码',
      class: 'validating'
    }
  }
})
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.register-card {
  width: 100%;
  max-width: 400px;
  background: white;
  border-radius: 12px;
  padding: 40px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
}

.register-header {
  text-align: center;
  margin-bottom: 30px;
}

.register-header h2 {
  color: #333;
  margin-bottom: 8px;
  font-size: 28px;
  font-weight: 600;
}

.register-header p {
  color: #666;
  font-size: 14px;
}

.register-form {
  margin-bottom: 20px;
}

.register-form .el-form-item {
  margin-bottom: 20px;
}

.register-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
  font-weight: 500;
}

.register-footer {
  text-align: center;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.register-footer p {
  color: #666;
  font-size: 14px;
}

:deep(.el-radio-group) {
  width: 100%;
}

:deep(.el-radio) {
  margin-right: 20px;
}

.invite-code-tip {
  margin-top: 5px;
  font-size: 12px;
}

.invite-code-tip span {
  padding: 2px 8px;
  border-radius: 4px;
  border: 1px solid;
}

/* 验证中状态 */
.invite-code-tip.validating {
  color: #909399;
}

.invite-code-tip.validating span {
  background: #f4f4f5;
  border-color: #909399;
}

/* 有效状态 */
.invite-code-tip.valid {
  color: #67c23a;
}

.invite-code-tip.valid span {
  background: #f0f9ff;
  border-color: #67c23a;
}

/* 无效状态 */
.invite-code-tip.invalid {
  color: #f56c6c;
}

.invite-code-tip.invalid span {
  background: #fef0f0;
  border-color: #f56c6c;
}

/* 邀请码警告样式 */
.invite-code-warning {
  margin-top: 5px;
  font-size: 12px;
  color: #e6a23c;
}

.invite-code-warning span {
  padding: 4px 8px;
  background: #fdf6ec;
  border: 1px solid #e6a23c;
  border-radius: 4px;
  display: inline-block;
}

/* 验证码容器样式 */
.captcha-container {
  display: flex;
  align-items: center;
}

.captcha-image {
  width: 160px;
  height: 60px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  background: #f5f7fa;
}

.captcha-image:hover {
  border-color: #409eff;
}

.captcha-loading {
  font-size: 12px;
  color: #909399;
}

.captcha-tip {
  margin-top: 5px;
  font-size: 12px;
  color: #909399;
}

/* 邮箱验证码容器样式 */
.email-code-container {
  display: flex;
  align-items: center;
}

.email-code-tip {
  margin-top: 5px;
  font-size: 12px;
  color: #67c23a;
}
</style>
