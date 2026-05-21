import axios from 'axios'
import type { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import router from '@/router'
import Cookies from 'js-cookie'

// 创建axios实例 - 使用相对路径，通过 Vite 代理转发到后端
const service: AxiosInstance = axios.create({
  baseURL: '/api/v1',
  timeout: 60000, // 超时时间：60秒（1分钟）
  headers: {
    'Content-Type': 'application/json',
  },
})

// 请求拦截器
service.interceptors.request.use(
  (config: AxiosRequestConfig) => {
    // 添加认证token
    const token = Cookies.get('token')
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`
    }

    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  (response: AxiosResponse) => {
    const { data } = response

    // 如果是文件下载，直接返回
    if (response.config.responseType === 'blob') {
      return response
    }

    // 检查业务状态码（旧格式兼容）
    if (data.code !== undefined && data.code !== 200) {
      ElMessage.error(data.message || '请求失败')
      return Promise.reject(new Error(data.message || '请求失败'))
    }

    // 检查新的统一响应格式
    if (data.success === false) {
      // 不在这里显示错误消息，让具体的页面组件处理
      // 这样可以避免重复显示错误消息，并允许页面组件自定义错误处理逻辑
      return data
    }

    return data
  },
  async (error) => {
    const { response } = error
    
    if (response) {
      const { status, data } = response
      
      switch (status) {
        case 401:
          // 如果是登录接口，显示具体错误信息
          if (error.config?.url?.includes('/auth/login')) {
            ElMessage.error(data.detail || '用户名或密码错误')
          } else {
            // 其他接口的401错误，清除登录状态并跳转到登录页
            ElMessage.error('登录已过期，请重新登录')
            const authStore = useAuthStore()
            await authStore.logout()
            router.push('/login')
          }
          break
          
        case 403:
          ElMessage.error('没有权限访问该资源')
          break
          
        case 404:
          ElMessage.error('请求的资源不存在')
          break
          
        case 400:
          // 业务逻辑错误（如端口被占用）
          ElMessage.error(data.detail || data.message || '请求参数错误')
          break

        case 422:
          // 表单验证错误
          if (data.detail && Array.isArray(data.detail)) {
            const errorMsg = data.detail.map((item: any) => item.msg).join(', ')
            ElMessage.error(errorMsg)
          } else {
            ElMessage.error(data.detail || data.message || '请求参数错误')
          }
          break

        case 500:
          ElMessage.error('服务器内部错误')
          break

        default:
          ElMessage.error(data.detail || data.message || `请求失败 (${status})`)
      }
    } else if (error.code === 'ECONNABORTED') {
      ElMessage.error('请求超时，请稍后重试')
    } else if (error.message === 'Network Error') {
      ElMessage.error('网络连接失败，请检查网络')
    } else {
      ElMessage.error('请求失败，请稍后重试')
    }
    
    return Promise.reject(error)
  }
)

// 通用请求方法
export const request = {
  get<T = any>(url: string, config?: AxiosRequestConfig): Promise<T> {
    return service.get(url, config)
  },
  
  post<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    return service.post(url, data, config)
  },
  
  put<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    return service.put(url, data, config)
  },
  
  delete<T = any>(url: string, config?: AxiosRequestConfig): Promise<T> {
    return service.delete(url, config)
  },
  
  patch<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    return service.patch(url, data, config)
  },
}

export default service
