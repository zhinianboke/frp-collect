/**
 * 订单管理API
 */
import request from './request'

// 获取订单列表
export const getOrders = (params?: any) => {
  return request({
    url: '/orders',
    method: 'get',
    params
  })
}

// 获取订单详情
export const getOrderDetail = (id: number) => {
  return request({
    url: `/orders/${id}`,
    method: 'get'
  })
}

// 创建订单
export const createOrder = (data: any) => {
  return request({
    url: '/orders',
    method: 'post',
    data
  })
}

// 更新订单
export const updateOrder = (id: number, data: any) => {
  return request({
    url: `/orders/${id}`,
    method: 'put',
    data
  })
}

// 取消订单
export const cancelOrder = (id: number) => {
  return request({
    url: `/orders/${id}/cancel`,
    method: 'patch'
  })
}

// 支付订单
export const payOrder = (id: number, data: any) => {
  return request({
    url: `/orders/${id}/pay`,
    method: 'post',
    data
  })
}

// 退款订单
export const refundOrder = (id: number, data: any) => {
  return request({
    url: `/orders/${id}/refund`,
    method: 'post',
    data
  })
}

// 获取订单统计
export const getOrderStats = (params?: any) => {
  return request({
    url: '/orders/stats',
    method: 'get',
    params
  })
}

// 获取用户订单
export const getUserOrders = (params?: any) => {
  return request({
    url: '/orders/user',
    method: 'get',
    params
  })
}
