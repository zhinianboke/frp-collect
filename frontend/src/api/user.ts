import { request } from './request'

// 用户相关API接口
export const userApi = {
  // 获取用户列表
  getUserList(params: {
    page?: number
    page_size?: number
    search?: string
    role?: string
    status?: string
  }) {
    return request.get('/users', { params })
  },

  // 获取用户详情
  getUserDetail(id: number) {
    return request.get(`/users/${id}`)
  },

  // 创建用户
  createUser(data: {
    username: string
    email: string
    password: string
    role?: string
    balance?: number
  }) {
    return request.post('/users', data)
  },

  // 更新用户
  updateUser(id: number, data: {
    username?: string
    email?: string
    role?: string
    balance?: number
    status?: string
    phone?: string
  }) {
    return request.put(`/users/${id}`, data)
  },

  // 删除用户
  deleteUser(id: number) {
    return request.delete(`/users/${id}`)
  },

  // 更新用户余额
  updateUserBalance(id: number, data: {
    amount: number
    description?: string
  }) {
    return request.post(`/users/${id}/balance`, data)
  },

  // 获取用户统计
  getUserStats() {
    return request.get('/users/stats')
  }
}
