// 用户角色枚举
export enum UserRole {
  SUPER_ADMIN = 'SUPER_ADMIN',
  ADMIN = 'ADMIN',
  USER = 'USER'
}

// 用户信息接口
export interface User {
  id: number
  username: string
  email: string
  role: UserRole
  balance: number
  token?: string
  created_at: string
  updated_at: string
}

// 登录表单接口
export interface LoginForm {
  username: string
  password: string
  remember?: boolean
}

// 邮箱登录表单接口
export interface EmailLoginForm {
  email: string
  code: string
  captcha: string
}

// 注册表单接口
export interface RegisterForm {
  username: string
  email: string
  password: string
  confirm_password: string
  captcha_id: string
  captcha: string
  email_code: string
  phone?: string
  is_seller: boolean
  invitecode?: string
}

// 登录响应接口
export interface LoginResponse {
  access_token: string
  token_type: string
  user: User
}

// 验证码响应接口
export interface CaptchaResponse {
  captcha_id: string
  captcha_image: string
}

// 修改密码表单接口
export interface ChangePasswordForm {
  old_password: string
  new_password: string
  confirm_password: string
}
