<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">链接管理</h1>
      <p class="page-description">管理各种协议类型的链接配置</p>
    </div>

    <!-- 协议类型选项卡 -->
    <div class="tabs-container">
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane label="TCP链接" name="tcp">
          <TcpLinks />
        </el-tab-pane>
        <el-tab-pane label="UDP链接" name="udp">
          <UdpLinks />
        </el-tab-pane>
        <el-tab-pane label="HTTP链接" name="http">
          <HttpLinks />
        </el-tab-pane>
        <el-tab-pane label="HTTPS链接" name="https">
          <HttpsLinks />
        </el-tab-pane>
        <el-tab-pane label="STCP链接" name="stcp">
          <StcpLinks />
        </el-tab-pane>
        <el-tab-pane label="SUDP链接" name="sudp">
          <SudpLinks />
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import TcpLinks from './tcp.vue'
import UdpLinks from './udp.vue'
import HttpLinks from './http.vue'
import HttpsLinks from './https.vue'
import StcpLinks from './stcp.vue'
import SudpLinks from './sudp.vue'

// 当前激活的选项卡
const activeTab = ref('tcp')

// 切换选项卡
const handleTabChange = (tabName: string) => {
  activeTab.value = tabName
}
</script>

<style scoped>
.tabs-container {
  margin-top: 20px;
}

:deep(.el-tabs__content) {
  padding-top: 20px;
}
</style>
