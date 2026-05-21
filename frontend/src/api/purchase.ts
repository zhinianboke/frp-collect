import request from '@/utils/request'

// 购买相关API

/**
 * 获取可购买的服务器列表
 */
export function getAvailableServers(params?: any) {
  return request({
    url: '/servers/available',
    method: 'get',
    params
  })
}

/**
 * 购买服务器
 */
export function purchaseServer(data: any) {
  return request({
    url: '/purchase/server',
    method: 'post',
    data
  })
}

/**
 * 获取用户余额
 */
export function getUserBalance() {
  return request({
    url: '/user/balance',
    method: 'get'
  })
}

/**
 * 充值
 */
export function recharge(data: any) {
  return request({
    url: '/user/recharge',
    method: 'post',
    data
  })
}

/**
 * 获取可用的支付方式
 */
export function getPaymentMethods() {
  return request({
    url: '/user/payment-methods',
    method: 'get'
  })
}

/**
 * 获取用户套餐列表
 */
export function getUserPackages(params?: any) {
  return request({
    url: '/user/packages',
    method: 'get',
    params
  })
}

/**
 * 获取套餐的所有端口列表
 */
export function getPackagePorts(packageId: number) {
  return request({
    url: `/user/packages/${packageId}/ports`,
    method: 'get'
  })
}

/**
 * 获取续费预览信息
 */
export function getRenewPreview(id: number, duration: number) {
  return request({
    url: `/user/packages/${id}/renew-preview`,
    method: 'get',
    params: { duration }
  })
}

/**
 * 续费套餐
 */
export function renewPackage(id: number, data: any) {
  return request({
    url: `/user/packages/${id}/renew`,
    method: 'post',
    data
  })
}

/**
 * 暂停套餐
 */
export function suspendPackage(id: number) {
  return request({
    url: `/user/packages/${id}/suspend`,
    method: 'post'
  })
}

/**
 * 恢复套餐
 */
export function resumePackage(id: number) {
  return request({
    url: `/user/packages/${id}/resume`,
    method: 'post'
  })
}
