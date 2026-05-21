/**
 * 服务器管理API
 */
import request from './request'

// 获取服务器列表
export const getServers = (params?: any) => {
  return request({
    url: '/servers',
    method: 'get',
    params
  })
}

// 获取服务器详情
export const getServerDetail = (id: number) => {
  return request({
    url: `/servers/${id}`,
    method: 'get'
  })
}

// 创建服务器
export const createServer = (data: any) => {
  return request({
    url: '/servers',
    method: 'post',
    data
  })
}

// 更新服务器
export const updateServer = (id: number, data: any) => {
  return request({
    url: `/servers/${id}`,
    method: 'put',
    data
  })
}

// 删除服务器
export const deleteServer = (id: number) => {
  return request({
    url: `/servers/${id}`,
    method: 'delete'
  })
}

// 切换服务器状态
export const toggleServerStatus = (id: number, status: string) => {
  return request({
    url: `/servers/${id}/status`,
    method: 'patch',
    data: { status }
  })
}

// 获取服务器监控数据
export const getServerMonitor = (id: number) => {
  return request({
    url: `/servers/${id}/monitor`,
    method: 'get'
  })
}

// 获取服务器统计信息
export const getServerStats = (params?: any) => {
  return request({
    url: '/servers/stats',
    method: 'get',
    params
  })
}

// 切换服务器上架/下架状态
export const toggleServerListing = (serverId: number) => {
  return request({
    url: `/servers/${serverId}/toggle-listing`,
    method: 'patch'
  })
}
