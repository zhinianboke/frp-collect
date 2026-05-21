<template>
  <div class="tutorial-container">
    <div class="tutorial-header">
      <h1>苹果客户端使用教程</h1>
      <p class="tutorial-desc">iOS设备FRP客户端使用指南</p>
    </div>

    <div class="tutorial-content">
      <div class="tutorial-section">
        <h2>
          <el-icon><Apple /></el-icon>
          苹果教程
        </h2>
        
        <div class="message-card">
          <div class="message-icon">🍎</div>
          <div class="message-content">
            <p>本人穷逼，没有苹果设备，参照windows自行研究</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Apple } from '@element-plus/icons-vue'

// 页面标题
document.title = '苹果教程 - FRP内网穿透'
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
  background: linear-gradient(135deg, #f5f5f7 0%, #e8e8ed 100%);
  border-radius: 12px;
}

.tutorial-header h1 {
  font-size: 32px;
  color: #1d1d1f;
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
  color: #1d1d1f;
  margin-bottom: 20px;
  font-weight: 600;
}

.message-card {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 30px;
  background: var(--el-fill-color-lighter);
  border-radius: 12px;
  border: 1px solid var(--el-border-color-light);
}

.message-icon {
  font-size: 48px;
  flex-shrink: 0;
}

.message-content {
  flex: 1;
}

.message-content p {
  font-size: 18px;
  color: var(--el-text-color-primary);
  margin: 0;
  line-height: 1.6;
  font-weight: 500;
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
  
  .message-card {
    flex-direction: column;
    text-align: center;
    padding: 20px;
  }
  
  .message-content p {
    font-size: 16px;
  }
}
</style>
