/**
 * 邮箱配置API
 */
import request from '@/utils/request'

// 邮箱配置接口
export interface EmailConfig {
  id?: number
  smtp_host: string
  smtp_port: number
  smtp_use_tls: boolean
  smtp_use_ssl: boolean
  smtp_user: string
  smtp_password: string
  from_email?: string
  from_name: string
  config_name?: string
  description?: string
  is_active: boolean
  is_default: boolean
  last_test_at?: string
  test_status?: string
  test_message?: string
  created_at?: string
  updated_at?: string
}

// 邮箱配置创建请求
export interface EmailConfigCreateRequest {
  smtp_host: string
  smtp_port: number
  smtp_use_tls: boolean
  smtp_use_ssl: boolean
  smtp_user: string
  smtp_password: string
  from_email?: string
  from_name: string
  config_name?: string
  description?: string
  is_active: boolean
  is_default: boolean
}

// 邮箱配置更新请求
export interface EmailConfigUpdateRequest {
  smtp_host?: string
  smtp_port?: number
  smtp_use_tls?: boolean
  smtp_use_ssl?: boolean
  smtp_user?: string
  smtp_password?: string
  from_email?: string
  from_name?: string
  config_name?: string
  description?: string
  is_active?: boolean
  is_default?: boolean
}

// 邮箱测试请求
export interface EmailTestRequest {
  test_email: string
  test_subject?: string
  test_content?: string
}

// 邮箱测试响应
export interface EmailTestResponse {
  success: boolean
  message: string
  test_time: string
}

// 邮箱配置列表查询参数
export interface EmailConfigListQuery {
  page?: number
  page_size?: number
  config_name?: string
  smtp_host?: string
  is_active?: boolean
  is_default?: boolean
}

// 邮箱配置列表响应
export interface EmailConfigListResponse {
  items: EmailConfig[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

// 设置默认配置请求
export interface SetDefaultConfigRequest {
  config_id: number
}

// 邮箱配置API
export const emailConfigApi = {
  // 获取邮箱配置列表
  getEmailConfigs(params?: EmailConfigListQuery): Promise<EmailConfigListResponse> {
    return request.get('/email-config/', { params })
  },

  // 创建邮箱配置
  createEmailConfig(data: EmailConfigCreateRequest): Promise<EmailConfig> {
    return request.post('/email-config/', data)
  },

  // 获取邮箱配置详情
  getEmailConfig(id: number): Promise<EmailConfig> {
    return request.get(`/email-config/${id}`)
  },

  // 更新邮箱配置
  updateEmailConfig(id: number, data: EmailConfigUpdateRequest): Promise<EmailConfig> {
    return request.put(`/email-config/${id}`, data)
  },

  // 删除邮箱配置
  deleteEmailConfig(id: number): Promise<{ message: string }> {
    return request.delete(`/email-config/${id}`)
  },

  // 测试邮箱配置
  testEmailConfig(id: number, data: EmailTestRequest): Promise<EmailTestResponse> {
    return request.post(`/email-config/${id}/test`, data)
  },

  // 设置默认配置
  setDefaultConfig(data: SetDefaultConfigRequest): Promise<{ message: string }> {
    return request.post('/email-config/set-default', data)
  }
}
