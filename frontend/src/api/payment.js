/**
 * 支付相关API
 */
import request from './request'

// 获取支付渠道
export function getPaymentChannels() {
  return request({
    url: '/payment/channels',
    method: 'get'
  })
}

// 创建支付订单
export function createPayment(data) {
  return request({
    url: '/payment/create',
    method: 'post',
    data
  })
}

// 查询支付状态
export function getPaymentStatus(orderNo) {
  return request({
    url: `/payment/status/${orderNo}`,
    method: 'get'
  })
}

// 支付成功页面跳转
export function redirectToPayment(paymentUrl) {
  window.open(paymentUrl, '_blank')
}
