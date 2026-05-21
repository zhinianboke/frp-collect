import { request } from './request'

// 支付配置管理相关API接口
export const paymentConfigApi = {
  // 获取支付类型配置
  getPaymentTypes() {
    return request.get('/payment-config/types')
  },

  // 获取支付配置列表
  getPaymentConfigs(params?: {
    page?: number
    page_size?: number
    payment_type?: string
  }) {
    return request.get('/payment-config', { params })
  },

  // 创建或更新支付配置
  createOrUpdatePaymentConfig(data: {
    payment_type: string
    channel_type: string
    is_enabled: boolean
    channel_id?: number
  }) {
    return request.post('/payment-config/', data)
  },

  // 获取指定支付类型的配置
  getPaymentConfig(paymentType: string, channelType?: string) {
    const params = channelType ? { channel_type: channelType } : {}
    return request.get(`/payment-config/${paymentType}`, { params })
  },

  // 更新支付配置
  updatePaymentConfig(paymentType: string, data: {
    is_enabled?: boolean
    channel_id?: number
  }) {
    return request.put(`/payment-config/${paymentType}`, data)
  },

  // 删除支付配置
  deletePaymentConfig(paymentType: string) {
    return request.delete(`/payment-config/${paymentType}`)
  },

  // 测试支付功能
  testPayment(data: {
    payment_type: string
    channel_type: string
    amount: number
    subject: string
    body?: string
  }) {
    return request.post('/payment-config/test', data)
  },

  // 查询支付状态
  checkPaymentStatus(orderNo: string) {
    return request.get(`/payment-config/test/status/${orderNo}`)
  }
}
