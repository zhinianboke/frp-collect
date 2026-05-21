/**
 * 个人中心API
 */
import request from './request'

// 获取个人信息
export const getProfile = () => {
  return request({
    url: '/profile',
    method: 'get'
  })
}

// 更新个人信息
export const updateProfile = (data: any) => {
  return request({
    url: '/profile',
    method: 'put',
    data
  })
}

// 修改密码
export const changePassword = (data: any) => {
  return request({
    url: '/profile/password',
    method: 'put',
    data
  })
}

// 上传头像
export const uploadAvatar = (file: File) => {
  const formData = new FormData()
  formData.append('avatar', file)

  return request({
    url: '/profile/avatar',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 重置用户Token
export const resetUserToken = () => {
  return request({
    url: '/profile/reset-token',
    method: 'post'
  })
}

// 获取余额记录
export const getBalanceRecords = (params?: any) => {
  return request({
    url: '/profile/balance-records',
    method: 'get',
    params
  })
}

// 创建充值订单
export const createRechargeOrder = (data: any) => {
  return request({
    url: '/profile/recharge',
    method: 'post',
    data
  })
}

// 获取操作日志
export const getOperationLogs = (params?: any) => {
  return request({
    url: '/profile/logs',
    method: 'get',
    params
  })
}

// 绑定邮箱
export const bindEmail = (data: any) => {
  return request({
    url: '/profile/bind-email',
    method: 'post',
    data
  })
}

// 绑定手机
export const bindPhone = (data: any) => {
  return request({
    url: '/profile/bind-phone',
    method: 'post',
    data
  })
}

// 获取安全设置
export const getSecuritySettings = () => {
  return request({
    url: '/profile/security',
    method: 'get'
  })
}

// 更新安全设置
export const updateSecuritySettings = (data: any) => {
  return request({
    url: '/profile/security',
    method: 'put',
    data
  })
}
