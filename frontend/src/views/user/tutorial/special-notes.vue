<template>
  <div class="tutorial-container">
    <div class="tutorial-header">
      <h1>特别说明</h1>
      <p class="tutorial-desc">FRP内网穿透使用过程中的重要注意事项</p>
    </div>

    <div class="tutorial-content">
      <!-- 访问方式说明 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><Warning /></el-icon>
          访问方式说明
        </h2>
        
        <div class="note-card success-card">
          <div class="note-icon">✅</div>
          <div class="note-content">
            <h3>连接成功后的访问方法</h3>
            <p>当FRP客户端连接成功后，您可以通过以下方式访问您的服务：</p>
            <div class="access-formula">
              <div class="formula-box">
                <span class="formula-text">访问地址 = </span>
                <span class="formula-highlight">域名</span>
                <span class="formula-text"> + </span>
                <span class="formula-highlight">远程端口</span>
              </div>
            </div>
            <div class="example-box">
              <h4>示例：</h4>
              <p>如果配置的域名是 <code>example.com</code>，远程端口是 <code>8080</code></p>
              <p>那么访问地址就是：<code>http://example.com:8080</code></p>
            </div>
          </div>
        </div>
      </div>

      <!-- 故障排除说明 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><Tools /></el-icon>
          故障排除方法
        </h2>
        
        <div class="note-card warning-card">
          <div class="note-icon">⚠️</div>
          <div class="note-content">
            <h3>连接失败时的解决方法</h3>
            <p>如果使用域名无法正常连接，请尝试以下解决方案：</p>
            <div class="solution-steps">
              <div class="step-item">
                <div class="step-number">1</div>
                <div class="step-content">
                  <h4>修改配置文件</h4>
                  <p>将配置文件中的<strong>域名</strong>修改为<strong>IP地址</strong></p>
                </div>
              </div>
              <div class="step-item">
                <div class="step-number">2</div>
                <div class="step-content">
                  <h4>重新启动客户端</h4>
                  <p>保存配置文件后，重新启动FRP客户端</p>
                </div>
              </div>
              <div class="step-item">
                <div class="step-number">3</div>
                <div class="step-content">
                  <h4>使用IP地址访问</h4>
                  <p>使用 <code>IP地址:远程端口</code> 的方式进行访问</p>
                </div>
              </div>
            </div>
            <div class="example-box">
              <h4>示例：</h4>
              <p>将 <code>server_addr = "example.com"</code> 修改为 <code>server_addr = "192.168.1.100"</code></p>
              <p>然后通过 <code>http://192.168.1.100:8080</code> 访问服务</p>
            </div>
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
            <h4>Q: 为什么有时候域名无法访问，但IP可以？</h4>
            <p>A: 可能是DNS解析问题、网络环境限制或域名配置问题。使用IP地址可以绕过DNS解析环节。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 如何知道服务器的IP地址？</h4>
            <p>A: 可以在套餐管理的配置文件中查看，或者联系服务提供商获取服务器IP地址。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 修改配置文件后需要重启客户端吗？</h4>
            <p>A: 是的，修改配置文件后必须重启FRP客户端才能使新配置生效。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 远程端口在哪里查看？</h4>
            <p>A: 在套餐管理的通道列表中可以看到每个通道对应的远程端口号。</p>
          </div>
        </div>
      </div>

      <!-- 重要提示 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><InfoFilled /></el-icon>
          重要提示
        </h2>
        
        <div class="tips-grid">
          <div class="tip-card">
            <div class="tip-icon">🌐</div>
            <h4>访问格式</h4>
            <p>域名:端口 或 IP:端口</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🔧</div>
            <h4>配置修改</h4>
            <p>域名改IP可解决连接问题</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🔄</div>
            <h4>重启生效</h4>
            <p>修改配置后需要重启客户端</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">📋</div>
            <h4>端口查看</h4>
            <p>在套餐管理中查看远程端口</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🛠️</div>
            <h4>故障排除</h4>
            <p>优先尝试IP地址访问</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">💡</div>
            <h4>使用建议</h4>
            <p>建议保存备用的IP配置</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Warning, Tools, QuestionFilled, InfoFilled } from '@element-plus/icons-vue'

// 页面标题
document.title = '特别说明 - FRP内网穿透'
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
  background: linear-gradient(135deg, #fdf6ec 0%, #fef0e6 100%);
  border-radius: 12px;
  border: 1px solid #f0c674;
}

.tutorial-header h1 {
  font-size: 32px;
  color: #e6a23c;
  margin-bottom: 10px;
  font-weight: 600;
}

.tutorial-desc {
  font-size: 16px;
  color: #606266;
  margin: 0;
}

.tutorial-content {
  display: flex;
  flex-direction: column;
  gap: 40px;
}

.tutorial-section {
  background: #ffffff;
  border-radius: 12px;
  padding: 30px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  border: 1px solid #ebeef5;
}

.tutorial-section h2 {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 24px;
  color: #e6a23c;
  margin-bottom: 20px;
  font-weight: 600;
}

.note-card {
  display: flex;
  gap: 20px;
  padding: 25px;
  border-radius: 12px;
  margin: 20px 0;
}

.success-card {
  background: var(--el-color-success-light-9);
  border: 1px solid var(--el-color-success-light-5);
}

.warning-card {
  background: var(--el-color-warning-light-9);
  border: 1px solid var(--el-color-warning-light-5);
}

.note-icon {
  font-size: 32px;
  flex-shrink: 0;
  margin-top: 5px;
}

.note-content {
  flex: 1;
}

.note-content h3 {
  font-size: 18px;
  color: #303133;
  margin-bottom: 10px;
  font-weight: 600;
}

.note-content p {
  line-height: 1.6;
  color: #606266;
  margin-bottom: 15px;
}

.access-formula {
  margin: 20px 0;
  text-align: center;
}

.formula-box {
  display: inline-flex;
  align-items: center;
  padding: 15px 25px;
  background: #f5f7fa;
  border-radius: 8px;
  border: 2px solid #67c23a;
  font-size: 18px;
  font-weight: 600;
}

.formula-text {
  color: #303133;
}

.formula-highlight {
  color: #67c23a;
  background: #f0f9ff;
  padding: 4px 8px;
  border-radius: 4px;
  margin: 0 5px;
}

.example-box {
  background: #f5f7fa;
  padding: 15px;
  border-radius: 8px;
  margin-top: 15px;
  border: 1px solid #dcdfe6;
}

.example-box h4 {
  color: #303133;
  margin-bottom: 8px;
  font-weight: 600;
}

.example-box p {
  margin: 5px 0;
  font-family: 'Courier New', monospace;
  color: #606266;
}

.example-box code {
  background: #ecf5ff;
  color: #409eff;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Courier New', monospace;
}

.solution-steps {
  margin: 20px 0;
}

.step-item {
  display: flex;
  gap: 15px;
  margin-bottom: 20px;
  align-items: flex-start;
}

.step-number {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #e6a23c;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  flex-shrink: 0;
  margin-top: 5px;
}

.step-content h4 {
  color: #303133;
  margin-bottom: 5px;
  font-weight: 600;
}

.step-content p {
  color: #606266;
  margin: 0;
  line-height: 1.5;
}

.faq-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.faq-item {
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;
  border-left: 4px solid #409eff;
  border: 1px solid #dcdfe6;
}

.faq-item h4 {
  color: #303133;
  margin-bottom: 10px;
  font-weight: 600;
}

.faq-item p {
  color: #606266;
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
  background: #ffffff;
  border-radius: 12px;
  padding: 20px;
  text-align: center;
  transition: transform 0.2s;
  border: 1px solid #dcdfe6;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.tip-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.tip-icon {
  font-size: 32px;
  margin-bottom: 10px;
}

.tip-card h4 {
  color: #303133;
  margin-bottom: 8px;
  font-weight: 600;
}

.tip-card p {
  color: #606266;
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
  
  .note-card {
    flex-direction: column;
    text-align: center;
  }
  
  .step-item {
    flex-direction: column;
    text-align: center;
  }
  
  .tips-grid {
    grid-template-columns: 1fr;
  }
  
  .formula-box {
    flex-direction: column;
    gap: 10px;
  }
}
</style>
