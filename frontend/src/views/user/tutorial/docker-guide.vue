<template>
  <div class="tutorial-container">
    <div class="tutorial-header">
      <h1>Docker部署教程</h1>
      <p class="tutorial-desc">使用Docker容器快速部署FRP客户端的简单方法</p>
    </div>

    <div class="tutorial-content">
      <!-- Docker部署教程 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><Setting /></el-icon>
          Docker部署步骤
        </h2>
        
        <!-- 第一步：创建配置文件 -->
        <div class="tutorial-step">
          <h3>第一步：创建配置文件</h3>
          <div class="tutorial-text">
            <p>在您的服务器上创建FRP配置文件：</p>
            <ol>
              <li>选择一个目录（如：<code>/frp/</code>）</li>
              <li>在该目录下新建<strong>frpc.toml</strong>文件</li>
              <li>将套餐中的配置文件<strong>全部内容</strong>复制到该文件中</li>
              <li>保存文件</li>
            </ol>
            <p class="warning">⚠️ 注意：必须将配置内容完整复制到frpc.toml文件中</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/91755843.png" alt="创建配置文件" />
            <p class="image-caption">在指定目录创建frpc.toml配置文件</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/219232772.png" alt="配置文件内容" />
            <p class="image-caption">将套餐配置内容完整复制到文件中</p>
          </div>
        </div>

        <!-- 第二步：执行Docker命令 -->
        <div class="tutorial-step">
          <h3>第二步：执行Docker命令</h3>
          <div class="tutorial-text">
            <p>使用以下Docker命令启动FRP客户端：</p>
            <div class="command-block">
              <div class="command-line">
                <code>docker run --restart=always --network host -d -v /frp/frpc.toml:/etc/frp/frpc.toml --name frpc snowdreamtech/frpc</code>
                <el-button size="small" @click="copyCommand('docker run --restart=always --network host -d -v /frp/frpc.toml:/etc/frp/frpc.toml --name frpc snowdreamtech/frpc')">复制</el-button>
              </div>
            </div>
            <p class="info">ℹ️ 命令说明：</p>
            <ul>
              <li><code>--restart=always</code>：容器自动重启</li>
              <li><code>--network host</code>：使用主机网络</li>
              <li><code>-d</code>：后台运行</li>
              <li><code>-v /frp/frpc.toml:/etc/frp/frpc.toml</code>：挂载配置文件</li>
              <li><code>--name frpc</code>：容器名称</li>
            </ul>
            <p class="warning">⚠️ 重要：命令中的<code>/frp/frpc.toml</code>是您刚才创建的文件路径，请根据实际情况修改</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/3080057897.png" alt="执行Docker命令" />
            <p class="image-caption">在终端中执行Docker命令启动容器</p>
          </div>
        </div>

        <!-- 路径说明 -->
        <div class="tutorial-step">
          <h3>重要说明：文件路径配置</h3>
          <div class="tutorial-text">
            <p>关于Docker命令中的路径配置：</p>
            <ul>
              <li><strong>前半部分路径</strong>：<code>/frp/frpc.toml</code> - 这是您服务器上实际的配置文件路径</li>
              <li><strong>后半部分路径</strong>：<code>/etc/frp/frpc.toml</code> - 这是容器内部的路径，<strong>不要修改</strong></li>
              <li>如果您的配置文件在其他位置，只需修改前半部分路径即可</li>
            </ul>
            <p class="tip">💡 例如：如果您的配置文件在<code>/home/user/frpc.toml</code>，则命令改为：<br>
            <code>docker run --restart=always --network host -d -v /home/user/frpc.toml:/etc/frp/frpc.toml --name frpc snowdreamtech/frpc</code></p>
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
            <h4>Q: 提示"docker: command not found"怎么办？</h4>
            <p>A: 请先安装Docker。可以参考Docker官方文档或使用包管理器安装（如：<code>apt install docker.io</code>）。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 容器启动失败怎么办？</h4>
            <p>A: 请检查配置文件路径是否正确，配置文件内容是否完整，使用<code>docker logs frpc</code>查看错误日志。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 如何查看容器运行状态？</h4>
            <p>A: 使用<code>docker ps</code>查看运行中的容器，使用<code>docker logs frpc</code>查看容器日志。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 如何停止或重启容器？</h4>
            <p>A: 停止：<code>docker stop frpc</code>，重启：<code>docker restart frpc</code>，删除：<code>docker rm frpc</code>。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 配置文件修改后如何生效？</h4>
            <p>A: 修改配置文件后，需要重启容器：<code>docker restart frpc</code>。</p>
          </div>
        </div>
      </div>

      <!-- Docker常用命令 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><Tools /></el-icon>
          Docker常用命令
        </h2>
        
        <div class="command-list">
          <div class="command-item">
            <h4>查看容器状态</h4>
            <div class="command-line">
              <code>docker ps</code>
              <el-button size="small" @click="copyCommand('docker ps')">复制</el-button>
            </div>
            <p>查看正在运行的容器</p>
          </div>
          
          <div class="command-item">
            <h4>查看容器日志</h4>
            <div class="command-line">
              <code>docker logs frpc</code>
              <el-button size="small" @click="copyCommand('docker logs frpc')">复制</el-button>
            </div>
            <p>查看FRP容器的运行日志</p>
          </div>
          
          <div class="command-item">
            <h4>重启容器</h4>
            <div class="command-line">
              <code>docker restart frpc</code>
              <el-button size="small" @click="copyCommand('docker restart frpc')">复制</el-button>
            </div>
            <p>重启FRP容器（配置修改后使用）</p>
          </div>
          
          <div class="command-item">
            <h4>停止容器</h4>
            <div class="command-line">
              <code>docker stop frpc</code>
              <el-button size="small" @click="copyCommand('docker stop frpc')">复制</el-button>
            </div>
            <p>停止FRP容器运行</p>
          </div>
          
          <div class="command-item">
            <h4>删除容器</h4>
            <div class="command-line">
              <code>docker rm frpc</code>
              <el-button size="small" @click="copyCommand('docker rm frpc')">复制</el-button>
            </div>
            <p>删除FRP容器（需要先停止）</p>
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
            <div class="tip-icon">🐳</div>
            <h4>Docker环境</h4>
            <p>确保服务器已安装Docker</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">📁</div>
            <h4>配置文件</h4>
            <p>正确创建和配置frpc.toml文件</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🔗</div>
            <h4>路径映射</h4>
            <p>注意本地路径与容器路径的映射</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🔄</div>
            <h4>自动重启</h4>
            <p>容器配置了自动重启功能</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">📊</div>
            <h4>日志监控</h4>
            <p>定期查看容器日志确认运行状态</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">⚡</div>
            <h4>快速部署</h4>
            <p>Docker方式部署简单快捷</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Setting, QuestionFilled, Tools, Sunny } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

// 页面标题
document.title = 'Docker部署教程 - FRP内网穿透'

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
  background: linear-gradient(135deg, #0db7ed 0%, #2496ed 100%);
  border-radius: 12px;
}

.tutorial-header h1 {
  font-size: 32px;
  color: white;
  margin-bottom: 10px;
  font-weight: 600;
}

.tutorial-desc {
  font-size: 16px;
  color: rgba(255, 255, 255, 0.9);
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
  color: #0db7ed;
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

.tutorial-text ul, .tutorial-text ol {
  margin: 10px 0;
  padding-left: 20px;
}

.tutorial-text li {
  line-height: 1.6;
  color: var(--el-text-color-regular);
  margin-bottom: 8px;
}

.tutorial-text code {
  background: var(--el-fill-color-dark);
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Courier New', monospace;
  font-size: 14px;
  color: var(--el-color-primary);
}

.tip {
  background: var(--el-color-info-light-9);
  border: 1px solid var(--el-color-info-light-5);
  border-radius: 8px;
  padding: 12px 16px;
  color: var(--el-color-info-dark-2);
  font-size: 14px;
}

.info {
  background: var(--el-color-primary-light-9);
  border: 1px solid var(--el-color-primary-light-5);
  border-radius: 8px;
  padding: 12px 16px;
  color: var(--el-color-primary-dark-2);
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
  border-left: 4px solid #0db7ed;
}

.command-block {
  margin: 20px 0;
  padding: 15px;
  background: var(--el-fill-color-dark);
  border-radius: 8px;
  border: 1px solid var(--el-border-color);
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
  word-break: break-all;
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

.command-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.command-item {
  padding: 20px;
  background: var(--el-fill-color-lighter);
  border-radius: 8px;
  border-left: 4px solid #0db7ed;
}

.command-item h4 {
  color: var(--el-text-color-primary);
  margin-bottom: 10px;
  font-weight: 600;
}

.command-item p {
  color: var(--el-text-color-regular);
  margin: 10px 0 0 0;
  font-size: 14px;
  line-height: 1.4;
}

.tips-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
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
  
  .command-line code {
    margin-bottom: 10px;
  }
}
</style>
