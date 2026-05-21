import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import Cookies from 'js-cookie'
import { authApi } from '@/api/auth'
import type { User, LoginForm } from '@/types/auth'

export const useAuthStore = defineStore('auth', () => {
  // 状态
  const user = ref<User | null>(null)
  const token = ref<string>('')
  const loading = ref(false)

  // 计算属性
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  const userRole = computed(() => user.value?.role || '')
  const userName = computed(() => user.value?.username || '')
  const userEmail = computed(() => user.value?.email || '')

  // 检查用户是否有指定角色
  const hasRole = (roles: string[]): boolean => {
    if (!user.value) return false
    return roles.includes(user.value.role)
  }

  // 检查用户是否是管理员
  const isAdmin = computed(() => {
    return hasRole(['SUPER_ADMIN', 'ADMIN'])
  })

  // 检查用户是否是超级管理员
  const isSuperAdmin = computed(() => {
    return hasRole(['SUPER_ADMIN'])
  })

  // 登录
  const login = async (loginForm: LoginForm): Promise<void> => {
    loading.value = true
    try {
      const response = await authApi.login(loginForm)

      // 检查响应结果
      if (response.success === false) {
        throw new Error(response.message || '登录失败')
      }

      // 保存token和用户信息
      token.value = response.access_token
      user.value = response.user

      // 保存到Cookie
      Cookies.set('token', response.access_token, { expires: 7 })
      Cookies.set('user', JSON.stringify(response.user), { expires: 7 })

    } catch (error) {
      throw error
    } finally {
      loading.value = false
    }
  }

  // 登出
  const logout = async (): Promise<void> => {
    const currentToken = token.value
    // 先清除本地状态，防止 401 死循环
    user.value = null
    token.value = ''
    Cookies.remove('token')
    Cookies.remove('user')
    
    // 再尝试通知后端（失败也无所谓）
    try {
      if (currentToken) {
        await authApi.logout()
      }
    } catch (error) {
      // 忽略，本地已清除
    }
  }

  // 检查认证状态
  const checkAuth = async (): Promise<void> => {
    const savedToken = Cookies.get('token')
    const savedUser = Cookies.get('user')
    
    if (savedToken && savedUser) {
      try {
        token.value = savedToken
        user.value = JSON.parse(savedUser)
        
        // 验证token是否有效
        await authApi.getCurrentUser()
      } catch (error) {
        // token无效，清除本地数据
        await logout()
      }
    }
  }

  // 更新用户信息
  const updateUser = (userData: Partial<User>): void => {
    if (user.value) {
      user.value = { ...user.value, ...userData }
      Cookies.set('user', JSON.stringify(user.value), { expires: 7 })
    }
  }

  // 刷新用户信息
  const refreshUser = async (): Promise<void> => {
    try {
      const userData = await authApi.getCurrentUser()
      updateUser(userData)
    } catch (error) {
      console.error('刷新用户信息失败:', error)
    }
  }

  // 邮箱验证码登录
  const emailLogin = async (emailLoginForm: any): Promise<void> => {
    loading.value = true
    try {
      const response = await authApi.emailLogin(emailLoginForm)

      // 检查响应结果
      if (response.success === false) {
        throw new Error(response.message || '登录失败')
      }

      // 保存token和用户信息
      token.value = response.access_token
      user.value = response.user

      // 保存到Cookie
      Cookies.set('token', response.access_token, { expires: 7 })
      Cookies.set('user', JSON.stringify(response.user), { expires: 7 })

    } catch (error) {
      throw error
    } finally {
      loading.value = false
    }
  }

  return {
    // 状态
    user,
    token,
    loading,

    // 计算属性
    isAuthenticated,
    userRole,
    userName,
    userEmail,
    isAdmin,
    isSuperAdmin,

    // 方法
    hasRole,
    login,
    emailLogin,
    logout,
    checkAuth,
    updateUser,
    refreshUser
  }
})
