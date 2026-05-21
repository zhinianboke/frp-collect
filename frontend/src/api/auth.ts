import { request } from './request'
import type { 
  LoginForm, 
  EmailLoginForm, 
  RegisterForm, 
  LoginResponse, 
  User, 
  CaptchaResponse,
  ChangePasswordForm 
} from '@/types/auth'

// 认证相关API
export const authApi = {
  // 用户名密码登录
  login(data: LoginForm): Promise<{ success: boolean; message?: string; access_token?: string; token_type?: string; user?: any }> {
    return request.post('/auth/login', data)
  },

  // 邮箱验证码登录
  emailLogin(data: EmailLoginForm): Promise<{ success: boolean; message?: string; access_token?: string; token_type?: string; user?: any }> {
    return request.post('/auth/email-login', data)
  },

  // 用户注册
  register(data: RegisterForm): Promise<{ success: boolean; message: string }> {
    return request.post('/auth/register', data)
  },

  // 用户登出
  logout(): Promise<{ message: string }> {
    return request.post('/auth/logout')
  },

  // 获取当前用户信息
  getCurrentUser(): Promise<User> {
    return request.get('/auth/me')
  },

  // 刷新token
  refreshToken(): Promise<LoginResponse> {
    return request.post('/auth/refresh')
  },

  // 获取图形验证码
  getCaptcha(): Promise<CaptchaResponse> {
    return request.get('/auth/captcha')
  },

  // 发送邮箱验证码
  sendEmailCode(data: { email: string; captcha_id: string; captcha: string; purpose?: string }): Promise<{ success: boolean; message: string }> {
    return request.post('/auth/send-email-code', data)
  },

  // 修改密码
  changePassword(data: ChangePasswordForm): Promise<{ message: string }> {
    return request.post('/auth/change-password', data)
  },

  // 重置密码
  resetPassword(data: { email: string; code: string; new_password: string }): Promise<{ message: string }> {
    return request.post('/auth/reset-password', data)
  },

  // 发送重置密码邮件
  sendResetPasswordEmail(data: { email: string; captcha_id: string; captcha: string }): Promise<{ message: string }> {
    return request.post('/auth/send-reset-password-email', data)
  },
}

// 用户注册（新的API端点）
export const register = (data: {
  username: string
  email: string
  password: string
  is_seller: boolean
  phone?: string
  invitecode?: string
}): Promise<User> => {
  return request.post('/users/register', data)
}

// 验证邀请码
export const validateInviteCode = (inviteCode: string): Promise<{
  valid: boolean
  admin_info?: {
    id: number
    username: string
    role: string
  }
  message: string
}> => {
  return request.get(`/users/validate-invite-code/${inviteCode}`)
}
