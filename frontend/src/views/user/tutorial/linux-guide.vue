<template>
  <div class="tutorial-container">
    <div class="tutorial-header">
      <h1>Linux客户端使用教程</h1>
      <p class="tutorial-desc">详细介绍Linux系统下FRP客户端的安装和使用方法</p>
    </div>

    <div class="tutorial-content">
      <!-- Linux客户端使用教程 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><Monitor /></el-icon>
          Linux客户端使用步骤
        </h2>
        
        <!-- 第一步：解压文件 -->
        <div class="tutorial-step">
          <h3>第一步：解压下载的压缩包</h3>
          <div class="tutorial-text">
            <p>下载完成后，解压压缩包，您会看到两个文件夹：</p>
            <ul>
              <li><strong>frp_0.61.0_linux_amd64</strong> - 适用于大部分Linux系统（优先使用）</li>
              <li><strong>frp_0.61.0_linux_arm64</strong> - 适用于ARM架构的Linux系统（如果第一个不成功再使用）</li>
            </ul>
            <p class="tip">💡 建议优先使用 amd64 版本，如果运行出错再尝试 arm64 版本</p>
          </div>
          <div class="tutorial-image">
            <img src="/img/jiaocheng/linux/wenjianjia.png" alt="解压文件夹" />
            <p class="image-caption">解压后的文件夹 - 选择合适的版本</p>
          </div>
        </div>

        <!-- 第二步：运行程序 -->
        <div class="tutorial-step">
          <h3>第二步：运行FRP客户端</h3>
          <div class="tutorial-text">
            <p>进入对应的文件夹，使用终端运行以下命令：</p>
            <div class="command-block">
              <h4>1. 给予执行权限：</h4>
              <div class="command-line">
                <code>chmod -R 777 ./</code>
                <el-button size="small" @click="copyCommand('chmod -R 777 ./')">复制</el-button>
              </div>
              <p class="command-desc">这个命令会给当前目录下的所有文件添加执行权限</p>
            </div>
            <div class="command-block">
              <h4>2. 启动FRP客户端：</h4>
              <div class="command-line">
                <code>./startFrp.sh</code>
                <el-button size="small" @click="copyCommand('./startFrp.sh')">复制</el-button>
              </div>
              <p class="command-desc">运行启动脚本，程序会自动连接到服务器</p>
            </div>
            <p class="warning">⚠️ 注意：请保持终端窗口打开，关闭终端会停止服务</p>
          </div>
        </div>

        <!-- 第三步：确认连接成功 -->
        <div class="tutorial-step">
          <h3>第三步：确认连接成功</h3>
          <div class="tutorial-text">
            <p>程序启动后，如果看到以下提示说明连接成功：</p>
            <ul>
              <li>显示"连接成功"或类似的成功信息</li>
              <li>没有出现错误提示</li>
              <li>终端显示正在运行状态</li>
            </ul>
            <p class="success">✅ 连接成功后，您就可以通过公网地址访问内网设备了</p>
          </div>
          <div class="tutorial-image">
            <img src="/img/jiaocheng/linux/chenggong.png" alt="连接成功" />
            <p class="image-caption">连接成功的提示信息</p>
          </div>
        </div>

        <!-- 第四步：开机自启 -->
        <div class="tutorial-step">
          <h3>第四步：开机自启</h3>
          <div class="tutorial-text">
            <p>如果您需要FRP客户端开机自动启动，请按照以下步骤操作：</p>
            <div class="tip">
              <p><strong>📢 获取开机自启教程</strong></p>
              <p>关注公众号 <strong>执念商业</strong></p>
              <p>回复关键词：<strong>内网穿透</strong></p>
              <p>即可获取详细的Linux开机自启配置教程（包含systemd服务配置方法）</p>
            </div>
            <p class="success">✅ 配置开机自启后，服务器重启后FRP服务会自动运行，无需手动启动</p>
          </div>
        </div>
      </div>

      <!-- 常见问题 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><QuestionFilled /></el-icon>
          常见问题解答
        </h2>
        
        <div class="faq-list">
          <div class="faq-item">
            <h4>Q: 提示"权限不足"怎么办？</h4>
            <p>A: 请确保已经执行了 <code>chmod -R 777 ./</code> 命令给予执行权限，或者使用 <code>sudo</code> 命令运行。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 找不到 startFrp.sh 文件怎么办？</h4>
            <p>A: 请确认您在正确的文件夹内，该文件应该在解压后的 frp 文件夹中。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 提示"连接失败"怎么办？</h4>
            <p>A: 请检查网络连接，确认配置文件中的服务器地址和端口是否正确。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 如何在后台运行FRP？</h4>
            <p>A: 可以使用 <code>nohup ./startFrp.sh &</code> 命令在后台运行，或者使用 screen/tmux 等工具。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 如何停止FRP服务？</h4>
            <p>A: 在终端中按 <code>Ctrl+C</code> 停止，或者使用 <code>ps aux | grep frp</code> 查找进程并 kill。</p>
          </div>
        </div>
      </div>

      <!-- 高级用法 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><Tools /></el-icon>
          高级用法
        </h2>
        
        <div class="advanced-tips">
          <div class="tip-section">
            <h4>后台运行</h4>
            <div class="command-line">
              <code>nohup ./startFrp.sh > frp.log 2>&1 &</code>
              <el-button size="small" @click="copyCommand('nohup ./startFrp.sh > frp.log 2>&1 &')">复制</el-button>
            </div>
            <p>在后台运行并将日志输出到 frp.log 文件</p>
          </div>
          
          <div class="tip-section">
            <h4>查看运行状态</h4>
            <div class="command-line">
              <code>ps aux | grep frp</code>
              <el-button size="small" @click="copyCommand('ps aux | grep frp')">复制</el-button>
            </div>
            <p>查看FRP进程是否正在运行</p>
          </div>
          
          <div class="tip-section">
            <h4>查看日志</h4>
            <div class="command-line">
              <code>tail -f frp.log</code>
              <el-button size="small" @click="copyCommand('tail -f frp.log')">复制</el-button>
            </div>
            <p>实时查看FRP运行日志</p>
          </div>
        </div>
      </div>

      <!-- 使用提示 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><Sunny /></el-icon>
          使用提示
        </h2>
        
        <div class="tips-grid">
          <div class="tip-card">
            <div class="tip-icon">🔧</div>
            <h4>配置文件</h4>
            <p>配置文件已自动生成，无需手动修改</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🔄</div>
            <h4>保持运行</h4>
            <p>程序需要保持运行状态才能提供服务</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🛡️</div>
            <h4>权限管理</h4>
            <p>确保给予程序足够的执行权限</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">📱</div>
            <h4>远程访问</h4>
            <p>连接成功后即可通过公网地址访问</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Monitor, QuestionFilled, Sunny, Tools } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

// 页面标题
document.title = 'Linux教程 - FRP内网穿透'

// 复制命令到剪贴板
const copyCommand = async (command: string) => {
  try {
    await navigator.clipboard.writeText(command)
    ElMessage.success('命令已复制到剪贴板')
  } catch (error) {
    ElMessage.error('复制失败，请手动复制')
  }
}
</script>

<style scoped>
.tutorial-container {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
  background: var(--el-bg-color);
}

.tutorial-header {
  text-align: center;
  margin-bottom: 40px;
  padding: 30px 0;
  background: linear-gradient(135deg, var(--el-color-primary-light-9) 0%, var(--el-color-primary-light-8) 100%);
  border-radius: 12px;
}

.tutorial-header h1 {
  font-size: 32px;
  color: var(--el-color-primary);
  margin-bottom: 10px;
  font-weight: 600;
}

.tutorial-desc {
  font-size: 16px;
  color: var(--el-text-color-regular);
  margin: 0;
}

.tutorial-content {
  display: flex;
  flex-direction: column;
  gap: 40px;
}

.tutorial-section {
  background: var(--el-bg-color-page);
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.tutorial-section h2 {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 24px;
  color: var(--el-color-primary);
  margin-bottom: 20px;
  font-weight: 600;
}

.tutorial-section h3 {
  font-size: 18px;
  color: var(--el-text-color-primary);
  margin: 20px 0 10px 0;
  font-weight: 600;
}

.tutorial-text {
  margin-bottom: 20px;
}

.tutorial-text p {
  line-height: 1.6;
  color: var(--el-text-color-regular);
  margin-bottom: 10px;
}

.tutorial-text ul {
  margin: 10px 0;
  padding-left: 20px;
}

.tutorial-text li {
  line-height: 1.6;
  color: var(--el-text-color-regular);
  margin-bottom: 8px;
}

.tip {
  background: var(--el-color-info-light-9);
  border: 1px solid var(--el-color-info-light-5);
  border-radius: 8px;
  padding: 12px 16px;
  color: var(--el-color-info-dark-2);
  font-size: 14px;
}

.warning {
  background: var(--el-color-warning-light-9);
  border: 1px solid var(--el-color-warning-light-5);
  border-radius: 8px;
  padding: 12px 16px;
  color: var(--el-color-warning-dark-2);
  font-size: 14px;
}

.success {
  background: var(--el-color-success-light-9);
  border: 1px solid var(--el-color-success-light-5);
  border-radius: 8px;
  padding: 12px 16px;
  color: var(--el-color-success-dark-2);
  font-size: 14px;
}

.tutorial-image {
  margin: 20px 0;
  text-align: center;
}

.tutorial-image img {
  max-width: 100%;
  height: auto;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  border: 1px solid var(--el-border-color-light);
}

.image-caption {
  margin-top: 10px;
  font-size: 14px;
  color: var(--el-text-color-secondary);
  font-style: italic;
}

.tutorial-step {
  margin: 30px 0;
  padding: 20px;
  background: var(--el-fill-color-lighter);
  border-radius: 8px;
  border-left: 4px solid var(--el-color-primary);
}

.command-block {
  margin: 20px 0;
  padding: 15px;
  background: var(--el-fill-color-dark);
  border-radius: 8px;
  border: 1px solid var(--el-border-color);
}

.command-block h4 {
  color: var(--el-text-color-primary);
  margin-bottom: 10px;
  font-size: 16px;
}

.command-line {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 10px 0;
  padding: 10px;
  background: var(--el-bg-color);
  border-radius: 6px;
  border: 1px solid var(--el-border-color-light);
}

.command-line code {
  flex: 1;
  font-family: 'Courier New', monospace;
  font-size: 14px;
  color: var(--el-color-primary);
  background: transparent;
  padding: 0;
}

.command-desc {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  margin: 5px 0 0 0;
  font-style: italic;
}

.faq-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.faq-item {
  padding: 20px;
  background: var(--el-fill-color-lighter);
  border-radius: 8px;
  border-left: 4px solid var(--el-color-primary);
}

.faq-item h4 {
  color: var(--el-text-color-primary);
  margin-bottom: 10px;
  font-weight: 600;
}

.faq-item p {
  color: var(--el-text-color-regular);
  margin: 0;
  line-height: 1.6;
}

.faq-item code {
  background: var(--el-fill-color-dark);
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Courier New', monospace;
  font-size: 12px;
}

.advanced-tips {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.tip-section {
  padding: 20px;
  background: var(--el-fill-color-lighter);
  border-radius: 8px;
  border-left: 4px solid var(--el-color-success);
}

.tip-section h4 {
  color: var(--el-text-color-primary);
  margin-bottom: 10px;
  font-weight: 600;
}

.tip-section p {
  color: var(--el-text-color-regular);
  margin: 10px 0 0 0;
  font-size: 14px;
  line-height: 1.4;
}

.tips-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.tip-card {
  background: var(--el-fill-color-lighter);
  border-radius: 12px;
  padding: 20px;
  text-align: center;
  transition: transform 0.2s;
}

.tip-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.tip-icon {
  font-size: 32px;
  margin-bottom: 10px;
}

.tip-card h4 {
  color: var(--el-text-color-primary);
  margin-bottom: 8px;
  font-weight: 600;
}

.tip-card p {
  color: var(--el-text-color-regular);
  margin: 0;
  font-size: 14px;
  line-height: 1.4;
}

@media (max-width: 768px) {
  .tutorial-container {
    padding: 15px;
  }
  
  .tutorial-header h1 {
    font-size: 24px;
  }
  
  .tutorial-section {
    padding: 20px;
  }
  
  .tips-grid {
    grid-template-columns: 1fr;
  }
  
  .command-line {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
