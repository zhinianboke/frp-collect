/**
 * 用户管理API
 */
import request from './request'

// 获取用户列表
export const getUsers = (params?: any) => {
  return request({
    url: '/users',
    method: 'get',
    params
  })
}

// 获取用户详情
export const getUserDetail = (id: number) => {
  return request({
    url: `/users/${id}`,
    method: 'get'
  })
}

// 创建用户
export const createUser = (data: any) => {
  return request({
    url: '/users',
    method: 'post',
    data
  })
}

// 更新用户
export const updateUser = (id: number, data: any) => {
  return request({
    url: `/users/${id}`,
    method: 'put',
    data
  })
}

// 删除用户
export const deleteUser = (id: number) => {
  return request({
    url: `/users/${id}`,
    method: 'delete'
  })
}

// 切换用户状态
export const toggleUserStatus = (id: number, status: string) => {
  return request({
    url: `/users/${id}/status`,
    method: 'patch',
    data: { status }
  })
}

// 重置用户密码
export const resetUserPassword = (id: number, data: any) => {
  return request({
    url: `/users/${id}/reset-password`,
    method: 'post',
    data
  })
}

// 获取用户统计
export const getUserStats = () => {
  return request({
    url: '/users/stats',
    method: 'get'
  })
}

// 调整用户余额
export const updateUserBalance = (id: number, data: any) => {
  return request({
    url: `/users/${id}/balance`,
    method: 'post',
    data
  })
}

// 批量操作用户
export const batchUpdateUsers = (data: any) => {
  return request({
    url: '/users/batch',
    method: 'patch',
    data
  })
}

// 获取管理员名下的用户列表
export const getManagedUsers = (params?: any) => {
  return request({
    url: '/users/managed-users',
    method: 'get',
    params
  })
}

// 获取管理员名下用户的统计信息
export const getManagedUsersStats = () => {
  return request({
    url: '/users/managed-users/stats',
    method: 'get'
  })
}

// 获取指定用户的FRP配置信息
export const getUserFrpConfigs = (userId: number) => {
  return request({
    url: `/users/${userId}/frp-configs`,
    method: 'get'
  })
}

// 修改套餐的通道上限
export const updateFrpConfigMaxTunnels = (userId: number, configId: number, maxTunnels: number) => {
  return request({
    url: `/users/${userId}/frp-configs/${configId}/max-tunnels`,
    method: 'patch',
    params: { max_tunnels: maxTunnels }
  })
}

// 修改套餐的到期日
export const updateFrpConfigExpireDate = (userId: number, configId: number, expireDate: string) => {
  return request({
    url: `/users/${userId}/frp-configs/${configId}/expire-date`,
    method: 'patch',
    params: { expire_date: expireDate }
  })
}

// 获取指定用户的订单列表
export const getUserOrders = (userId: number) => {
  return request({
    url: `/users/${userId}/orders`,
    method: 'get'
  })
}

// 获取余额变动日志（管理员查看所有管理的用户）
export const getBalanceLogs = (params?: any) => {
  return request({
    url: '/users/balance-logs',
    method: 'get',
    params
  })
}