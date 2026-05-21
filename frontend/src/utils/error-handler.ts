/**
 * 统一错误处理工具
 */

/**
 * 统一响应格式接口
 */
export interface UnifiedResponse<T = any> {
  success?: boolean
  message?: string
  data?: T
  [key: string]: any
}

/**
 * 提取API响应中的错误信息
 * 兼容新的统一响应格式和旧的HTTP错误格式
 */
export function extractErrorMessage(error: any, defaultMessage: string = '操作失败'): string {
  // 如果error本身就是一个响应对象且包含success字段（新格式）
  if (error && typeof error === 'object' && error.success === false) {
    return error.message || defaultMessage
  }

  // 如果是axios错误对象
  if (error && error.response) {
    const { data } = error.response
    
    // 检查新的统一响应格式
    if (data && typeof data === 'object' && data.success === false) {
      return data.message || defaultMessage
    }
    
    // 兼容旧的错误格式
    if (data) {
      return data.detail || data.message || defaultMessage
    }
  }

  // 如果是网络错误或其他错误
  if (error && error.message) {
    return error.message
  }

  return defaultMessage
}

/**
 * 检查API响应是否成功
 * 兼容新的统一响应格式和旧的HTTP状态码
 */
export function isApiSuccess(response: any): boolean {
  // 检查新的统一响应格式
  if (response && typeof response === 'object' && response.success !== undefined) {
    return response.success === true
  }

  // 如果没有success字段，认为是成功的（兼容旧格式）
  return true
}

/**
 * 处理API调用，统一错误处理
 * @param apiCall API调用函数
 * @param defaultErrorMessage 默认错误消息
 * @returns Promise<{success: boolean, data?: any, message?: string}>
 */
export async function handleApiCall<T = any>(
  apiCall: () => Promise<T>,
  defaultErrorMessage: string = '操作失败'
): Promise<{success: boolean, data?: T, message?: string}> {
  try {
    const response = await apiCall()

    // 检查是否是新的统一响应格式
    if (response && typeof response === 'object' && response.success !== undefined) {
      return {
        success: response.success,
        data: response.success ? response : undefined,
        message: response.message
      }
    }

    // 旧格式，认为成功
    return {
      success: true,
      data: response,
      message: undefined
    }
  } catch (error) {
    return {
      success: false,
      data: undefined,
      message: extractErrorMessage(error, defaultErrorMessage)
    }
  }
}

/**
 * 处理可能返回统一响应格式的API调用
 * 如果API返回{success: false, message: "..."}，则抛出错误让调用者处理
 * @param apiCall API调用函数
 * @returns Promise<T> 成功时返回数据，失败时抛出包含错误信息的Error
 */
export async function handleApiResponse<T = any>(apiCall: () => Promise<T>): Promise<T> {
  const response = await apiCall()

  // 检查是否是新的统一响应格式且失败
  if (response && typeof response === 'object' && response.success === false) {
    throw new Error(response.message || '操作失败')
  }

  return response
}
