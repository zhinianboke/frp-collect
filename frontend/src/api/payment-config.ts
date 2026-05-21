/**
 * 支付方式配置API
 */
import { request } from '@/api/request'

// 支付方式配置接口
export interface PaymentConfig {
  id?: number
  payment_type: string
  channel_type: string
  channel_id: number
  is_enabled: boolean
  created_at?: string
  updated_at?: string
}

export interface PaymentConfigListResponse {
  data: PaymentConfig[]
  total: number
}

/**
 * 获取支付方式配置列表
 */
export function getPaymentConfigs() {
  return request.get<PaymentConfigListResponse>('/payment-config')
}

/**
 * 获取指定的支付方式配置
 */
export function getPaymentConfig(id: number) {
  return request.get<PaymentConfig>(`/payment-config/${id}`)
}

/**
 * 创建支付方式配置
 */
export function createPaymentConfig(data: Omit<PaymentConfig, 'id' | 'created_at' | 'updated_at'>) {
  return request.post<PaymentConfig>('/payment-config', data)
}

/**
 * 更新支付方式配置
 */
export function updatePaymentConfig(id: number, data: Partial<PaymentConfig>) {
  return request.put<PaymentConfig>(`/payment-config/${id}`, data)
}

/**
 * 删除支付方式配置
 */
export function deletePaymentConfig(id: number) {
  return request.delete(`/payment-config/${id}`)
}

/**
 * 测试支付方式配置
 */
export function testPaymentConfig(id: number) {
  return request.post(`/payment-config/${id}/test`)
}

/**
 * 测试支付功能
 */
export function testPayment(data: {
  payment_method: string
  amount: number
  subject?: string
}) {
  return request.post('/payment/test', data)
}

/**
 * 创建或更新支付方式配置
 */
export function createOrUpdatePaymentConfig(data: Omit<PaymentConfig, 'id' | 'created_at' | 'updated_at'>) {
  return request.post<PaymentConfig>('/payment-config', data)
}

/**
 * 查询支付状态
 */
export function checkPaymentStatus(orderNo: string) {
  return request.get(`/payment/status/${orderNo}`)
}

// 导出API对象，方便统一调用
export const paymentConfigApi = {
  getPaymentConfigs,
  getPaymentConfig,
  createPaymentConfig,
  updatePaymentConfig,
  deletePaymentConfig,
  testPaymentConfig,
  createOrUpdatePaymentConfig,
  testPayment,
  checkPaymentStatus
}
