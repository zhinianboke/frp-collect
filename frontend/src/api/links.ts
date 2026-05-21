import request from '@/utils/request'

// 链接相关API

/**
 * 获取链接列表
 */
export function getLinks(type: string, params?: any) {
  return request({
    url: `/api/v1/links/${type}`,
    method: 'get',
    params
  })
}

/**
 * 创建链接
 */
export function createLink(type: string, data: any) {
  return request({
    url: `/api/v1/links/${type}`,
    method: 'post',
    data
  })
}

/**
 * 更新链接
 */
export function updateLink(type: string, id: number, data: any) {
  return request({
    url: `/api/v1/links/${type}/${id}`,
    method: 'put',
    data
  })
}

/**
 * 删除链接
 */
export function deleteLink(type: string, id: number) {
  return request({
    url: `/api/v1/links/${type}/${id}`,
    method: 'delete'
  })
}

/**
 * 获取链接详情
 */
export function getLinkDetail(type: string, id: number) {
  return request({
    url: `/api/v1/links/${type}/${id}`,
    method: 'get'
  })
}

/**
 * 切换链接状态
 */
export function toggleLinkStatus(type: string, id: number) {
  return request({
    url: `/api/v1/links/${type}/${id}/toggle`,
    method: 'post'
  })
}
