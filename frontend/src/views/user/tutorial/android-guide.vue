<template>
  <div class="tutorial-container">
    <div class="tutorial-header">
      <h1>安卓客户端使用教程</h1>
      <p class="tutorial-desc">详细介绍安卓手机上FRP客户端的安装和使用方法</p>
    </div>

    <div class="tutorial-content">
      <!-- 安卓客户端使用教程 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><Iphone /></el-icon>
          安卓客户端使用步骤
        </h2>
        
        <!-- 第一步：安装应用 -->
        <div class="tutorial-step">
          <h3>第一步：安装FRP应用</h3>
          <div class="tutorial-text">
            <p>下载完成后，解压压缩包，您会看到两个文件：</p>
            <ul>
              <li><strong>frp.apk</strong> - 安卓应用安装包</li>
              <li><strong>frpc.toml</strong> - FRP配置文件</li>
            </ul>
            <p class="tip">💡 首先在手机上安装 frp.apk 应用，然后使用配置文件进行设置</p>
          </div>
          <div class="tutorial-image">
            <img src="/img/jiaocheng/app/wenjianjia.png" alt="下载文件" />
            <p class="image-caption">下载的压缩包包含应用和配置文件</p>
          </div>
        </div>

        <!-- 第二步：添加配置 -->
        <div class="tutorial-step">
          <h3>第二步：添加FRP配置</h3>
          <div class="tutorial-text">
            <p>打开安装好的FRP应用，进行配置设置：</p>
            <ol>
              <li>点击<strong>添加配置</strong>按钮</li>
              <li>在弹出的选项中选择<strong>frpc</strong></li>
              <li>这将创建一个新的FRP客户端配置</li>
            </ol>
            <p class="info">ℹ️ frpc 是 FRP 客户端的配置类型，用于连接到 FRP 服务器</p>
          </div>
          <div class="tutorial-image">
            <img src="/img/jiaocheng/app/tianjiapeizhi.jpg" alt="添加配置" />
            <p class="image-caption">点击添加配置按钮，选择 frpc 类型</p>
          </div>
        </div>

        <!-- 第三步：导入配置文件 -->
        <div class="tutorial-step">
          <h3>第三步：导入配置文件内容</h3>
          <div class="tutorial-text">
            <p>将下载的配置文件内容导入到应用中：</p>
            <ol>
              <li>打开<strong>frpc.toml</strong>配置文件</li>
              <li>复制文件中的所有内容</li>
              <li>粘贴到应用的配置输入框中</li>
              <li>点击<strong>保存</strong>按钮完成配置</li>
            </ol>
            <p class="warning">⚠️ 注意：请完整复制配置文件内容，不要遗漏任何部分</p>
          </div>
          <div class="tutorial-image">
            <img src="/img/jiaocheng/app/baocun.jpg" alt="保存配置" />
            <p class="image-caption">将配置文件内容粘贴到输入框并保存</p>
          </div>
        </div>

        <!-- 第四步：启动服务 -->
        <div class="tutorial-step">
          <h3>第四步：启动FRP服务</h3>
          <div class="tutorial-text">
            <p>配置完成后，启动FRP服务：</p>
            <ol>
              <li>在应用主界面找到刚才创建的配置</li>
              <li>点击<strong>启动</strong>按钮开始连接</li>
              <li>观察日志输出，查看连接状态</li>
              <li>看到<strong>success</strong>字样表示连接成功</li>
            </ol>
            <p class="success">✅ 连接成功后，您就可以通过公网地址访问内网设备了</p>
          </div>
          <div class="tutorial-image">
            <img src="/img/jiaocheng/app/qidong.jpg" alt="启动成功" />
            <p class="image-caption">日志显示 success 表示连接成功</p>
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
            <h4>Q: 无法安装 frp.apk 怎么办？</h4>
            <p>A: 请在手机设置中允许安装未知来源的应用，或者临时关闭安全软件的拦截功能。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 配置文件内容很长，如何确保复制完整？</h4>
            <p>A: 建议使用文本编辑器打开 frpc.toml 文件，然后全选复制（Ctrl+A, Ctrl+C）。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 启动后显示连接失败怎么办？</h4>
            <p>A: 请检查手机网络连接，确认配置文件中的服务器地址和端口是否正确。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 应用在后台会被系统杀掉吗？</h4>
            <p>A: 建议将FRP应用添加到手机的白名单中，防止被系统自动清理。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 如何停止FRP服务？</h4>
            <p>A: 在应用中点击停止按钮，或者直接关闭应用即可停止服务。</p>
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
            <div class="tip-icon">📱</div>
            <h4>应用权限</h4>
            <p>安装时允许必要的网络权限</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🔄</div>
            <h4>后台运行</h4>
            <p>添加到白名单防止被系统清理</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🛡️</div>
            <h4>安全设置</h4>
            <p>允许安装未知来源应用</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">📋</div>
            <h4>配置文件</h4>
            <p>确保完整复制配置文件内容</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">📶</div>
            <h4>网络连接</h4>
            <p>保持稳定的网络连接</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🔍</div>
            <h4>日志查看</h4>
            <p>通过日志判断连接状态</p>
          </div>
        </div>
      </div>

      <!-- 操作流程总结 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><List /></el-icon>
          操作流程总结
        </h2>
        
        <div class="flow-summary">
          <div class="flow-step">
            <div class="step-number">1</div>
            <div class="step-content">
              <h4>安装应用</h4>
              <p>在手机上安装 frp.apk</p>
            </div>
          </div>
          <div class="flow-arrow">→</div>
          <div class="flow-step">
            <div class="step-number">2</div>
            <div class="step-content">
              <h4>添加配置</h4>
              <p>点击添加配置，选择 frpc</p>
            </div>
          </div>
          <div class="flow-arrow">→</div>
          <div class="flow-step">
            <div class="step-number">3</div>
            <div class="step-content">
              <h4>导入配置</h4>
              <p>复制 frpc.toml 内容并保存</p>
            </div>
          </div>
          <div class="flow-arrow">→</div>
          <div class="flow-step">
            <div class="step-number">4</div>
            <div class="step-content">
              <h4>启动服务</h4>
              <p>启动FRP，查看日志确认成功</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Iphone, QuestionFilled, Sunny, List } from '@element-plus/icons-vue'

// 页面标题
document.title = '安卓教程 - FRP内网穿透'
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
  background: linear-gradient(135deg, var(--el-color-warning-light-9) 0%, var(--el-color-warning-light-8) 100%);
  border-radius: 12px;
}

.tutorial-header h1 {
  font-size: 32px;
  color: var(--el-color-warning);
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
  color: var(--el-color-warning);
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
  border-left: 4px solid var(--el-color-warning);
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

.flow-summary {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 20px;
  margin: 30px 0;
}

.flow-step {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  min-width: 120px;
}

.step-number {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--el-color-warning);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 18px;
  margin-bottom: 10px;
}

.step-content h4 {
  font-size: 16px;
  color: var(--el-text-color-primary);
  margin-bottom: 5px;
  font-weight: 600;
}

.step-content p {
  font-size: 14px;
  color: var(--el-text-color-regular);
  margin: 0;
  line-height: 1.4;
}

.flow-arrow {
  font-size: 20px;
  color: var(--el-color-warning);
  font-weight: bold;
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
  
  .flow-summary {
    flex-direction: column;
  }
  
  .flow-arrow {
    transform: rotate(90deg);
  }
}
</style>
