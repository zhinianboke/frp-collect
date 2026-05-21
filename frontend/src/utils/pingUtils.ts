/**
 * 统一的延迟测试工具
 */
import request from '@/api/request'

export interface PingResult {
  avg: number
  min: number
  max: number
  loss: number
  status: 'success' | 'failed' | 'timeout' | 'error'
  error?: string
}

export interface PingOptions {
  timeout?: number
  retries?: number
}

/**
 * 测试服务器延迟
 * @param serverId 服务器ID
 * @param options 测试选项
 * @returns Promise<PingResult>
 */
export async function pingServer(serverId: number, options: PingOptions = {}): Promise<PingResult> {
  try {
    console.log(`🔍 开始延迟测试: 服务器 ${serverId}`)
    
    const response = await request({
      url: `/servers/${serverId}/ping`,
      method: 'post',
      timeout: options.timeout || 10000
    })
    
    console.log(`✅ 延迟测试完成: 服务器 ${serverId}`, response)
    
    return response as PingResult
  } catch (error: any) {
    console.error(`❌ 延迟测试失败: 服务器 ${serverId}`, error)
    
    return {
      avg: -1,
      min: -1,
      max: -1,
      loss: 100,
      status: 'error',
      error: error.message || '延迟测试失败'
    }
  }
}

/**
 * 批量测试多个服务器延迟
 * @param serverIds 服务器ID数组
 * @param options 测试选项
 * @returns Promise<Map<number, PingResult>>
 */
export async function pingMultipleServers(
  serverIds: number[], 
  options: PingOptions = {}
): Promise<Map<number, PingResult>> {
  const results = new Map<number, PingResult>()
  
  // 并发测试所有服务器
  const promises = serverIds.map(async (serverId) => {
    const result = await pingServer(serverId, options)
    results.set(serverId, result)
    return { serverId, result }
  })
  
  await Promise.allSettled(promises)
  
  return results
}

/**
 * 获取延迟状态文本
 * @param ping 延迟值(ms)
 * @returns 状态文本
 */
export function getPingStatus(ping: number): string {
  if (ping < 0) return '失败'
  if (ping < 50) return '优秀'
  if (ping < 100) return '良好'
  if (ping < 200) return '一般'
  return '较差'
}

/**
 * 获取延迟状态类型
 * @param ping 延迟值(ms)
 * @returns Element Plus tag类型
 */
export function getPingTagType(ping: number): 'success' | 'warning' | 'danger' | 'info' {
  if (ping < 0) return 'danger'
  if (ping < 50) return 'success'
  if (ping < 100) return 'success'
  if (ping < 200) return 'warning'
  return 'danger'
}

/**
 * 获取延迟CSS类名
 * @param ping 延迟值(ms)
 * @returns CSS类名
 */
export function getPingClass(ping: number): string {
  if (ping < 0) return 'ping-failed'
  if (ping < 50) return 'ping-excellent'
  if (ping < 100) return 'ping-good'
  if (ping < 200) return 'ping-fair'
  return 'ping-poor'
}

/**
 * 格式化延迟显示
 * @param ping 延迟值(ms)
 * @returns 格式化后的字符串
 */
export function formatPing(ping: number): string {
  if (ping < 0) return '测试失败'
  return `${ping}ms`
}

/**
 * 延迟测试Hook
 * @returns 延迟测试相关的响应式数据和方法
 */
export function usePing() {
  const pingLoading = ref(false)
  const pingResult = ref<PingResult | null>(null)
  
  const startPingTest = async (serverId: number, options?: PingOptions) => {
    pingLoading.value = true
    pingResult.value = null
    
    try {
      const result = await pingServer(serverId, options)
      pingResult.value = result
      return result
    } finally {
      pingLoading.value = false
    }
  }
  
  const resetPingResult = () => {
    pingResult.value = null
    pingLoading.value = false
  }
  
  return {
    pingLoading: readonly(pingLoading),
    pingResult: readonly(pingResult),
    startPingTest,
    resetPingResult,
    getPingStatus,
    getPingTagType,
    getPingClass,
    formatPing
  }
}

// Vue 3 Composition API imports
import { ref, readonly } from 'vue'
