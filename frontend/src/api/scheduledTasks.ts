/**
 * 定时任务管理API
 */
import request from './request'

// 任务状态枚举
export enum TaskStatus {
  ENABLED = 'ENABLED',
  DISABLED = 'DISABLED',
  RUNNING = 'RUNNING',
  ERROR = 'ERROR'
}

// 任务类型枚举
export enum TaskType {
  DELETE_EXPIRED_CHANNELS = 'DELETE_EXPIRED_CHANNELS',
  UPDATE_EXPIRED_PACKAGES = 'UPDATE_EXPIRED_PACKAGES',
  CLEANUP_TEMP_FILES = 'CLEANUP_TEMP_FILES',
  BACKUP_DATABASE = 'BACKUP_DATABASE'
}

// 定时任务接口
export interface ScheduledTask {
  id: number
  name: string
  task_type: TaskType
  description: string
  cron_expression: string
  status: TaskStatus
  total_runs: number
  success_runs: number
  failed_runs: number
  last_run_at?: string
  last_run_status?: string
  last_run_duration?: number
  next_run_at?: string
  created_at: string
  updated_at: string
}

// 任务详情接口
export interface TaskDetail extends ScheduledTask {
  config: Record<string, any>
  last_run_result?: any
  statistics?: {
    task_info: any
    recent_logs: TaskExecutionLog[]
  }
}

// 任务执行日志接口
export interface TaskExecutionLog {
  id: number
  started_at: string
  finished_at?: string
  duration?: number
  status: string
  processed_count: number
  success_count: number
  failed_count: number
  error_message?: string
}

// 创建任务请求
export interface CreateTaskRequest {
  name: string
  task_type: TaskType
  description?: string
  cron_expression: string
  config?: Record<string, any>
}

// 更新任务请求
export interface UpdateTaskRequest {
  name?: string
  description?: string
  cron_expression?: string
  status?: TaskStatus
  config?: Record<string, any>
}

// 定时任务API
export const scheduledTasksApi = {
  // 获取任务列表
  getTasks(params?: {
    page?: number
    page_size?: number
    status?: TaskStatus
    task_type?: TaskType
  }) {
    return request.get('/scheduled-tasks', { params })
  },

  // 创建任务
  createTask(data: CreateTaskRequest) {
    return request.post('/scheduled-tasks', data)
  },

  // 获取任务详情
  getTask(taskId: number) {
    return request.get(`/scheduled-tasks/${taskId}`)
  },

  // 更新任务
  updateTask(taskId: number, data: UpdateTaskRequest) {
    return request.put(`/scheduled-tasks/${taskId}`, data)
  },

  // 删除任务
  deleteTask(taskId: number) {
    return request.delete(`/scheduled-tasks/${taskId}`)
  },

  // 手动执行任务
  executeTask(taskId: number) {
    return request.post(`/scheduled-tasks/${taskId}/execute`)
  },

  // 启用任务
  enableTask(taskId: number) {
    return request.post(`/scheduled-tasks/${taskId}/enable`)
  },

  // 停用任务
  disableTask(taskId: number) {
    return request.post(`/scheduled-tasks/${taskId}/disable`)
  }
}
