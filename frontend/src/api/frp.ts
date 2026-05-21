/**
 * FRP配置相关API
 */
import request from './request'

// 获取FRP配置列表
export const getFrpConfigs = (params?: any) => {
  return request({
    url: '/frp/configs',
    method: 'get',
    params
  })
}

// 获取FRP配置详情
export const getFrpConfigDetail = (id: number) => {
  return request({
    url: `/frp/configs/${id}`,
    method: 'get'
  })
}

// 创建FRP配置
export const createFrpConfig = (data: any) => {
  return request({
    url: '/frp/configs',
    method: 'post',
    data
  })
}

// 更新FRP配置
export const updateFrpConfig = (id: number, data: any) => {
  return request({
    url: `/frp/configs/${id}`,
    method: 'put',
    data
  })
}

// 删除FRP配置
export const deleteFrpConfig = (id: number) => {
  return request({
    url: `/frp/configs/${id}`,
    method: 'delete'
  })
}

// 切换FRP配置状态
export const toggleFrpConfigStatus = (id: number, status: string) => {
  return request({
    url: `/frp/configs/${id}/status`,
    method: 'patch',
    data: { status }
  })
}

// 获取服务器列表（用于配置选择）
export const getServers = (params?: any) => {
  return request({
    url: '/servers',
    method: 'get',
    params
  })
}

// 生成FRP配置文件
export const generateFrpConfig = (id: number) => {
  return request({
    url: `/frp/configs/${id}/generate`,
    method: 'get'
  })
}

// 创建测试FRP配置
export const createTestFrp = (data: {
  token: string
  server_id: number
  user_id: string
}) => {
  return request({
    url: '/frp-config/create-test-frp',
    method: 'post',
    data
  })
}

// 原有的FRP API（保持兼容性）
export const frpApi = {
  // 获取FRP配置列表
  getFrpConfigList(params: {
    page?: number
    page_size?: number
    status?: string
    server_id?: number
  }) {
    return request({
      url: '/frp-config',
      method: 'get',
      params
    })
  },

  // 获取FRP配置详情
  getFrpConfigDetail(id: number) {
    return request({
      url: `/frp-config/${id}`,
      method: 'get'
    })
  },

  // 创建FRP配置
  createFrpConfig(data: {
    server_id: number
    config_name?: string
    max_connections?: number
    bandwidth_limit?: number
  }) {
    return request({
      url: '/frp-config',
      method: 'post',
      data
    })
  },

  // 添加FRP端口
  addFrpPort(configId: number, data: {
    port: number
    protocol?: string
    description?: string
  }) {
    return request({
      url: `/frp-config/${configId}/ports`,
      method: 'post',
      data
    })
  },

  // 添加本地配置
  addLocalConfig(configId: number, data: {
    name: string
    local_ip: string
    local_port: number
    remote_port?: number
    protocol?: string
    custom_domain?: string
    subdomain?: string
    use_encryption?: boolean
    use_compression?: boolean
  }) {
    return request({
      url: `/frp-config/${configId}/local-configs`,
      method: 'post',
      data
    })
  },

  // 下载FRP配置文件
  downloadFrpConfig(id: number) {
    return request({
      url: `/frp-config/${id}/download`,
      method: 'get'
    })
  }
}
