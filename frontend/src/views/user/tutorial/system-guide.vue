<template>
  <div class="tutorial-container">
    <div class="tutorial-header">
      <h1>系统使用教程</h1>
      <p class="tutorial-desc">快速上手FRP内网穿透服务，轻松实现内网设备公网访问</p>
    </div>

    <div class="tutorial-content">
      <!-- 服务器管理教程 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><Monitor /></el-icon>
          服务器管理
        </h2>
        <div class="tutorial-text">
          <p>在服务器管理页面，您可以选择合适的服务器进行购买或试用：</p>
          <ul>
            <li><strong>购买按钮</strong>：支付后即可在套餐管理中看到对应的服务器套餐</li>
            <li><strong>试用按钮</strong>：免费试用，无需付费即可在套餐管理中看到试用套餐</li>
          </ul>
          <p class="tip">💡 建议先试用服务器，测试网络质量后再决定是否购买</p>
        </div>
        <div class="tutorial-image">
          <img src="/img/jiaocheng/fuwuq.png" alt="服务器管理界面" />
          <p class="image-caption">服务器管理界面 - 选择服务器进行购买或试用</p>
        </div>
      </div>

      <!-- 套餐管理教程 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><Box /></el-icon>
          套餐管理
        </h2>
        <div class="tutorial-text">
          <p>购买或试用服务器后，在套餐管理页面进行配置：</p>
        </div>
        <div class="tutorial-image">
          <img src="/img/jiaocheng/taocanguanli.png" alt="套餐管理界面" />
          <p class="image-caption">套餐管理界面 - 管理您的服务器套餐</p>
        </div>

        <!-- 步骤1：添加通道 -->
        <div class="tutorial-step">
          <h3>步骤1：添加通道</h3>
          <p>点击<strong>通道</strong>按钮，配置需要映射的端口：</p>
          <div class="tutorial-image">
            <img src="/img/jiaocheng/tianjiatongdao.png" alt="添加通道" />
            <p class="image-caption">点击通道按钮添加端口映射</p>
          </div>
          <div class="tutorial-image">
            <img src="/img/jiaocheng/tinajia1.png" alt="配置通道" />
            <p class="image-caption">填写本地端口等信息，系统会自动分配公网端口</p>
          </div>
        </div>

        <!-- 步骤2：获取配置文件 -->
        <div class="tutorial-step">
          <h3>步骤2：获取配置文件</h3>
          <p>通道添加完成后，点击<strong>配置文件</strong>按钮：</p>
          <div class="tutorial-image">
            <img src="/img/jiaocheng/peizhiwenjian.png" alt="配置文件" />
            <p class="image-caption">查看FRP配置文件内容</p>
          </div>
        </div>

        <!-- 步骤3：下载客户端 -->
        <div class="tutorial-step">
          <h3>步骤3：下载客户端</h3>
          <p>根据您的操作系统下载对应的FRP客户端：</p>
          <div class="tutorial-image">
            <img src="/img/jiaocheng/kehuduan.png" alt="客户端下载" />
            <p class="image-caption">选择适合您系统的FRP客户端</p>
          </div>
          <div class="tutorial-text">
            <p class="tip">💡 如果您已经有FRP客户端，直接复制配置文件内容即可</p>
          </div>
        </div>
      </div>

      <!-- 使用流程总结 -->
      <div class="tutorial-section">
        <h2>
          <el-icon><List /></el-icon>
          使用流程总结
        </h2>
        <div class="tutorial-flow">
          <div class="flow-step">
            <div class="step-number">1</div>
            <div class="step-content">
              <h4>选择服务器</h4>
              <p>在服务器管理页面选择合适的服务器</p>
            </div>
          </div>
          <div class="flow-arrow">→</div>
          <div class="flow-step">
            <div class="step-number">2</div>
            <div class="step-content">
              <h4>购买/试用</h4>
              <p>点击购买或试用按钮获取服务器套餐</p>
            </div>
          </div>
          <div class="flow-arrow">→</div>
          <div class="flow-step">
            <div class="step-number">3</div>
            <div class="step-content">
              <h4>添加通道</h4>
              <p>在套餐管理中配置端口映射</p>
            </div>
          </div>
          <div class="flow-arrow">→</div>
          <div class="flow-step">
            <div class="step-number">4</div>
            <div class="step-content">
              <h4>获取配置</h4>
              <p>下载客户端和配置文件</p>
            </div>
          </div>
          <div class="flow-arrow">→</div>
          <div class="flow-step">
            <div class="step-number">5</div>
            <div class="step-content">
              <h4>开始使用</h4>
              <p>运行客户端，享受内网穿透服务</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Monitor, Box, List } from '@element-plus/icons-vue'

// 页面标题
document.title = '系统使用教程 - FRP内网穿透'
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
  border-left: 4px solid var(--el-color-primary);
}

.tutorial-flow {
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
  background: var(--el-color-primary);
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
  color: var(--el-color-primary);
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
  
  .tutorial-flow {
    flex-direction: column;
  }
  
  .flow-arrow {
    transform: rotate(90deg);
  }
}
</style>
