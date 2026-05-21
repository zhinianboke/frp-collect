import { request } from './request'

// 闲鱼自动回复安装相关API接口
export const xianyuInstallApi = {
  // 测试SSH连接
  testSSH(data: {
    host: string
    port: number
    username: string
    password: string
  }) {
    return request.post('/xianyu-install/test-ssh', data)
  },

  // 一键安装闲鱼自动回复
  installXianyu(data: {
    host: string
    port: number
    username: string
    password: string
    install_path?: string
  }) {
    return request.post('/xianyu-install/install', data)
  },

  // 获取安装日志
  getInstallLogs(installId: string) {
    return request.get(`/xianyu-install/logs/${installId}`)
  },

  // 获取实时日志流
  getLogStream(installId: string) {
    const baseURL = import.meta.env.VITE_API_BASE_URL || window.location.origin
    return `${baseURL}/api/v1/xianyu-install/logs/${installId}/stream`
  }
}
