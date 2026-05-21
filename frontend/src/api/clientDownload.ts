import { request } from './request'

// 客户端下载相关API接口
export const clientDownloadApi = {
  // 下载客户端配置包
  downloadClient(packageId: number, clientType: string) {
    return request.post(`/client/download/${packageId}`, null, {
      params: { client_type: clientType },
      responseType: 'blob'
    })
  }
}
