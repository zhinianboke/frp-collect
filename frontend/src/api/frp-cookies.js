/**
 * FRP Cookies管理API - 修复版本
 */
import request from '@/api/request'

/**
 * 获取指定服务器的FRP cookies
 * @param {number} serverId - 服务器ID
 * @returns {Promise} API响应
 */
export function getServerCookies(serverId) {
  return request({
    url: `/frp-cookies/servers/${serverId}/cookies`,
    method: 'post'
  })
}

/**
 * 清除指定服务器的cookies缓存
 * @param {number} serverId - 服务器ID
 * @returns {Promise} API响应
 */
export function clearServerCookies(serverId) {
  return request({
    url: `/frp-cookies/servers/${serverId}/cookies`,
    method: 'delete'
  })
}

/**
 * 强制刷新指定服务器的cookies
 * @param {number} serverId - 服务器ID
 * @returns {Promise} API响应
 */
export function refreshServerCookies(serverId) {
  return request({
    url: `/frp-cookies/servers/${serverId}/cookies/refresh`,
    method: 'post'
  })
}

/**
 * 测试指定服务器的cookies是否有效
 * @param {number} serverId - 服务器ID
 * @returns {Promise} API响应
 */
export function testServerCookies(serverId) {
  return request({
    url: `/frp-cookies/servers/${serverId}/cookies/test`,
    method: 'get'
  })
}

/**
 * 获取指定服务器的FRP链接列表
 * @param {number} serverId - 服务器ID
 * @param {string} protocol - 协议类型 (tcp, udp, http, https)
 * @param {number} packageId - 可选：套餐ID，用于过滤只显示该套餐的链接
 * @returns {Promise} API响应
 */
export function getServerLinks(serverId, protocol, packageId = null) {
  const params = {}
  if (packageId) {
    params.package_id = packageId
  }
  
  return request({
    url: `/frp-cookies/servers/${serverId}/links/${protocol}`,
    method: 'get',
    params
  })
}
