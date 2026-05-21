import request from './request'

// 通道相关API

// 获取通道列表
export const getChannels = (packageCode: string) => {
  return request({
    url: '/channels',
    method: 'get',
    params: {
      package_code: packageCode
    }
  })
}

// 创建通道
export const createChannel = (data: any) => {
  return request({
    url: '/channels',
    method: 'post',
    data
  })
}

// 删除通道
export const deleteChannel = (channelId: number) => {
  return request({
    url: `/channels/${channelId}`,
    method: 'delete'
  })
}

// 更新通道
export const updateChannel = (channelId: number, data: any) => {
  return request({
    url: `/channels/${channelId}`,
    method: 'put',
    data
  })
}
