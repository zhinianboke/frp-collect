<template>
  <div class="tutorial-container">
    <div class="tutorial-header">
      <h1>飞牛NAS使用教程</h1>
      <p class="tutorial-desc">详细介绍在飞牛NAS系统中安装和配置FRP客户端的方法</p>
    </div>

    <div class="tutorial-content">
      <!-- 飞牛NAS教程 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><Monitor /></el-icon>
          飞牛NAS配置步骤
        </h2>
        
        <!-- 第一步：进入应用中心 -->
        <div class="tutorial-step">
          <h3>第一步：进入应用中心</h3>
          <div class="tutorial-text">
            <p>登录飞牛NAS系统后，在主界面找到并点击<strong>应用中心</strong>：</p>
            <ul>
              <li>在飞牛NAS主界面寻找应用中心图标</li>
              <li>点击进入应用商店</li>
              <li>准备搜索和安装FRP应用</li>
            </ul>
            <p class="tip">💡 应用中心是飞牛NAS安装第三方应用的统一入口</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/3344271048.png" alt="进入应用中心" />
            <p class="image-caption">飞牛NAS主界面 - 点击应用中心</p>
          </div>
        </div>

        <!-- 第二步：搜索并安装FRP -->
        <div class="tutorial-step">
          <h3>第二步：搜索并安装FRP</h3>
          <div class="tutorial-text">
            <p>在应用中心中搜索并安装FRP应用：</p>
            <ol>
              <li>在搜索框中输入<strong>frp</strong></li>
              <li>找到FRP应用后点击<strong>安装</strong></li>
              <li>选择要安装的磁盘位置</li>
              <li>确认安装设置</li>
            </ol>
            <p class="info">ℹ️ 建议选择空间充足的磁盘进行安装</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/1237296744.png" alt="搜索安装FRP" />
            <p class="image-caption">搜索FRP应用并选择安装位置</p>
          </div>
        </div>

        <!-- 第三步：完成安装设置 -->
        <div class="tutorial-step">
          <h3>第三步：完成安装设置</h3>
          <div class="tutorial-text">
            <p>按照安装向导完成FRP的安装：</p>
            <ol>
              <li>点击<strong>下一步</strong>继续安装</li>
              <li>在最后一步<strong>勾选</strong>相关选项</li>
              <li>点击<strong>确定</strong>完成安装</li>
            </ol>
            <p class="warning">⚠️ 注意：请确保勾选必要的选项，这样安装完成后可以直接使用</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/1222195772.png" alt="完成安装" />
            <p class="image-caption">安装最后一步 - 勾选选项并确定</p>
          </div>
        </div>

        <!-- 第四步：配置FRP -->
        <div class="tutorial-step">
          <h3>第四步：配置FRP客户端</h3>
          <div class="tutorial-text">
            <p>安装完成后，进行FRP配置：</p>
            <ol>
              <li>点击<strong>打开</strong>按钮启动FRP</li>
              <li>在弹出的配置界面中清空原有内容</li>
              <li>将套餐中的配置文件<strong>全部内容</strong>复制粘贴进来</li>
              <li>注意是<strong>全部替换</strong>，不是追加</li>
            </ol>
            <p class="warning">⚠️ 重要：必须完全替换配置内容，不要保留原有配置</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/1325525452.png" alt="打开FRP" />
            <p class="image-caption">安装完成后点击打开FRP应用</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/3246341842.png" alt="配置界面" />
            <p class="image-caption">FRP配置界面 - 替换为套餐配置文件内容</p>
          </div>
        </div>

        <!-- 第五步：确认端口设置 -->
        <div class="tutorial-step">
          <h3>第五步：确认本地端口设置</h3>
          <div class="tutorial-text">
            <p>确认飞牛NAS的本地端口设置：</p>
            <ul>
              <li>飞牛NAS的默认端口通常是<strong>5666</strong></li>
              <li>在飞牛NAS的<strong>系统信息</strong>中可以查看实际端口</li>
              <li>确保通道配置中的<strong>本地端口</strong>与飞牛NAS端口一致</li>
            </ul>
            <p class="success">✅ 端口匹配后，就可以通过公网地址访问飞牛NAS了</p>
          </div>
          <div class="tutorial-image">
            <img src="https://zhinianboke.com/usr/uploads/2025/03/2313691544.png" alt="查看端口" />
            <p class="image-caption">在系统信息中查看飞牛NAS的实际端口</p>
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
            <h4>Q: 找不到应用中心怎么办？</h4>
            <p>A: 请确认您的飞牛NAS系统版本支持应用中心功能，或者检查是否有权限访问。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 安装FRP时提示空间不足？</h4>
            <p>A: 请选择空间充足的磁盘进行安装，或者清理一些不必要的文件。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 配置后无法连接怎么办？</h4>
            <p>A: 请检查本地端口是否与飞牛NAS实际端口一致，确认配置文件是否完整替换。</p>
          </div>
          
          <div class="faq-item">
            <h4>Q: 如何确认飞牛NAS的端口？</h4>
            <p>A: 在飞牛NAS系统设置的"系统信息"中可以查看当前使用的端口号。</p>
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
            <h4>NAS系统</h4>
            <p>确保飞牛NAS系统正常运行</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">📦</div>
            <h4>应用安装</h4>
            <p>选择合适的磁盘位置安装</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🔄</div>
            <h4>配置替换</h4>
            <p>完全替换配置，不要追加</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🔌</div>
            <h4>端口匹配</h4>
            <p>确保本地端口与NAS端口一致</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">🌐</div>
            <h4>网络访问</h4>
            <p>配置成功后可远程访问NAS</p>
          </div>
          
          <div class="tip-card">
            <div class="tip-icon">⚙️</div>
            <h4>系统信息</h4>
            <p>通过系统信息查看端口设置</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Monitor, QuestionFilled, Sunny } from '@element-plus/icons-vue'

// 页面标题
document.title = '飞牛NAS教程 - FRP内网穿透'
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
  background: linear-gradient(135deg, var(--el-color-info-light-9) 0%, var(--el-color-info-light-8) 100%);
  border-radius: 12px;
}

.tutorial-header h1 {
  font-size: 32px;
  color: var(--el-color-info);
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
  color: var(--el-color-info);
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
  border-left: 4px solid var(--el-color-info);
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
