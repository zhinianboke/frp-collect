// 通用类型定义

export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
}

export interface PaginationQuery {
  page?: number
  page_size?: number
}

export interface PaginationResponse<T = any> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface SelectOption {
  label: string
  value: string | number
}

export interface MenuItem {
  path: string
  title: string
  icon?: string
  children?: MenuItem[]
  disabled?: boolean
  roles?: string[]
}

export interface BreadcrumbItem {
  path: string
  title: string
}

export interface TableColumn {
  prop: string
  label: string
  width?: string | number
  minWidth?: string | number
  fixed?: boolean | string
  sortable?: boolean
  formatter?: (row: any, column: any, cellValue: any, index: number) => string
}

export interface FormRule {
  required?: boolean
  message?: string
  trigger?: string | string[]
  min?: number
  max?: number
  len?: number
  pattern?: RegExp
  validator?: (rule: any, value: any, callback: any) => void
}

export interface DialogConfig {
  title: string
  width?: string
  fullscreen?: boolean
  modal?: boolean
  closeOnClickModal?: boolean
  closeOnPressEscape?: boolean
  showClose?: boolean
}

export interface UploadConfig {
  action: string
  headers?: Record<string, string>
  data?: Record<string, any>
  name?: string
  multiple?: boolean
  accept?: string
  limit?: number
  fileSize?: number
}

// 主题配置
export interface ThemeConfig {
  name: string
  label: string
  primary: string
  isDark?: boolean
  gradient?: string
}

// 统计卡片数据
export interface StatCard {
  title: string
  value: string | number
  icon: string
  color: string
  trend?: {
    value: number
    isUp: boolean
  }
}

// 图表配置
export interface ChartOption {
  title?: any
  tooltip?: any
  legend?: any
  xAxis?: any
  yAxis?: any
  series?: any[]
  grid?: any
  color?: string[]
}

// 活动记录
export interface ActivityRecord {
  id: number
  description: string
  time: string
  type: 'primary' | 'success' | 'warning' | 'danger' | 'info'
  user?: string
  ip?: string
}
