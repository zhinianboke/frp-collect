import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import 'element-plus/theme-chalk/index.css'
import './styles/accessibility.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

import App from './App.vue'
import router from './router'
// Vue开发工具修复（如果需要的话）
if (import.meta.env.DEV) {
  // 开发环境下的一些修复可以在这里添加
}

// 无障碍访问修复
// 基本的无障碍访问改进已通过CSS实现

// 确保 fetch API 可用
if (typeof globalThis.fetch === 'undefined') {
  console.warn('fetch API not available, using polyfill')
  // 简单的 fetch polyfill，使用 XMLHttpRequest
  globalThis.fetch = async (url: string, options: any = {}) => {
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest()
      xhr.open(options.method || 'GET', url)

      if (options.headers) {
        Object.keys(options.headers).forEach(key => {
          xhr.setRequestHeader(key, options.headers[key])
        })
      }

      xhr.onload = () => {
        resolve({
          ok: xhr.status >= 200 && xhr.status < 300,
          status: xhr.status,
          statusText: xhr.statusText,
          json: () => Promise.resolve(JSON.parse(xhr.responseText)),
          text: () => Promise.resolve(xhr.responseText)
        } as Response)
      }

      xhr.onerror = () => reject(new Error('Network error'))
      xhr.send(options.body)
    })
  }
}

// 创建应用实例
const app = createApp(App)

// 配置Vue应用以避免开发工具相关的警告
app.config.warnHandler = (msg, instance, trace) => {
  // 忽略 __proxyIdCheat__ 相关的警告
  if (msg.includes('__proxyIdCheat__')) {
    return
  }

  // 忽略 Element Plus 组件的非props属性继承警告
  if (msg.includes('Extraneous non-props attributes') &&
      msg.includes('could not be automatically inherited because component renders fragment or text or teleport root nodes')) {
    return
  }

  // 忽略 ElTag 组件的 type 属性验证警告
  if (msg.includes('Invalid prop: validation failed for prop "type"') &&
      msg.includes('Expected one of ["success", "info", "warning", "danger", ""]')) {
    return
  }

  // 忽略 ElTag 组件的自定义验证器警告
  if (msg.includes('Invalid prop: custom validator check failed for prop "type"') &&
      instance && instance.type && instance.type.name === 'ElTag') {
    return
  }

  // 忽略 el-text 组件解析失败的警告
  if (msg.includes('Failed to resolve component: el-text')) {
    return
  }

  // 其他警告正常显示
  console.warn(`[Vue warn]: ${msg}`, instance, trace)
}

// 注册Element Plus图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 使用插件
app.use(createPinia())
app.use(router)
app.use(ElementPlus, {
  locale: zhCn,
})

// 挂载应用
app.mount('#app')
