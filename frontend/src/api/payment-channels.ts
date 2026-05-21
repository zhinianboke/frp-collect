/**
 * 支付渠道API
 */
import { request } from '@/api/request'

// 支付渠道接口
export interface PaymentChannel {
  id?: number
  channel_name: string
  channel_type: string
  supported_methods: string[]
  config_data: Record<string, any>
  is_enabled: boolean
  sort_order: number
  remark?: string
  created_at?: string
  updated_at?: string
}

export interface PaymentChannelListResponse {
  channels: PaymentChannel[]
  total: number
}

/**
 * 获取支付渠道列表
 */
export function getPaymentChannels() {
  return request.get<PaymentChannelListResponse>('/payment/channels')
}

/**
 * 获取指定的支付渠道
 */
export function getPaymentChannel(id: number) {
  return request.get<PaymentChannel>(`/payment/channels/${id}`)
}

/**
 * 创建支付渠道
 */
export function createPaymentChannel(data: PaymentChannel) {
  return request.post<PaymentChannel>('/payment/channels', data)
}

/**
 * 更新支付渠道
 */
export function updatePaymentChannel(id: number, data: Partial<PaymentChannel>) {
  return request.put<PaymentChannel>(`/payment/channels/${id}`, data)
}

/**
 * 删除支付渠道
 */
export function deletePaymentChannel(id: number) {
  return request.delete(`/payment/channels/${id}`)
}

/**
 * 切换支付渠道状态
 */
export function togglePaymentChannel(id: number) {
  return request.post(`/payment/channels/${id}/toggle`)
}

/**
 * 设置默认支付渠道
 */
export function setDefaultPaymentChannel(id: number) {
  return request.post(`/payment/channels/${id}/set-default`)
}

/**
 * 获取渠道配置模板
 */
export function getChannelTemplates() {
  return request.get('/payment/channel-templates')
}

/**
 * 获取渠道选项（用于支付方式选择）
 */
export function getChannelOptions(paymentMethod?: string) {
  return request.get('/payment/channel-options', {
    params: { payment_method: paymentMethod }
  })
}

/**
 * 测试支付渠道配置
 */
export function testPaymentChannel(id: number) {
  return request.post(`/payment/channels/${id}/test`)
}
