import { defineStore } from 'pinia'
import { ref } from 'vue'

// 主题类型定义
export interface ThemeConfig {
  name: string
  label: string
  primary: string
  isDark?: boolean
  gradient?: string
}

// 预定义主题
export const themes: ThemeConfig[] = [
  {
    name: 'default',
    label: '默认蓝色',
    primary: '#409EFF',
  },
  {
    name: 'green',
    label: '清新绿色',
    primary: '#67C23A',
  },
  {
    name: 'purple',
    label: '优雅紫色',
    primary: '#9C27B0',
  },
  {
    name: 'orange',
    label: '活力橙色',
    primary: '#FF9800',
  },
  {
    name: 'dark',
    label: '深色主题',
    primary: '#409EFF',
    isDark: true,
  },
  {
    name: 'sunrise',
    label: '日出渐变',
    primary: '#FF6B35',
    gradient: 'linear-gradient(135deg, #FF6B35 0%, #F7931E 100%)',
  },
  {
    name: 'ocean',
    label: '海洋渐变',
    primary: '#1E88E5',
    gradient: 'linear-gradient(135deg, #1E88E5 0%, #42A5F5 100%)',
  },
  {
    name: 'sakura',
    label: '樱花渐变',
    primary: '#E91E63',
    gradient: 'linear-gradient(135deg, #E91E63 0%, #F8BBD9 100%)',
  },
  {
    name: 'forest',
    label: '森林渐变',
    primary: '#4CAF50',
    gradient: 'linear-gradient(135deg, #2E7D32 0%, #4CAF50 100%)',
  },
  {
    name: 'starry',
    label: '星空渐变',
    primary: '#673AB7',
    gradient: 'linear-gradient(135deg, #673AB7 0%, #3F51B5 100%)',
  },
  {
    name: 'flame',
    label: '火焰渐变',
    primary: '#FF5722',
    gradient: 'linear-gradient(135deg, #FF5722 0%, #FF9800 100%)',
  },
]

export const useThemeStore = defineStore('theme', () => {
  // 当前主题
  const currentTheme = ref<string>('default')
  
  // 获取当前主题配置
  const getCurrentThemeConfig = (): ThemeConfig => {
    return themes.find(theme => theme.name === currentTheme.value) || themes[0]
  }

  // 设置主题
  const setTheme = (themeName: string): void => {
    const theme = themes.find(t => t.name === themeName)
    if (!theme) return

    currentTheme.value = themeName
    
    // 保存到本地存储
    localStorage.setItem('theme', themeName)
    
    // 应用主题
    applyTheme(theme)
  }

  // 应用主题
  const applyTheme = (theme: ThemeConfig): void => {
    const root = document.documentElement
    
    // 设置主色调
    root.style.setProperty('--el-color-primary', theme.primary)
    
    // 设置渐变背景（如果有）
    if (theme.gradient) {
      root.style.setProperty('--theme-gradient', theme.gradient)
    } else {
      root.style.removeProperty('--theme-gradient')
    }
    
    // 设置暗色模式
    if (theme.isDark) {
      document.documentElement.classList.add('dark')
    } else {
      document.documentElement.classList.remove('dark')
    }
    
    // 生成主题色调变化
    generateThemeColors(theme.primary)
  }

  // 生成主题色调变化
  const generateThemeColors = (primaryColor: string): void => {
    const root = document.documentElement
    
    // 这里可以根据主色调生成不同深浅的颜色
    // 简化版本，实际项目中可以使用更复杂的颜色计算
    const colors = [
      { name: '--el-color-primary-light-1', opacity: 0.1 },
      { name: '--el-color-primary-light-2', opacity: 0.2 },
      { name: '--el-color-primary-light-3', opacity: 0.3 },
      { name: '--el-color-primary-light-4', opacity: 0.4 },
      { name: '--el-color-primary-light-5', opacity: 0.5 },
      { name: '--el-color-primary-light-6', opacity: 0.6 },
      { name: '--el-color-primary-light-7', opacity: 0.7 },
      { name: '--el-color-primary-light-8', opacity: 0.8 },
      { name: '--el-color-primary-light-9', opacity: 0.9 },
    ]
    
    colors.forEach(color => {
      root.style.setProperty(color.name, `${primaryColor}${Math.round(color.opacity * 255).toString(16).padStart(2, '0')}`)
    })
  }

  // 初始化主题
  const initTheme = (): void => {
    const savedTheme = localStorage.getItem('theme') || 'default'
    setTheme(savedTheme)
  }

  // 切换暗色模式
  const toggleDarkMode = (): void => {
    const currentConfig = getCurrentThemeConfig()
    if (currentConfig.isDark) {
      setTheme('default')
    } else {
      setTheme('dark')
    }
  }

  return {
    currentTheme,
    themes,
    getCurrentThemeConfig,
    setTheme,
    initTheme,
    toggleDarkMode,
  }
})
