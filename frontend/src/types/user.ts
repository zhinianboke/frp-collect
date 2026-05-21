// 用户相关类型定义

export interface User {
  id: number
  username: string
  email: string
  role: UserRole
  balance: number
  token?: string
  avatar?: string
  phone?: string
  status: UserStatus
  last_login_at?: string
  last_login_ip?: string
  email_verified: string
  created_at: string
  updated_at: string
}

export enum UserRole {
  SUPER_ADMIN = 'SUPER_ADMIN',
  ADMIN = 'ADMIN',
  USER = 'USER'
}

export enum UserStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  BANNED = 'banned'
}

export interface UserListQuery {
  page?: number
  page_size?: number
  search?: string
  role?: UserRole
  status?: UserStatus
}

export interface UserListResponse {
  items: User[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface UserCreateRequest {
  username: string
  email: string
  password: string
  role?: UserRole
  balance?: number
}

export interface UserUpdateRequest {
  username?: string
  email?: string
  role?: UserRole
  balance?: number
  status?: UserStatus
  phone?: string
}

export interface UserBalanceUpdateRequest {
  amount: number
  description?: string
}

export interface UserStatsResponse {
  total_users: number
  active_users: number
  admin_users: number
  new_users_today: number
  total_balance: number
}
