import request from './request'

// 代理服务器相关API

/**
 * 获取可对接的服务器列表（货源管理）
 */
export function getAvailableProxyServers(params?: any) {
  return request({
    url: '/proxy-servers/available',
    method: 'get',
    params
  })
}

/**
 * 对接服务器
 */
export function connectProxyServer(data: any) {
  return request({
    url: '/proxy-servers/',
    method: 'post',
    data
  })
}

/**
 * 获取用户的代理服务器列表
 */
export function getUserProxyServers(params?: any) {
  return request({
    url: '/proxy-servers',
    method: 'get',
    params
  })
}

/**
 * 删除代理服务器
 */
export function deleteProxyServer(id: number) {
  return request({
    url: `/proxy-servers/${id}`,
    method: 'delete'
  })
}
