<template>
  <div class="profile-container" v-loading="loading" element-loading-text="加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
    <div class="page-header">
      <h1 class="page-title">个人中心</h1>
    </div>

    <div class="profile-content">
      <div class="profile-card">
        <div class="profile-avatar">
          <el-avatar :size="80" :src="userAvatar">
            {{ userName.charAt(0).toUpperCase() }}
          </el-avatar>
        </div>
        <div class="profile-info">
          <h2>{{ userName }}</h2>
          <p>{{ userEmail }}</p>
          <el-tag :type="getRoleTagType(userRole)">
            {{ getRoleText(userRole) }}
          </el-tag>
        </div>
      </div>

      <div class="profile-tabs">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="基本信息" name="basic">
            <div class="tab-content">
              <el-form
                :model="profileForm"
                :rules="profileRules"
                ref="profileFormRef"
                label-width="120px"
                class="profile-form"
              >
                <el-form-item label="用户名">
                  <el-input v-model="profileForm.username" disabled />
                </el-form-item>
                <el-form-item label="邮箱" prop="email">
                  <el-input
                    v-model="profileForm.email"
                    placeholder="请输入邮箱"
                    type="email"
                  />
                </el-form-item>
                <el-form-item label="手机号" prop="phone">
                  <el-input
                    v-model="profileForm.phone"
                    placeholder="请输入手机号"
                  />
                </el-form-item>
                <el-form-item label="头像URL" prop="avatar">
                  <el-input
                    v-model="profileForm.avatar"
                    placeholder="请输入头像URL"
                  />
                </el-form-item>
                <!-- 用户Token（仅管理员显示） -->
                <el-form-item v-if="isAdmin || isSuperAdmin" label="用户Token">
                  <el-input
                    v-model="profileForm.token"
                    disabled
                    type="textarea"
                    :rows="2"
                    placeholder="用户Token"
                  />
                  <div class="token-actions">
                    <el-button size="small" type="info" @click="copyToken">
                      复制Token
                    </el-button>
                    <el-button size="small" type="warning" @click="resetToken">
                      重置Token
                    </el-button>
                  </div>
                </el-form-item>
                <el-form-item label="账户余额">
                  <el-input
                    :value="`¥${profileForm.balance?.toFixed(2) || '0.00'}`"
                    disabled
                  />
                  <div class="balance-actions">
                    <el-button size="small" type="primary" @click="showRechargeDialog">
                      充值
                    </el-button>
                  </div>
                </el-form-item>

                <!-- 邀请地址（仅管理员显示） -->
                <el-form-item v-if="isAdmin || isSuperAdmin" label="邀请地址">
                  <el-input
                    :value="inviteUrl"
                    disabled
                    type="textarea"
                    :rows="2"
                    placeholder="邀请地址"
                  />
                  <div class="invite-actions">
                    <el-button size="small" type="success" @click="copyInviteUrl">
                      <el-icon><CopyDocument /></el-icon>
                      复制邀请地址
                    </el-button>
                  </div>
                  <div class="invite-tip">
                    <span class="invite-tip-text">
                      <el-icon><InfoFilled /></el-icon>
                      将此邀请地址发送给用户，用户通过此链接注册将自动关联到您的账户
                    </span>
                  </div>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="updateProfileInfo" :loading="updating">
                    保存修改
                  </el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>

          <el-tab-pane label="修改密码" name="password">
            <div class="tab-content">
              <el-form
                :model="passwordForm"
                :rules="passwordRules"
                ref="passwordFormRef"
                label-width="120px"
                class="password-form"
              >
                <el-form-item label="当前密码" prop="current_password">
                  <el-input
                    v-model="passwordForm.current_password"
                    type="password"
                    placeholder="请输入当前密码"
                    show-password
                  />
                </el-form-item>
                <el-form-item label="新密码" prop="new_password">
                  <el-input
                    v-model="passwordForm.new_password"
                    type="password"
                    placeholder="请输入新密码"
                    show-password
                  />
                </el-form-item>
                <el-form-item label="确认密码" prop="confirm_password">
                  <el-input
                    v-model="passwordForm.confirm_password"
                    type="password"
                    placeholder="请再次输入新密码"
                    show-password
                  />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="changeUserPassword" :loading="changingPassword">
                    修改密码
                  </el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="主题设置" name="theme">
            <div class="tab-content">
              <div class="theme-grid">
                <div
                  v-for="theme in themes"
                  :key="theme.name"
                  class="theme-option"
                  :class="{ active: currentTheme === theme.name }"
                  @click="setTheme(theme.name)"
                >
                  <div
                    class="theme-preview"
                    :style="{ background: theme.gradient || theme.primary }"
                  ></div>
                  <div class="theme-name">{{ theme.label }}</div>
                </div>
              </div>
            </div>
          </el-tab-pane>

          <!-- 接口说明 - 仅管理员可见 -->
          <el-tab-pane v-if="isAdmin || isSuperAdmin" label="接口说明" name="api-docs">
            <div class="tab-content">
              <div class="api-docs-container">
                <div class="api-docs-header">
                  <h3>API接口说明</h3>
                  <p>以下是系统提供的主要API接口说明，供开发者参考使用。</p>
                </div>

                <div class="api-list">
                  <!-- 自动创建套餐接口 -->
                  <div class="api-item">
                    <div class="api-header">
                      <h4>自动创建套餐(可作为自动发货的接口使用)</h4>
                      <el-tag type="success">GET</el-tag>
                    </div>

                    <div class="api-content">
                      <div class="api-section">
                        <h5>接口地址</h5>
                        <div class="api-url">
                          <code>{{autoCreateUserUrl}}</code>
                          <el-button size="small" type="primary" @click="copyAutoCreateUserUrl">
                            <el-icon><CopyDocument /></el-icon>
                            复制
                          </el-button>
                        </div>
                        <p class="api-note">
                          地址已根据当前访问地址自动生成：{{ currentLocationInfo.protocol }}//{{ currentLocationInfo.hostname }}:{{ currentLocationInfo.port }}
                        </p>
                      </div>

                      <div class="api-section">
                        <h5>参数说明</h5>
                        <p><strong>server_id</strong>：服务器ID，可在服务器管理页面查看，用于指定要为哪个服务器创建套餐。</p>
                      </div>

                      <div class="api-section">
                        <h5>使用示例</h5>
                        <div class="api-example">
                          <p><strong>完整调用示例：</strong></p>
                          <code class="example-url">{{ autoCreateUserUrl }}123</code>
                          <p style="margin-top: 8px; font-size: 13px; color: #909399;">
                            将上述URL中的 "123" 替换为实际的服务器ID即可调用接口
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- 更多接口说明可以在这里添加 -->
                  <div class="api-item">
                    <div class="api-header">
                      <h4>更多接口</h4>
                      <el-tag type="info">即将添加</el-tag>
                    </div>
                    <div class="api-content">
                      <p>更多API接口说明正在整理中，敬请期待...</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>

    <!-- 充值对话框 -->
    <el-dialog
      title="账户充值"
      v-model="rechargeDialogVisible"
      width="500px"
    >
      <el-form
        :model="rechargeForm"
        :rules="rechargeRules"
        ref="rechargeFormRef"
        label-width="100px"
      >
        <el-form-item label="充值金额" prop="amount">
          <el-input-number
            v-model="rechargeForm.amount"
            :min="1"
            :max="10000"
            :precision="2"
            placeholder="请输入充值金额"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="支付方式" prop="payment_method">
          <el-radio-group v-model="rechargeForm.payment_method">
            <el-radio label="alipay">支付宝</el-radio>
            <el-radio label="wechat">微信支付</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rechargeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleRecharge" :loading="recharging">
          确认充值
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { CopyDocument, InfoFilled } from '@element-plus/icons-vue'

import { useAuthStore } from '@/stores/auth'
import { useThemeStore, themes } from '@/stores/theme'

// 加载状态
const loading = ref(false)
import { useRouter } from 'vue-router'
import { generateAvatar } from '@/utils'
import { getProfile, updateProfile, changePassword, resetUserToken } from '@/api/profile'

const authStore = useAuthStore()
const themeStore = useThemeStore()
const router = useRouter()

const activeTab = ref('basic')
const updating = ref(false)
const changingPassword = ref(false)
const recharging = ref(false)
const rechargeDialogVisible = ref(false)

const profileFormRef = ref()
const passwordFormRef = ref()
const rechargeFormRef = ref()

// 个人信息表单
const profileForm = reactive({
  username: '',
  email: '',
  phone: '',
  avatar: '',
  balance: 0,
  token: '',
  invite_code: ''
})

// 密码表单
const passwordForm = reactive({
  current_password: '',
  new_password: '',
  confirm_password: ''
})

// 充值表单
const rechargeForm = reactive({
  amount: null,
  payment_method: 'alipay'
})

// 表单验证规则
const profileRules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ]
}

const passwordRules = {
  current_password: [
    { required: true, message: '请输入当前密码', trigger: 'blur' }
  ],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    {
      validator: (rule: any, value: string, callback: Function) => {
        if (value !== passwordForm.new_password) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const rechargeRules = {
  amount: [
    { required: true, message: '请输入充值金额', trigger: 'blur' }
  ],
  payment_method: [
    { required: true, message: '请选择支付方式', trigger: 'change' }
  ]
}

const userName = computed(() => authStore.userName)
const userEmail = computed(() => authStore.userEmail)
const userRole = computed(() => authStore.userRole)
const userAvatar = computed(() => generateAvatar(userEmail.value, 80))
const currentTheme = computed(() => themeStore.currentTheme)

// 角色判断
const isAdmin = computed(() => userRole.value === 'ADMIN')
const isSuperAdmin = computed(() => userRole.value === 'SUPER_ADMIN')

// API文档相关数据 - 专门用于自动创建用户接口
const baseUrl = computed(() => {
  // 直接使用当前浏览器访问的地址（协议 + 主机 + 端口）
  // 不使用环境变量，因为环境变量包含 /api/v1 路径
  return window.location.origin
})

// 自动创建用户接口URL（带token）
const autoCreateUserUrl = computed(() => {
  const userToken = profileForm.token || ''
  const currentUrl = baseUrl.value

  // 直接拼接，因为 /auto-create-user 接口在根路径下，不在 /api/v1 下
  return `${currentUrl}/auto-create-user?token=${userToken}&server_id=`
})

// 当前访问地址信息
const currentLocationInfo = computed(() => {
  const location = window.location
  return {
    protocol: location.protocol,
    hostname: location.hostname,
    port: location.port || (location.protocol === 'https:' ? '443' : '80'),
    origin: location.origin,
    fullUrl: baseUrl.value
  }
})

// 邀请地址
const inviteUrl = computed(() => {
  if (!profileForm.invite_code) return ''
  const baseUrl = window.location.origin
  return `${baseUrl}/register?invite=${profileForm.invite_code}`
})

const getRoleText = (role: string) => {
  const roleMap: Record<string, string> = {
    'SUPER_ADMIN': '超级管理员',
    'ADMIN': '管理员',
    'USER': '普通用户'
  }
  return roleMap[role] || role
}

const getRoleTagType = (role: string) => {
  const typeMap: Record<string, string> = {
    'SUPER_ADMIN': 'danger',
    'ADMIN': 'warning',
    'USER': 'info'
  }
  return typeMap[role] || 'info'
}

const setTheme = (themeName: string) => {
  themeStore.setTheme(themeName)
  ElMessage.success('主题切换成功')
}

// 复制自动创建用户URL
const copyAutoCreateUserUrl = async () => {
  try {
    const urlToCopy = autoCreateUserUrl.value
    await navigator.clipboard.writeText(urlToCopy)

    ElMessage.success('接口地址已复制到剪贴板！')
    console.log('已复制接口地址:', urlToCopy)
  } catch (error) {
    console.error('复制失败:', error)

    // 如果复制失败，尝试使用备用方法
    try {
      // 创建临时文本区域进行复制
      const textArea = document.createElement('textarea')
      textArea.value = autoCreateUserUrl.value
      document.body.appendChild(textArea)
      textArea.select()
      document.execCommand('copy')
      document.body.removeChild(textArea)

      ElMessage.success('接口地址已复制到剪贴板！')
    } catch (fallbackError) {
      console.error('备用复制方法也失败:', fallbackError)
      ElMessage.error('复制失败，请手动选择并复制接口地址')
    }
  }
}

// 复制Token
const copyToken = async () => {
  if (!profileForm.token) {
    ElMessage.warning('Token为空，无法复制')
    return
  }

  try {
    await navigator.clipboard.writeText(profileForm.token)
    ElMessage.success('Token已复制到剪贴板')
  } catch (error) {
    console.error('复制失败:', error)
    ElMessage.error('复制失败，请手动复制')
  }
}

// 复制邀请地址
const copyInviteUrl = async () => {
  if (!inviteUrl.value) {
    ElMessage.warning('邀请地址为空，无法复制')
    return
  }

  try {
    await navigator.clipboard.writeText(inviteUrl.value)
    ElMessage.success('邀请地址已复制到剪贴板')
  } catch (error) {
    console.error('复制失败:', error)
    ElMessage.error('复制失败，请手动复制')
  }
}

// 重置Token
const resetToken = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要重置用户Token吗？重置后原Token将失效，您需要重新登录。',
      '确认重置Token',
      {
        confirmButtonText: '确定重置',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )

    updating.value = true

    // 调用重置Token API
    const response = await resetUserToken()

    // 更新本地token显示
    profileForm.token = response.token

    ElMessage.success('Token重置成功！即将自动退出登录...')

    // 延迟2秒后自动退出登录
    setTimeout(async () => {
      try {
        await authStore.logout()
        ElMessage.info('已自动退出登录，请使用新Token重新登录')
        router.push('/login')
      } catch (logoutError) {
        console.error('自动退出登录失败:', logoutError)
        // 即使退出失败也要跳转到登录页
        router.push('/login')
      }
    }, 2000)

  } catch (error) {
    if (error !== 'cancel') {
      console.error('重置Token失败:', error)
      const errorMsg = error.response?.data?.detail || error.message || '重置失败，请重试'
      ElMessage.error(errorMsg)
    }
  } finally {
    updating.value = false
  }
}

// 方法
const loadProfile = async () => {
  try {
    const profileData = await getProfile()
    Object.assign(profileForm, {
      username: profileData.username,
      email: profileData.email,
      phone: profileData.phone || '',
      avatar: profileData.avatar || '',
      balance: profileData.balance || 0,
      token: profileData.token || '',
      invite_code: profileData.invite_code || ''
    })
  } catch (error) {
    console.error('加载个人信息失败:', error)
    // 如果API调用失败，回退到使用authStore中的数据
    const user = authStore.user
    if (user) {
      Object.assign(profileForm, {
        username: user.username,
        email: user.email,
        phone: user.phone || '',
        avatar: user.avatar || '',
        balance: user.balance || 0,
        token: user.token || '',
        invite_code: user.invite_code || ''
      })
    }
  }
}

const updateProfileInfo = async () => {
  try {
    await profileFormRef.value?.validate()
    updating.value = true

    // 调用API更新用户信息
    const updateData = {
      email: profileForm.email,
      phone: profileForm.phone || null,
      avatar: profileForm.avatar || null
    }

    const response = await updateProfile(updateData)

    ElMessage.success('个人信息更新成功')
    // 更新store中的用户信息
    authStore.updateUser(response)

    // 重新加载用户信息
    await authStore.refreshUser()
  } catch (error) {
    console.error('更新个人信息失败:', error)
    if (error !== false) { // 不是验证失败
      const errorMsg = error.response?.data?.detail || error.message || '更新失败，请重试'
      ElMessage.error(errorMsg)
    }
  } finally {
    updating.value = false
  }
}

const changeUserPassword = async () => {
  try {
    await passwordFormRef.value?.validate()
    changingPassword.value = true

    // 调用API修改密码
    const passwordData = {
      current_password: passwordForm.current_password,
      new_password: passwordForm.new_password
    }

    await changePassword(passwordData)

    ElMessage.success('密码修改成功')
    // 重置表单
    Object.assign(passwordForm, {
      current_password: '',
      new_password: '',
      confirm_password: ''
    })
    passwordFormRef.value?.resetFields()
  } catch (error) {
    console.error('修改密码失败:', error)
    if (error !== false) { // 不是验证失败
      const errorMsg = error.response?.data?.detail || error.message || '密码修改失败，请重试'
      ElMessage.error(errorMsg)
    }
  } finally {
    changingPassword.value = false
  }
}

const showRechargeDialog = () => {
  rechargeDialogVisible.value = true
}

const handleRecharge = async () => {
  try {
    await rechargeFormRef.value?.validate()
    recharging.value = true

    // 这里应该调用API创建充值订单
    await new Promise(resolve => setTimeout(resolve, 1000)) // 模拟API调用

    ElMessage.success('充值订单创建成功，请完成支付')
    rechargeDialogVisible.value = false

    // 重置表单
    Object.assign(rechargeForm, {
      amount: null,
      payment_method: 'alipay'
    })
  } catch (error) {
    if (error !== false) { // 不是验证失败
      ElMessage.error('充值失败，请重试')
    }
  } finally {
    recharging.value = false
  }
}

// 生命周期
onMounted(() => {
  loadProfile()
})
</script>

<style scoped>
.profile-container {
  padding: 24px;
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: bold;
  color: #333;
  margin: 0;
}

.profile-content {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.profile-card {
  padding: 32px;
  text-align: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.profile-avatar {
  margin-bottom: 16px;
}

.profile-info h2 {
  font-size: 24px;
  margin: 0 0 8px 0;
}

.profile-info p {
  font-size: 16px;
  margin: 0 0 16px 0;
  opacity: 0.9;
}

.profile-tabs {
  padding: 24px;
}

.tab-content {
  padding: 20px 0;
}

.profile-form,
.password-form {
  max-width: 500px;
}

.balance-actions,
.token-actions {
  margin-top: 8px;
  display: flex;
  gap: 8px;
}

.token-actions .el-button {
  flex: 1;
}

.token-actions .el-button[type="info"] {
  background-color: var(--el-color-info);
  border-color: var(--el-color-info);
}

.token-actions .el-button[type="warning"] {
  background-color: var(--el-color-warning);
  border-color: var(--el-color-warning);
}

.theme-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  gap: 16px;
}

.theme-option {
  text-align: center;
  cursor: pointer;
  padding: 16px;
  border-radius: 8px;
  border: 2px solid transparent;
  transition: all 0.3s;
}

.theme-option:hover {
  border-color: var(--el-color-primary);
}

.theme-option.active {
  border-color: var(--el-color-primary);
  background: var(--el-color-primary-light-9);
}

.theme-preview {
  width: 60px;
  height: 40px;
  border-radius: 6px;
  margin: 0 auto 8px;
  border: 1px solid var(--el-border-color);
}

.theme-name {
  font-size: 14px;
  color: #666;
}

/* 邀请地址样式 */
.invite-actions {
  margin-top: 8px;
  display: flex;
  justify-content: flex-start;
}

.invite-tip {
  margin-top: 8px;
  padding: 8px 12px;
  background: #f0f9ff;
  border: 1px solid #b3d8ff;
  border-radius: 4px;
  font-size: 12px;
}

.invite-tip-text {
  display: flex;
  align-items: center;
  color: var(--el-color-info);
  font-size: 12px;
  line-height: 1.4;
}

.invite-tip .el-icon {
  margin-right: 4px;
}

/* API文档样式 */
.api-docs-container {
  max-width: 1000px;
}

.api-docs-header {
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e4e7ed;
}

.api-docs-header h3 {
  margin: 0 0 8px 0;
  color: #303133;
  font-size: 20px;
  font-weight: 600;
}

.api-docs-header p {
  margin: 0;
  color: #606266;
  font-size: 14px;
}

.api-list {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.api-item {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
}

.api-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  background: #f8f9fa;
  border-bottom: 1px solid #e4e7ed;
}

.api-header h4 {
  margin: 0;
  color: #303133;
  font-size: 16px;
  font-weight: 600;
}

.api-content {
  padding: 20px;
}

.api-section {
  margin-bottom: 20px;
}

.api-section:last-child {
  margin-bottom: 0;
}

.api-section h5 {
  margin: 0 0 12px 0;
  color: #303133;
  font-size: 14px;
  font-weight: 600;
}

.api-section h6 {
  margin: 16px 0 8px 0;
  color: #606266;
  font-size: 13px;
  font-weight: 600;
}

.api-url {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #f8f9fa;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
}

.api-url code {
  flex: 1;
  padding: 4px 8px;
  background: #fff;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 13px;
  color: #e6a23c;
}

.api-section p {
  margin: 0;
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
}

.api-note {
  margin: 8px 0 0 0;
  color: #909399;
  font-size: 12px;
  line-height: 1.4;
}

.api-example {
  padding: 12px;
  background: #f8f9fa;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
}

.api-example p {
  margin: 0 0 8px 0;
  font-size: 13px;
}

.example-url {
  display: block;
  padding: 8px 12px;
  background: #fff;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 12px;
  color: #e6a23c;
  word-break: break-all;
  line-height: 1.4;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .profile-container {
    padding: 16px;
  }
  
  .theme-grid {
    grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
    gap: 12px;
  }
}

/* 页面加载遮罩样式 */
.profile-container {
  position: relative;
  min-height: 400px;
}
</style>
