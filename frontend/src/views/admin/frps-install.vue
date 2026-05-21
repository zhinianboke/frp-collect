<template>
  <div class="frps-install-container">
    <el-card class="page-card">
      <template #header>
        <div class="card-header">
          <h2>FRPS安装管理</h2>
          <p class="card-description">通过SSH连接远程服务器，一键安装FRPS服务</p>
        </div>
      </template>

      <div class="install-content">
        <!-- SSH连接配置 -->
        <el-card class="config-card" shadow="never">
          <template #header>
            <h3>SSH连接配置(FRP服务端口默认为7010，FRP控制面板端口默认为7500)</h3>
          </template>

          <el-form
            ref="sshFormRef"
            :model="sshForm"
            :rules="sshRules"
            label-width="120px"
            class="ssh-form"
          >
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="服务器IP" prop="host">
                  <el-input
                    v-model="sshForm.host"
                    placeholder="请输入服务器IP地址"
                    :disabled="installing"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="SSH端口" prop="port">
                  <el-input-number
                    v-model="sshForm.port"
                    :min="1"
                    :max="65535"
                    :disabled="installing"
                    style="width: 100%"
                  />
                </el-form-item>
              </el-col>
            </el-row>

            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="用户名" prop="username">
                  <el-input
                    v-model="sshForm.username"
                    placeholder="请输入SSH用户名"
                    :disabled="installing"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="密码" prop="password">
                  <el-input
                    v-model="sshForm.password"
                    type="password"
                    placeholder="请输入SSH密码"
                    show-password
                    :disabled="installing"
                  />
                </el-form-item>
              </el-col>
            </el-row>

            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="FRP面板用户名" prop="frp_dashboard_user">
                  <el-input
                    v-model="sshForm.frp_dashboard_user"
                    placeholder="默认: admin"
                    :disabled="installing"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="FRP面板密码" prop="frp_dashboard_pwd">
                  <el-input
                    v-model="sshForm.frp_dashboard_pwd"
                    type="text"
                    placeholder="默认: admin123"
                    :disabled="installing"
                  />
                </el-form-item>
              </el-col>
            </el-row>

            <el-form-item label="安装路径" prop="install_path">
              <el-input
                v-model="sshForm.install_path"
                placeholder="默认: /opt/frp"
                :disabled="installing"
              />
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                :loading="testingConnection"
                :disabled="installing"
                @click="testConnection"
              >
                <el-icon><Connection /></el-icon>
                测试连接
              </el-button>
              <el-button
                type="success"
                :loading="installing"
                :disabled="!connectionTested || testingConnection"
                @click="startInstall"
              >
                <el-icon><Download /></el-icon>
                一键安装
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <!-- 连接测试结果 -->
        <el-card v-if="testResult" class="result-card" shadow="never">
          <template #header>
            <h3>连接测试结果</h3>
          </template>

          <div class="test-result">
            <el-result
              :icon="testResult.success ? 'success' : 'error'"
              :title="testResult.success ? '连接成功' : '连接失败'"
              :sub-title="testResult.message"
            >
              <template #extra>
                <div v-if="testResult.success && testResult.server_info" class="server-info">
                  <h4>服务器信息</h4>
                  <el-descriptions :column="2" border>
                    <el-descriptions-item label="系统信息">
                      {{ testResult.server_info.system_info }}
                    </el-descriptions-item>
                    <el-descriptions-item label="操作系统">
                      {{ testResult.server_info.os_info }}
                    </el-descriptions-item>
                    <el-descriptions-item label="响应时间">
                      {{ testResult.response_time }}ms
                    </el-descriptions-item>
                    <el-descriptions-item label="Sudo权限">
                      <el-tag :type="testResult.server_info.has_sudo ? 'success' : 'warning'">
                        {{ testResult.server_info.has_sudo ? '有' : '无' }}
                      </el-tag>
                    </el-descriptions-item>
                  </el-descriptions>
                </div>
              </template>
            </el-result>
          </div>
        </el-card>

        <!-- 安装日志 -->
        <el-card v-if="installLogs.length > 0" class="log-card" shadow="never">
          <template #header>
            <div class="log-header">
              <h3>安装日志</h3>
              <el-tag v-if="installStatus" :type="getStatusType(installStatus)">
                {{ getStatusText(installStatus) }}
              </el-tag>
            </div>
          </template>

          <div ref="logContainerRef" class="log-container">
            <div
              v-for="(log, index) in installLogs"
              :key="index"
              class="log-line"
              :class="{
                'error-log': log.includes('ERROR:') || log.includes('❌') || log.includes('failed'),
                'success-log': log.includes('✅') || log.includes('安装完成') || log.includes('安装成功')
              }"
            >
              {{ log }}
            </div>
          </div>
        </el-card>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Connection, Download } from '@element-plus/icons-vue'
import { frpsInstallApi } from '@/api/frpsInstall'

// 响应式数据
const sshFormRef = ref()
const logContainerRef = ref()
const testingConnection = ref(false)
const installing = ref(false)
const connectionTested = ref(false)
const testResult = ref<any>(null)
const installLogs = ref<string[]>([])
const installStatus = ref<string>('')
const currentInstallId = ref<string>('')

// SSH表单数据
const sshForm = reactive({
  host: '',
  port: 22,
  username: 'root',
  password: '',
  frp_dashboard_user: 'admin',
  frp_dashboard_pwd: 'admin123',
  install_path: '/opt/frp'
})

// 表单验证规则
const sshRules = {
  host: [
    { required: true, message: '请输入服务器IP地址', trigger: 'blur' }
  ],
  port: [
    { required: true, message: '请输入SSH端口', trigger: 'blur' },
    { type: 'number', min: 1, max: 65535, message: '端口号必须在1-65535之间', trigger: 'blur' }
  ],
  username: [
    { required: true, message: '请输入SSH用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入SSH密码', trigger: 'blur' }
  ],
  frp_dashboard_user: [
    { required: true, message: '请输入FRP面板用户名', trigger: 'blur' }
  ],
  frp_dashboard_pwd: [
    { required: true, message: '请输入FRP面板密码', trigger: 'blur' }
  ],
  install_path: [
    { required: true, message: '请输入安装路径', trigger: 'blur' }
  ]
}

// 自动滚动到日志底部
const scrollToBottom = async () => {
  await nextTick()
  if (logContainerRef.value) {
    logContainerRef.value.scrollTop = logContainerRef.value.scrollHeight
  }
}

// 测试SSH连接
const testConnection = async () => {
  try {
    await sshFormRef.value.validate()
    
    testingConnection.value = true
    testResult.value = null
    connectionTested.value = false

    const response = await frpsInstallApi.testSSH({
      host: sshForm.host,
      port: sshForm.port,
      username: sshForm.username,
      password: sshForm.password
    })

    console.log('SSH测试响应:', response)

    // 响应拦截器已经处理了data，所以直接使用response而不是response.data
    testResult.value = response
    connectionTested.value = response.success

    if (response.success) {
      ElMessage.success('SSH连接测试成功')
    } else {
      ElMessage.error(`SSH连接测试失败: ${response.message}`)
    }
  } catch (error: any) {
    console.error('测试连接失败:', error)
    ElMessage.error('测试连接失败')
    connectionTested.value = false
  } finally {
    testingConnection.value = false
  }
}

// 开始安装
const startInstall = async () => {
  try {
    const result = await ElMessageBox.confirm(
      '确定要在此服务器上安装FRPS吗？安装过程可能需要几分钟时间。',
      '确认安装',
      {
        confirmButtonText: '确定安装',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    if (result !== 'confirm') return

    installing.value = true
    installLogs.value = []
    installStatus.value = 'running'

    const response = await frpsInstallApi.installFRPS({
      host: sshForm.host,
      port: sshForm.port,
      username: sshForm.username,
      password: sshForm.password,
      frp_dashboard_user: sshForm.frp_dashboard_user,
      frp_dashboard_pwd: sshForm.frp_dashboard_pwd,
      install_path: sshForm.install_path
    })

    if (response.success) {
      currentInstallId.value = response.install_id
      ElMessage.success('安装任务已启动，请查看下方日志')

      // 开始轮询获取日志
      pollInstallLogs()
    } else {
      ElMessage.error(`启动安装失败: ${response.message}`)
      installing.value = false
    }
  } catch (error: any) {
    console.error('启动安装失败:', error)
    ElMessage.error('启动安装失败')
    installing.value = false
  }
}

// 轮询获取安装日志
const pollInstallLogs = async () => {
  if (!currentInstallId.value) return

  try {
    const response = await frpsInstallApi.getInstallLogs(currentInstallId.value)

    const oldLogCount = installLogs.value.length
    installLogs.value = response.logs || []
    installStatus.value = response.status

    // 如果有新日志，自动滚动到底部
    if (installLogs.value.length > oldLogCount) {
      scrollToBottom()
    }

    if (response.status === 'running' || response.status === 'pending') {
      // 继续轮询
      setTimeout(pollInstallLogs, 2000)
    } else {
      // 安装完成
      installing.value = false

      if (response.success) {
        ElMessage.success('FRPS安装完成')
      } else {
        ElMessage.error('FRPS安装失败，请查看日志')
      }
    }
  } catch (error) {
    console.error('获取安装日志失败:', error)
    setTimeout(pollInstallLogs, 2000) // 继续尝试
  }
}

// 获取状态类型
const getStatusType = (status: string) => {
  switch (status) {
    case 'running':
      return 'warning'
    case 'completed':
      return 'success'
    case 'failed':
      return 'danger'
    default:
      return 'info'
  }
}

// 获取状态文本
const getStatusText = (status: string) => {
  switch (status) {
    case 'running':
      return '安装中'
    case 'completed':
      return '安装完成'
    case 'failed':
      return '安装失败'
    default:
      return '未知状态'
  }
}
</script>

<style scoped>
.frps-install-container {
  padding: 20px;
}

.page-card {
  max-width: 1200px;
  margin: 0 auto;
}

.card-header h2 {
  margin: 0 0 8px 0;
  color: #303133;
}

.card-description {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.install-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.config-card,
.result-card,
.log-card {
  border: 1px solid #ebeef5;
}

.ssh-form {
  max-width: 800px;
}

.test-result {
  text-align: center;
}

.server-info {
  margin-top: 20px;
  text-align: left;
}

.server-info h4 {
  margin: 0 0 16px 0;
  color: #303133;
}

.log-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.log-container {
  background: #f5f7fa;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  padding: 16px;
  max-height: 400px;
  overflow-y: auto;
  font-family: 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.5;
}

.log-line {
  margin-bottom: 4px;
  color: #606266;
  word-break: break-all;
}

.log-line.error-log {
  color: #f56c6c;
  font-weight: 500;
}

.log-line.success-log {
  color: #67c23a;
  font-weight: 500;
}

.log-line:last-child {
  margin-bottom: 0;
}
</style>
