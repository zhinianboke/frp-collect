/**
 * 仪表板API
 */
import request from './request'

// 获取仪表板统计数据
export const getDashboardStats = () => {
  return request({
    url: '/dashboard/stats',
    method: 'get'
  })
}

// 获取订单趋势数据
export const getOrderTrends = (params?: any) => {
  return request({
    url: '/dashboard/order-trends',
    method: 'get',
    params
  })
}

// 获取服务器状态分布
export const getServerStatusDistribution = () => {
  return request({
    url: '/dashboard/server-status',
    method: 'get'
  })
}

// 获取最近活动
export const getRecentActivities = (params?: any) => {
  return request({
    url: '/dashboard/activities',
    method: 'get',
    params
  })
}

// 获取用户概览
export const getUserOverview = () => {
  return request({
    url: '/dashboard/user-overview',
    method: 'get'
  })
}
