import request from '@/utils/request'

// 货源相关API

/**
 * 获取货源列表
 */
export function getSources(params?: any) {
  return request({
    url: '/sources',
    method: 'get',
    params
  })
}

/**
 * 创建货源
 */
export function createSource(data: any) {
  return request({
    url: '/sources',
    method: 'post',
    data
  })
}

/**
 * 更新货源
 */
export function updateSource(id: number, data: any) {
  return request({
    url: `/sources/${id}`,
    method: 'put',
    data
  })
}

/**
 * 删除货源
 */
export function deleteSource(id: number) {
  return request({
    url: `/sources/${id}`,
    method: 'delete'
  })
}

/**
 * 获取货源详情
 */
export function getSourceDetail(id: number) {
  return request({
    url: `/sources/${id}`,
    method: 'get'
  })
}

/**
 * 对接货源
 */
export function connectSource(id: number) {
  return request({
    url: `/sources/${id}/connect`,
    method: 'post'
  })
}
