import { request } from './request'

// 订单相关API接口
export const orderApi = {
  // 获取订单列表
  getOrderList(params: {
    page?: number
    page_size?: number
    status?: string
  }) {
    return request.get('/orders', { params })
  },

  // 获取订单详情
  getOrderDetail(id: number) {
    return request.get(`/orders/${id}`)
  },

  // 创建订单
  createOrder(data: {
    server_id: number
    duration: number
    payment_method?: string
  }) {
    return request.post('/orders', data)
  },

  // 订单退款
  refundOrder(id: number) {
    return request.post(`/orders/${id}/refund`)
  }
}
