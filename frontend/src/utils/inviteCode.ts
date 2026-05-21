/**
 * 邀请码工具函数
 */

const INVITE_CODE_KEY = 'invite_code'

/**
 * 从URL中获取邀请码参数
 */
export const getInviteCodeFromUrl = (): string | null => {
  const urlParams = new URLSearchParams(window.location.search)
  return urlParams.get('invitecode')
}

/**
 * 将邀请码存储到浏览器
 */
export const saveInviteCodeToStorage = (inviteCode: string): void => {
  if (inviteCode) {
    localStorage.setItem(INVITE_CODE_KEY, inviteCode)
  }
}

/**
 * 从浏览器获取邀请码
 */
export const getInviteCodeFromStorage = (): string | null => {
  return localStorage.getItem(INVITE_CODE_KEY)
}

/**
 * 清除浏览器中的邀请码
 */
export const clearInviteCodeFromStorage = (): void => {
  localStorage.removeItem(INVITE_CODE_KEY)
}

/**
 * 检查并处理URL中的邀请码
 * 如果URL中有邀请码，则存储到浏览器
 */
export const handleInviteCodeFromUrl = (): void => {
  const inviteCode = getInviteCodeFromUrl()
  if (inviteCode) {
    saveInviteCodeToStorage(inviteCode)
  }
}

/**
 * 构建带邀请码的URL
 * @param path 路径
 * @param inviteCode 邀请码（可选，如果不传则从存储中获取）
 */
export const buildUrlWithInviteCode = (path: string, inviteCode?: string): string => {
  const code = inviteCode || getInviteCodeFromStorage()
  if (code) {
    const separator = path.includes('?') ? '&' : '?'
    return `${path}${separator}invitecode=${code}`
  }
  return path
}

/**
 * 获取当前有效的邀请码
 * 优先从URL获取，其次从存储获取
 */
export const getCurrentInviteCode = (): string | null => {
  return getInviteCodeFromUrl() || getInviteCodeFromStorage()
}

/**
 * 检查是否存在邀请码
 */
export const hasInviteCode = (): boolean => {
  return !!getCurrentInviteCode()
}
