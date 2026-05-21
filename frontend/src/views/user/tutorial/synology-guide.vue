<template>
  <div class="tutorial-container">
    <div class="tutorial-header">
      <h1>群辉NAS使用教程</h1>
      <p class="tutorial-desc">详细介绍在群辉NAS系统中安装和配置FRP客户端的方法</p>
    </div>

    <div class="tutorial-content">
      <!-- 群辉NAS教程 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><Box /></el-icon>
          群辉NAS配置步骤
        </h2>
        
        <!-- 第一步：进入套件中心 -->
        <div class="tutorial-step">
          <h3>第一步：进入套件中心</h3>
          <div class="tutorial-text">
            <p>登录群辉NAS系统后，在主界面找到并点击<strong>套件中心</strong>：</p>
            <ul>
              <li>在群辉DSM主界面寻找套件中心图标</li>
              <li>点击进入套件管理界面</li>
              <li>准备安装第三方FRP套件</li>
            </ul>
            <p class="tip">💡 套件中心是群辉NAS安装应用的统一管理平台</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/3439810794.png" alt="进入套件中心" />
            <p class="image-caption">群辉NAS主界面 - 点击套件中心</p>
          </div>
        </div>

        <!-- 第二步：添加套件来源 -->
        <div class="tutorial-step">
          <h3>第二步：添加第三方套件来源</h3>
          <div class="tutorial-text">
            <p>由于FRP不在官方套件库中，需要添加第三方来源：</p>
            <ol>
              <li>点击套件中心的<strong>设置</strong>按钮</li>
              <li>选择<strong>套件来源</strong>选项卡</li>
              <li>点击<strong>新增</strong>按钮</li>
            </ol>
            <p class="info">ℹ️ 第三方套件来源可以提供官方套件库没有的应用</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/2213606148.png" alt="套件设置" />
            <p class="image-caption">点击设置进入套件来源管理</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/2607645970.png" alt="新增来源" />
            <p class="image-caption">点击新增按钮添加套件来源</p>
          </div>
        </div>

        <!-- 第三步：配置套件来源 -->
        <div class="tutorial-step">
          <h3>第三步：配置套件来源地址</h3>
          <div class="tutorial-text">
            <p>在弹出的对话框中填写套件来源信息：</p>
            <ul>
              <li><strong>名称</strong>：可以随便填写（如：第三方套件）</li>
              <li><strong>位置</strong>：填写 <code>https://spk7.imnks.com/</code></li>
              <li>点击<strong>确定</strong>保存设置</li>
            </ul>
            <p class="warning">⚠️ 注意：请确保网络连接正常，以便访问第三方套件源</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/2519317534.png" alt="配置来源" />
            <p class="image-caption">填写套件来源名称和地址</p>
          </div>
        </div>

        <!-- 第四步：搜索并安装FRP -->
        <div class="tutorial-step">
          <h3>第四步：搜索并安装FRP套件</h3>
          <div class="tutorial-text">
            <p>添加套件来源后，搜索并安装FRP：</p>
            <ol>
              <li>点击<strong>所有套件</strong>选项卡</li>
              <li>在搜索框中输入<strong>frp</strong></li>
              <li>找到FRP套件后点击<strong>安装套件</strong></li>
              <li>在弹出的许可协议窗口点击<strong>同意</strong></li>
            </ol>
            <p class="info">ℹ️ 安装过程可能需要几分钟，请耐心等待</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/1397000697.png" alt="搜索FRP" />
            <p class="image-caption">搜索FRP套件并点击安装</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/1628654193.png" alt="同意安装" />
            <p class="image-caption">同意许可协议完成安装</p>
          </div>
        </div>

        <!-- 第五步：打开FRP套件 -->
        <div class="tutorial-step">
          <h3>第五步：打开FRP套件</h3>
          <div class="tutorial-text">
            <p>安装完成后，启动FRP套件：</p>
            <ol>
              <li>切换到<strong>已安装</strong>选项卡</li>
              <li>找到<strong>frpc</strong>套件</li>
              <li>点击<strong>打开</strong>按钮</li>
            </ol>
            <p class="success">✅ 成功打开后将进入FRP配置界面</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/2627197054.png" alt="打开FRP" />
            <p class="image-caption">在已安装套件中找到并打开frpc</p>
          </div>
        </div>

        <!-- 第六步：配置FRP -->
        <div class="tutorial-step">
          <h3>第六步：配置FRP客户端</h3>
          <div class="tutorial-text">
            <p>在FRP配置界面中导入套餐配置：</p>
            <ol>
              <li>清空配置文件中的原有内容</li>
              <li>将套餐中的配置文件<strong>全部内容</strong>复制进来</li>
              <li>注意是<strong>全部替换</strong>，不是追加内容</li>
              <li>修改完成后点击<strong>保存</strong>按钮</li>
            </ol>
            <p class="warning">⚠️ 重要：必须完全替换配置内容，不要保留任何原有配置</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/509328126.png" alt="配置FRP" />
            <p class="image-caption">替换配置文件内容并保存</p>
          </div>
        </div>

        <!-- 端口说明 -->
        <div class="tutorial-step">
          <h3>重要提示：确认本地端口</h3>
          <div class="tutorial-text">
            <p>群辉NAS的端口设置说明：</p>
            <ul>
              <li>群辉NAS的默认端口通常是<strong>5000</strong>（HTTP）或<strong>5001</strong>（HTTPS）</li>
              <li>您可以通过浏览器地址栏查看当前使用的端口</li>
              <li>确保通道配置中的<strong>本地端口</strong>与群辉实际端口一致</li>
            </ul>
            <p class="tip">💡 例如：如果您通过 http://192.168.1.100:5000 访问群辉，那么本地端口就是5000</p>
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
            <h4>Q: 无法添加第三方套件来源怎么办？</h4>
            <p>A: 请检查网络连接，确认群辉系统版本支持第三方套件，或者尝试其他套件源地址。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 搜索不到FRP套件怎么办？</h4>
            <p>A: 请确认已正确添加套件来源，刷新套件中心页面，或者检查套件源是否可用。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 安装FRP套件失败怎么办？</h4>
            <p>A: 请检查群辉系统空间是否充足，网络连接是否稳定，必要时重启群辉系统。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 如何确认群辉的端口号？</h4>
            <p>A: 查看浏览器地址栏，或者在群辉控制面板的"网络"设置中查看端口配置。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 配置后无法远程访问怎么办？</h4>
            <p>A: 请检查本地端口是否正确，确认配置文件是否完整替换，检查网络防火墙设置。</p>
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
            <div class="tip-icon">🏠</div>
            <h4>DSM系统</h4>
            <p>确保群辉DSM系统正常运行</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">📦</div>
            <h4>套件来源</h4>
            <p>正确添加第三方套件来源</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🔄</div>
            <h4>配置替换</h4>
            <p>完全替换配置，不要追加</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🔌</div>
            <h4>端口确认</h4>
            <p>通过浏览器地址确认端口</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🌐</div>
            <h4>网络访问</h4>
            <p>配置成功后可远程访问NAS</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🛡️</div>
            <h4>安全设置</h4>
            <p>注意防火墙和安全策略</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Box, QuestionFilled, Sunny } from '@element-plus/icons-vue'

// 页面标题
document.title = '群辉NAS教程 - FRP内网穿透'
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
  background: linear-gradient(135deg, #ff6900 0%, #fcb900 100%);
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
  color: #ff6900;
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
  border-left: 4px solid #ff6900;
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
}
</style>
