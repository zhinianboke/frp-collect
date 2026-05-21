/**
 * 系统监控相关API
 */
import request from './request'

// 获取系统信息
export function getSystemInfo() {
  return request({
    url: '/monitor/system',
    method: 'get'
  })
}

// 获取服务状态
export function getServiceStatus() {
  return request({
    url: '/monitor/services',
    method: 'get'
  })
}

// 获取服务器状态
export function getServersStatus() {
  return request({
    url: '/monitor/servers',
    method: 'get'
  })
}

// 检查指定服务器状态
export function checkServerStatus(serverId) {
  return request({
    url: `/monitor/servers/${serverId}/check`,
    method: 'post'
  })
}

// 获取服务器统计信息
export function getServerStatistics(serverId, hours = 24) {
  return request({
    url: `/monitor/servers/${serverId}/statistics`,
    method: 'get',
    params: { hours }
  })
}

// 获取系统告警
export function getAlerts() {
  return request({
    url: '/monitor/alerts',
    method: 'get'
  })
}

// 获取仪表板数据
export function getDashboardData() {
  return request({
    url: '/monitor/dashboard',
    method: 'get'
  })
}

// 健康检查
export function healthCheck() {
  return request({
    url: '/monitor/health',
    method: 'get'
  })
}
