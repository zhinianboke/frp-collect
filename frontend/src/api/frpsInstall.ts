import { request } from './request'

// FRPS安装相关API接口
export const frpsInstallApi = {
  // 测试SSH连接
  testSSH(data: {
    host: string
    port: number
    username: string
    password: string
  }) {
    return request.post('/frps-install/test-ssh', data)
  },

  // 一键安装FRPS
  installFRPS(data: {
    host: string
    port: number
    username: string
    password: string
    install_path?: string
  }) {
    return request.post('/frps-install/install', data)
  },

  // 获取安装日志
  getInstallLogs(installId: string) {
    return request.get(`/frps-install/logs/${installId}`)
  },

  // 获取实时日志流
  getLogStream(installId: string) {
    return `/api/v1/frps-install/logs/${installId}/stream`
  }
}
