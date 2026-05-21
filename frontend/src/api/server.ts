import { request } from './request'

// 服务器相关API接口
export const serverApi = {
  // 获取服务器列表
  getServerList(params: {
    page?: number
    page_size?: number
    search?: string
    status?: string
    is_proxy?: boolean
  }) {
    return request.get('/servers', { params })
  },

  // 获取服务器详情
  getServerDetail(id: number) {
    return request.get(`/servers/${id}`)
  },

  // 创建服务器
  createServer(data: {
    name: string
    ip: string
    port?: number
    username: string
    password: string
    identifier: string
    domain?: string
    upload_bandwidth?: number
    download_bandwidth?: number
    location?: string
    description?: string
    is_proxy?: boolean
    cost_price?: number
    sale_price?: number
    frp_port?: number
    frp_token?: string
  }) {
    return request.post('/servers', data)
  },

  // 更新服务器
  updateServer(id: number, data: {
    name?: string
    ip?: string
    port?: number
    username?: string
    password?: string
    domain?: string
    upload_bandwidth?: number
    download_bandwidth?: number
    status?: string
    cost_price?: number
    sale_price?: number
    location?: string
    description?: string
    max_connections?: number
  }) {
    return request.put(`/servers/${id}`, data)
  },

  // 删除服务器
  deleteServer(id: number) {
    return request.delete(`/servers/${id}`)
  },

  // 获取服务器统计
  getServerStats() {
    return request.get('/servers/stats')
  },

  // 获取服务器监控信息
  getServerMonitor(id: number) {
    return request.get(`/servers/${id}/monitor`)
  },

  // 测试服务器连接
  testServerConnection(id: number) {
    return request.post(`/servers/${id}/test-connection`)
  }
}
