// 服务器相关类型定义

export interface Server {
  id: number
  name: string
  ip: string
  port: number
  username: string
  password: string
  identifier: string
  domain?: string
  upload_bandwidth?: number
  download_bandwidth?: number
  location?: string
  status: ServerStatus
  is_proxy: boolean
  cost_price: number
  sale_price?: number
  price?: number
  description?: string
  max_connections: number
  frp_port: number
  frp_token?: string
  frp_dashboard_port?: number
  frp_dashboard_user?: string
  frp_dashboard_pwd?: string
  last_check_at?: string
  response_time?: number
  uptime?: number
  owner_id: number
  created_at: string
  updated_at: string
}

export enum ServerStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  MAINTENANCE = 'maintenance'
}

export interface ServerListQuery {
  page?: number
  page_size?: number
  search?: string
  status?: ServerStatus
  is_proxy?: boolean
  owner_id?: number
}

export interface ServerListResponse {
  items: Server[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface ServerCreateRequest {
  name: string
  ip: string
  port?: number
  username: string
  password: string
  identifier: string
  domain?: string
  upload_bandwidth?: number
  download_bandwidth?: number
  location?: string
  description?: string
  is_proxy?: boolean
  cost_price?: number
  sale_price?: number
  frp_port?: number
  frp_token?: string
}

export interface ServerUpdateRequest {
  name?: string
  ip?: string
  port?: number
  username?: string
  password?: string
  domain?: string
  upload_bandwidth?: number
  download_bandwidth?: number
  status?: ServerStatus
  cost_price?: number
  sale_price?: number
  location?: string
  description?: string
  max_connections?: number
}

export interface ServerStatsResponse {
  total_servers: number
  active_servers: number
  proxy_servers: number
  own_servers: number
  average_uptime: number
  total_bandwidth: number
}

export interface ServerMonitorResponse {
  server_id: number
  server_name: string
  status: string
  response_time?: number
  uptime?: number
  last_check_at?: string
  error_message?: string
}
