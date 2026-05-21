<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">定时任务管理</h1>
      <p class="page-description">管理系统定时任务，支持启用、停用和手动执行</p>
    </div>

    <!-- 操作栏 -->
    <div class="action-bar">
      <div class="action-left">
        <el-button type="primary" @click="showCreateDialog">
          <el-icon><Plus /></el-icon>
          新增任务
        </el-button>
      </div>
      <div class="action-right">
        <el-select v-model="filterForm.status" placeholder="任务状态" clearable style="width: 120px; margin-right: 10px">
          <el-option
            v-for="option in taskStatusOptions"
            :key="option.item_code"
            :label="option.item_value"
            :value="option.item_code"
          />
        </el-select>
        <el-select v-model="filterForm.task_type" placeholder="任务类型" clearable style="width: 150px; margin-right: 10px">
          <el-option
            v-for="option in taskTypeOptions"
            :key="option.item_code"
            :label="option.item_value"
            :value="option.item_code"
          />
        </el-select>
        <el-button type="primary" @click="loadTasks">
          <el-icon><Search /></el-icon>
          搜索
        </el-button>
        <el-button @click="resetFilter">重置</el-button>
      </div>
    </div>

    <!-- 任务列表 -->
    <el-table
      :data="taskList"
      v-loading="loading"
      style="width: 100%"
      @sort-change="handleSortChange"
    >
      <el-table-column prop="name" label="任务名称" min-width="150" />
      <el-table-column prop="task_type" label="任务类型" width="120">
        <template #default="{ row }">
          <el-tag :type="getTaskTypeTagType(row.task_type)">
            {{ getTaskTypeText(row.task_type) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="getStatusTagType(row.status)">
            {{ getStatusText(row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="cron_expression" label="Cron表达式" width="120" />
      <el-table-column label="执行统计" width="120">
        <template #default="{ row }">
          <div class="stats-info">
            <div>总计: {{ row.total_runs }}</div>
            <div>成功: <span class="success-count">{{ row.success_runs }}</span></div>
            <div>失败: <span class="error-count">{{ row.failed_runs }}</span></div>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="last_run_at" label="最后执行" width="150">
        <template #default="{ row }">
          <div v-if="row.last_run_at">
            <div>{{ formatDate(row.last_run_at) }}</div>
            <el-tag :type="getLastRunStatusTagType(row.last_run_status)" size="small">
              {{ row.last_run_status || '未知' }}
            </el-tag>
          </div>
          <span v-else class="text-muted">未执行</span>
        </template>
      </el-table-column>
      <el-table-column prop="next_run_at" label="下次执行" width="150">
        <template #default="{ row }">
          <span v-if="row.next_run_at">{{ formatDate(row.next_run_at) }}</span>
          <span v-else class="text-muted">未设置</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button
            type="primary"
            size="small"
            @click="handleViewDetail(row)"
          >
            详情
          </el-button>
          <el-button
            v-if="row.status === 'DISABLED'"
            type="success"
            size="small"
            @click="handleEnableTask(row)"
          >
            启用
          </el-button>
          <el-button
            v-else
            type="warning"
            size="small"
            @click="handleDisableTask(row)"
          >
            停用
          </el-button>
          <el-dropdown @command="(command) => handleDropdownCommand(command, row)">
            <el-button size="small">
              更多<el-icon class="el-icon--right"><arrow-down /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="execute">手动执行</el-dropdown-item>
                <el-dropdown-item command="edit">编辑</el-dropdown-item>
                <el-dropdown-item command="delete" divided>删除</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination-container">
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadTasks"
        @current-change="loadTasks"
      />
    </div>

    <!-- 创建/编辑任务对话框 -->
    <el-dialog
      v-model="taskDialogVisible"
      :title="isEditing ? '编辑任务' : '新增任务'"
      width="600px"
    >
      <el-form
        ref="taskFormRef"
        :model="taskForm"
        :rules="taskFormRules"
        label-width="100px"
      >
        <el-form-item label="任务名称" prop="name">
          <el-input v-model="taskForm.name" placeholder="请输入任务名称" />
        </el-form-item>
        <el-form-item label="任务类型" prop="task_type">
          <el-select v-model="taskForm.task_type" placeholder="请选择任务类型" style="width: 100%">
            <el-option
              v-for="option in taskTypeOptions"
              :key="option.item_code"
              :label="option.item_value"
              :value="option.item_code"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="Cron表达式" prop="cron_expression">
          <el-input v-model="taskForm.cron_expression" placeholder="如: 0 2 * * * (每天凌晨2点)" />
          <div class="form-tip">
            格式: 分 时 日 月 周，例如 "0 2 * * *" 表示每天凌晨2点执行
          </div>
        </el-form-item>
        <el-form-item label="任务描述">
          <el-input
            v-model="taskForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入任务描述"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="taskDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveTask" :loading="saving">
          {{ isEditing ? '更新' : '创建' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 任务详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="任务详情"
      width="800px"
    >
      <div v-if="selectedTask" class="task-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="任务名称">{{ selectedTask.name }}</el-descriptions-item>
          <el-descriptions-item label="任务类型">
            <el-tag :type="getTaskTypeTagType(selectedTask.task_type)">
              {{ getTaskTypeText(selectedTask.task_type) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusTagType(selectedTask.status)">
              {{ getStatusText(selectedTask.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="Cron表达式">{{ selectedTask.cron_expression }}</el-descriptions-item>
          <el-descriptions-item label="总执行次数">{{ selectedTask.total_runs }}</el-descriptions-item>
          <el-descriptions-item label="成功次数">
            <span class="success-count">{{ selectedTask.success_runs }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="失败次数">
            <span class="error-count">{{ selectedTask.failed_runs }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="最后执行">
            {{ selectedTask.last_run_at ? formatDate(selectedTask.last_run_at) : '未执行' }}
          </el-descriptions-item>
          <el-descriptions-item label="执行耗时">
            {{ selectedTask.last_run_duration ? `${selectedTask.last_run_duration}秒` : '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="下次执行">
            {{ selectedTask.next_run_at ? formatDate(selectedTask.next_run_at) : '未设置' }}
          </el-descriptions-item>
          <el-descriptions-item label="创建时间" :span="2">
            {{ formatDate(selectedTask.created_at) }}
          </el-descriptions-item>
          <el-descriptions-item label="任务描述" :span="2">
            {{ selectedTask.description || '无' }}
          </el-descriptions-item>
        </el-descriptions>

        <!-- 最后执行结果 -->
        <div v-if="selectedTask.last_run_result" class="execution-result">
          <h4>最后执行结果</h4>
          <el-card>
            <pre>{{ JSON.stringify(selectedTask.last_run_result, null, 2) }}</pre>
          </el-card>
        </div>

        <!-- 执行日志 -->
        <div v-if="selectedTask.statistics?.recent_logs?.length" class="execution-logs">
          <h4>最近执行日志</h4>
          <el-table :data="selectedTask.statistics.recent_logs" size="small">
            <el-table-column prop="started_at" label="开始时间" width="150">
              <template #default="{ row }">
                {{ formatDate(row.started_at) }}
              </template>
            </el-table-column>
            <el-table-column prop="duration" label="耗时" width="80">
              <template #default="{ row }">
                {{ row.duration ? `${row.duration}s` : '-' }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="getLastRunStatusTagType(row.status)" size="small">
                  {{ row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="处理统计" width="120">
              <template #default="{ row }">
                <div class="log-stats">
                  <div>处理: {{ row.processed_count }}</div>
                  <div>成功: {{ row.success_count }}</div>
                  <div>失败: {{ row.failed_count }}</div>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="error_message" label="错误信息" min-width="200">
              <template #default="{ row }">
                <span v-if="row.error_message" class="error-message">{{ row.error_message }}</span>
                <span v-else>-</span>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, ArrowDown } from '@element-plus/icons-vue'
import { formatDate } from '@/utils'
import { scheduledTask } from '@/utils/datadict'
import { scheduledTasksApi, TaskStatus, TaskType, type ScheduledTask, type TaskDetail, type CreateTaskRequest, type UpdateTaskRequest } from '@/api/scheduledTasks'

// 响应式数据
const loading = ref(false)
const saving = ref(false)
const taskList = ref<ScheduledTask[]>([])
const selectedTask = ref<TaskDetail | null>(null)

// 数据字典选项
const taskTypeOptions = ref<any[]>([])
const taskStatusOptions = ref<any[]>([])

// 对话框状态
const taskDialogVisible = ref(false)
const detailDialogVisible = ref(false)
const isEditing = ref(false)

// 筛选表单
const filterForm = reactive({
  status: '',
  task_type: ''
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0
})

// 任务表单
const taskForm = reactive<CreateTaskRequest & { id?: number }>({
  name: '',
  task_type: TaskType.DELETE_EXPIRED_CHANNELS,
  description: '',
  cron_expression: '0 2 * * *',
  config: {}
})

// 表单验证规则
const taskFormRules = {
  name: [
    { required: true, message: '请输入任务名称', trigger: 'blur' }
  ],
  task_type: [
    { required: true, message: '请选择任务类型', trigger: 'change' }
  ],
  cron_expression: [
    { required: true, message: '请输入Cron表达式', trigger: 'blur' }
  ]
}

const taskFormRef = ref()

// 加载任务列表
const loadTasks = async () => {
  try {
    loading.value = true
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      status: filterForm.status || undefined,
      task_type: filterForm.task_type || undefined
    }

    const response = await scheduledTasksApi.getTasks(params)
    taskList.value = response.items || []
    pagination.total = response.total || 0
  } catch (error: any) {
    console.error('加载任务列表失败:', error)
    ElMessage.error('加载任务列表失败')
  } finally {
    loading.value = false
  }
}

// 重置筛选
const resetFilter = () => {
  Object.assign(filterForm, {
    status: '',
    task_type: ''
  })
  pagination.page = 1
  loadTasks()
}

// 显示创建对话框
const showCreateDialog = () => {
  isEditing.value = false
  Object.assign(taskForm, {
    name: '',
    task_type: TaskType.DELETE_EXPIRED_CHANNELS,
    description: '',
    cron_expression: '0 2 * * *',
    config: {}
  })
  taskDialogVisible.value = true
}

// 保存任务
const handleSaveTask = async () => {
  try {
    await taskFormRef.value?.validate()
    saving.value = true

    if (isEditing.value && taskForm.id) {
      const updateData: UpdateTaskRequest = {
        name: taskForm.name,
        description: taskForm.description,
        cron_expression: taskForm.cron_expression,
        config: taskForm.config
      }
      await scheduledTasksApi.updateTask(taskForm.id, updateData)
      ElMessage.success('任务更新成功')
    } else {
      await scheduledTasksApi.createTask(taskForm)
      ElMessage.success('任务创建成功')
    }

    taskDialogVisible.value = false
    loadTasks()
  } catch (error: any) {
    console.error('保存任务失败:', error)
    ElMessage.error('保存任务失败')
  } finally {
    saving.value = false
  }
}

// 查看详情
const handleViewDetail = async (task: ScheduledTask) => {
  try {
    const response = await scheduledTasksApi.getTask(task.id)
    selectedTask.value = response
    detailDialogVisible.value = true
  } catch (error: any) {
    console.error('获取任务详情失败:', error)
    ElMessage.error('获取任务详情失败')
  }
}

// 启用任务
const handleEnableTask = async (task: ScheduledTask) => {
  try {
    await scheduledTasksApi.enableTask(task.id)
    ElMessage.success('任务已启用')
    loadTasks()
  } catch (error: any) {
    console.error('启用任务失败:', error)
    ElMessage.error('启用任务失败')
  }
}

// 停用任务
const handleDisableTask = async (task: ScheduledTask) => {
  try {
    await scheduledTasksApi.disableTask(task.id)
    ElMessage.success('任务已停用')
    loadTasks()
  } catch (error: any) {
    console.error('停用任务失败:', error)
    ElMessage.error('停用任务失败')
  }
}

// 下拉菜单命令处理
const handleDropdownCommand = async (command: string, task: ScheduledTask) => {
  switch (command) {
    case 'execute':
      await handleExecuteTask(task)
      break
    case 'edit':
      await handleEditTask(task)
      break
    case 'delete':
      await handleDeleteTask(task)
      break
  }
}

// 手动执行任务
const handleExecuteTask = async (task: ScheduledTask) => {
  try {
    await ElMessageBox.confirm(
      `确定要手动执行任务"${task.name}"吗？`,
      '确认执行',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    ElMessage.info('任务执行中，请稍候...')
    const response = await scheduledTasksApi.executeTask(task.id)
    
    if (response.execution_result.status === 'success') {
      ElMessage.success('任务执行成功')
    } else {
      ElMessage.warning('任务执行完成，但可能存在问题，请查看详情')
    }
    
    loadTasks()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('执行任务失败:', error)
      ElMessage.error('执行任务失败')
    }
  }
}

// 编辑任务
const handleEditTask = async (task: ScheduledTask) => {
  try {
    const response = await scheduledTasksApi.getTask(task.id)
    isEditing.value = true
    Object.assign(taskForm, {
      id: response.id,
      name: response.name,
      task_type: response.task_type,
      description: response.description,
      cron_expression: response.cron_expression,
      config: response.config || {}
    })
    taskDialogVisible.value = true
  } catch (error: any) {
    console.error('获取任务详情失败:', error)
    ElMessage.error('获取任务详情失败')
  }
}

// 删除任务
const handleDeleteTask = async (task: ScheduledTask) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除任务"${task.name}"吗？此操作不可恢复！`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await scheduledTasksApi.deleteTask(task.id)
    ElMessage.success('任务删除成功')
    loadTasks()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除任务失败:', error)
      ElMessage.error('删除任务失败')
    }
  }
}

// 排序处理
const handleSortChange = ({ column, prop, order }: any) => {
  // 这里可以实现排序逻辑
  console.log('排序变化:', { column, prop, order })
}

// 数据字典映射（用于响应式显示）
const taskTypeTextMap = ref<Record<string, string>>({})
const taskStatusTextMap = ref<Record<string, string>>({})

// 获取任务类型标签类型
const getTaskTypeTagType = (taskType: string) => {
  return scheduledTask.getTaskTypeTagType(taskType)
}

// 获取任务类型文本
const getTaskTypeText = (taskType: string) => {
  return taskTypeTextMap.value[taskType] || taskType
}

// 获取状态标签类型
const getStatusTagType = (status: string) => {
  return scheduledTask.getTaskStatusTagType(status)
}

// 获取状态文本
const getStatusText = (status: string) => {
  return taskStatusTextMap.value[status] || status
}

// 加载数据字典选项
const loadDictOptions = async () => {
  try {
    taskTypeOptions.value = await scheduledTask.getTaskTypeOptions()
    taskStatusOptions.value = await scheduledTask.getTaskStatusOptions()
  } catch (error) {
    console.error('加载数据字典选项失败:', error)
    // 降级到硬编码选项
    taskTypeOptions.value = [
      { item_code: 'DELETE_EXPIRED_CHANNELS', item_value: '删除过期通道' },
      { item_code: 'UPDATE_EXPIRED_PACKAGES', item_value: '更新过期套餐状态' },
      { item_code: 'CLEANUP_TEMP_FILES', item_value: '清理临时文件' },
      { item_code: 'BACKUP_DATABASE', item_value: '数据库备份' }
    ]
    taskStatusOptions.value = [
      { item_code: 'ENABLED', item_value: '启用' },
      { item_code: 'DISABLED', item_value: '停用' },
      { item_code: 'RUNNING', item_value: '运行中' },
      { item_code: 'ERROR', item_value: '错误' }
    ]
  }
}

// 初始化数据字典映射
const initDictMaps = async () => {
  try {
    taskTypeTextMap.value = await scheduledTask.createTaskTypeMap()
    taskStatusTextMap.value = await scheduledTask.createTaskStatusMap()
  } catch (error) {
    console.error('初始化数据字典映射失败:', error)
    // 降级到硬编码映射
    taskTypeTextMap.value = {
      DELETE_EXPIRED_CHANNELS: '删除过期通道',
      UPDATE_EXPIRED_PACKAGES: '更新过期套餐状态',
      CLEANUP_TEMP_FILES: '清理临时文件',
      BACKUP_DATABASE: '数据库备份'
    }
    taskStatusTextMap.value = {
      ENABLED: '启用',
      DISABLED: '停用',
      RUNNING: '运行中',
      ERROR: '错误'
    }
  }
}

// 获取最后执行状态标签类型
const getLastRunStatusTagType = (status: string) => {
  const typeMap: Record<string, string> = {
    success: 'success',
    error: 'danger',
    running: 'warning'
  }
  return typeMap[status] || 'info'
}

// 初始化
onMounted(async () => {
  await loadDictOptions()
  await initDictMaps()
  loadTasks()
})
</script>

<style scoped>
.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding: 16px;
  background: var(--el-bg-color-page);
  border-radius: 8px;
}

.action-left {
  display: flex;
  gap: 10px;
}

.action-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.stats-info {
  font-size: 12px;
  line-height: 1.4;
}

.success-count {
  color: var(--el-color-success);
  font-weight: 600;
}

.error-count {
  color: var(--el-color-danger);
  font-weight: 600;
}

.text-muted {
  color: var(--el-text-color-placeholder);
}

.task-detail {
  margin-top: 16px;
}

.execution-result,
.execution-logs {
  margin-top: 24px;
}

.execution-result h4,
.execution-logs h4 {
  margin-bottom: 12px;
  color: var(--el-text-color-primary);
}

.execution-result pre {
  background: var(--el-bg-color-page);
  padding: 12px;
  border-radius: 4px;
  font-size: 12px;
  line-height: 1.4;
  max-height: 300px;
  overflow-y: auto;
}

.log-stats {
  font-size: 12px;
  line-height: 1.4;
}

.error-message {
  color: var(--el-color-danger);
  font-size: 12px;
}

.form-tip {
  font-size: 12px;
  color: var(--el-text-color-placeholder);
  margin-top: 4px;
}

.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

/* 确保任务类型标签文字可见 */
.el-tag {
  color: var(--el-text-color-primary) !important;
  font-weight: 500;
}

.el-tag.el-tag--warning {
  background-color: var(--el-color-warning-light-9);
  border-color: var(--el-color-warning-light-7);
  color: var(--el-color-warning-dark-2) !important;
}

.el-tag.el-tag--danger {
  background-color: var(--el-color-danger-light-9);
  border-color: var(--el-color-danger-light-7);
  color: var(--el-color-danger-dark-2) !important;
}

.el-tag.el-tag--info {
  background-color: var(--el-color-info-light-9);
  border-color: var(--el-color-info-light-7);
  color: var(--el-color-info-dark-2) !important;
}

.el-tag.el-tag--success {
  background-color: var(--el-color-success-light-9);
  border-color: var(--el-color-success-light-7);
  color: var(--el-color-success-dark-2) !important;
}

.el-tag.el-tag--primary {
  background-color: var(--el-color-primary-light-9);
  border-color: var(--el-color-primary-light-7);
  color: var(--el-color-primary-dark-2) !important;
}
</style>
