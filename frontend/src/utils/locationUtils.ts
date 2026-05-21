/**
 * 服务器位置相关工具函数
 */

// 位置代码到显示名称的映射
export const locationCodeToName: Record<string, string> = {
  'cn_hk': '中国香港',
  'cn_tw': '中国台湾',
  'cn_mainland': '中国大陆',
  'sg': '新加坡',
  'jp': '日本',
  'kr': '韩国',
  'us_west': '美国西部',
  'us_east': '美国东部',
  'eu_london': '英国伦敦',
  'eu_frankfurt': '德国法兰克福',
  'au': '澳大利亚',
  'ca': '加拿大',
  'in': '印度',
  'th': '泰国',
  'my': '马来西亚',
  'ph': '菲律宾',
  'vn': '越南',
  'id': '印度尼西亚',
  'br': '巴西',
  'ru': '俄罗斯'
}

// 显示名称到位置代码的映射
export const locationNameToCode: Record<string, string> = Object.fromEntries(
  Object.entries(locationCodeToName).map(([code, name]) => [name, code])
)

/**
 * 根据位置代码获取显示名称
 * @param code 位置代码
 * @returns 显示名称
 */
export function getLocationName(code: string): string {
  return locationCodeToName[code] || code
}

/**
 * 根据显示名称获取位置代码
 * @param name 显示名称
 * @returns 位置代码
 */
export function getLocationCode(name: string): string {
  return locationNameToCode[name] || name
}

/**
 * 获取位置标签类型（用于Element Plus的tag组件）
 * @param location 位置代码或显示名称
 * @returns 标签类型
 */
export function getLocationTagType(location: string): string {
  if (!location) return 'info'

  // 先转换为显示名称
  const displayName = getLocationName(location)

  const typeMap: Record<string, string> = {
    '中国大陆': 'success',
    '中国香港': 'success',
    '中国台湾': 'success',
    '新加坡': 'warning',
    '日本': 'danger',
    '韩国': 'danger',
    '美国西部': 'info',
    '美国东部': 'info',
    '英国伦敦': 'warning',
    '德国法兰克福': 'warning',
    '澳大利亚': 'info',
    '加拿大': 'info',
    '印度': 'warning',
    '泰国': 'success',
    '马来西亚': 'success',
    '菲律宾': 'success',
    '越南': 'success',
    '印度尼西亚': 'success',
    '巴西': 'info',
    '俄罗斯': 'danger'
  }

  // 精确匹配
  if (typeMap[displayName]) {
    return typeMap[displayName]
  }

  // 模糊匹配
  for (const [key, value] of Object.entries(typeMap)) {
    if (displayName.includes(key) || key.includes(displayName)) {
      return value
    }
  }

  return 'info'
}

/**
 * 根据位置估算网络延迟
 * @param location 位置代码或显示名称
 * @returns 估算延迟(ms)
 */
export function estimateLatency(location: string): number {
  if (!location) return 50

  // 先转换为显示名称
  const displayName = getLocationName(location)

  if (displayName.includes('香港') || displayName.includes('台湾')) {
    return Math.round(20 + Math.random() * 30) // 20-50ms
  } else if (displayName.includes('新加坡') || displayName.includes('日本')) {
    return Math.round(40 + Math.random() * 40) // 40-80ms
  } else if (displayName.includes('美国') || displayName.includes('欧洲') || displayName.includes('英国') || displayName.includes('德国')) {
    return Math.round(150 + Math.random() * 100) // 150-250ms
  } else if (displayName.includes('大陆') || displayName.includes('中国')) {
    return Math.round(10 + Math.random() * 20) // 10-30ms
  } else {
    return Math.round(30 + Math.random() * 50) // 30-80ms
  }
}
