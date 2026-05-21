<template>
  <div class="layout-container">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '240px'" class="sidebar">
      <div class="logo-container">
        <div v-if="!isCollapse" class="logo-placeholder">FRP</div>
        <span v-if="!isCollapse" class="logo-text">FRP管理系统</span>
        <el-icon v-else class="logo-icon"><Monitor /></el-icon>
      </div>
      
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :unique-opened="true"
        router
        class="sidebar-menu"
      >
        <template v-for="item in menuItems" :key="item.path">
          <el-menu-item
            v-if="!item.children"
            :index="item.path"
            :disabled="item.disabled"
          >
            <el-icon v-if="item.icon" class="menu-icon"><component :is="item.icon" /></el-icon>
            <template #title>{{ item.title }}</template>
          </el-menu-item>
          
          <el-sub-menu v-else :index="item.path">
            <template #title>
              <el-icon v-if="item.icon" class="menu-icon"><component :is="item.icon" /></el-icon>
              <span>{{ item.title }}</span>
            </template>
            <el-menu-item
              v-for="child in item.children"
              :key="child.path"
              :index="child.path"
              :disabled="child.disabled"
            >
              <el-icon v-if="child.icon" class="menu-icon"><component :is="child.icon" /></el-icon>
              <template #title>{{ child.title }}</template>
            </el-menu-item>
          </el-sub-menu>
        </template>
      </el-menu>
    </el-aside>

    <!-- 主要内容区域 -->
    <el-container class="main-container">
      <!-- 顶部导航栏 -->
      <el-header class="header">
        <div class="header-left">
          <el-button
            type="text"
            @click="toggleSidebar"
            class="collapse-btn"
          >
            <el-icon><Expand v-if="isCollapse" /><Fold v-else /></el-icon>
          </el-button>
          
          <el-breadcrumb separator="/" class="breadcrumb">
            <el-breadcrumb-item
              v-for="item in breadcrumbItems"
              :key="item.path"
              :to="item.path"
            >
              {{ item.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <div class="header-right">
          <!-- 主题切换 -->
          <el-dropdown @command="handleThemeChange" class="theme-dropdown">
            <el-button type="text" class="header-btn">
              <el-icon><Brush /></el-icon>
              <span v-if="!isMobile">主题</span>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item
                  v-for="theme in themes"
                  :key="theme.name"
                  :command="theme.name"
                  :class="{ 'is-active': currentTheme === theme.name }"
                >
                  <div class="theme-item">
                    <div
                      class="theme-color"
                      :style="{ background: theme.gradient || theme.primary }"
                    ></div>
                    <span>{{ theme.label }}</span>
                  </div>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>

          <!-- 用户信息 -->
          <el-dropdown @command="handleUserCommand" class="user-dropdown">
            <div class="user-info">
              <el-avatar :size="32" :src="userAvatar" class="user-avatar">
                {{ userName.charAt(0).toUpperCase() }}
              </el-avatar>
              <span v-if="!isMobile" class="user-name">{{ userName }}</span>
              <el-icon class="user-arrow"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  个人中心
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 主要内容 -->
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade-transform" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Monitor, Expand, Fold, Brush, ArrowDown, User, Setting, SwitchButton,
  DataBoard, UserFilled, Document, Reading, Platform, Iphone, Apple, Warning, Service, DocumentCopy,
  Collection, Timer, Link, Download, ChatDotRound, Goods, Wallet
} from '@element-plus/icons-vue'

import { useAuthStore } from '@/stores/auth'
import { useThemeStore, themes } from '@/stores/theme'
import { generateAvatar } from '@/utils'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const themeStore = useThemeStore()

// 响应式状态
const isCollapse = ref(false)
const isMobile = ref(false)

// 计算属性
const userName = computed(() => authStore.userName)
const userEmail = computed(() => authStore.userEmail)
const userAvatar = computed(() => generateAvatar(userEmail.value, 32))
const currentTheme = computed(() => themeStore.currentTheme)
const activeMenu = computed(() => route.path)

// 面包屑导航
const breadcrumbItems = computed(() => {
  const matched = route.matched.filter(item => item.meta && item.meta.title)
  return matched.map(item => ({
    path: item.path,
    title: item.meta.title
  }))
})

// 菜单项
const menuItems = computed(() => {
  const userRole = authStore.userRole
  const menuList = []

  // 仪表板 - 所有用户都可以访问
  menuList.push({
    path: '/dashboard',
    title: '仪表板',
    icon: 'DataBoard'
  })

  // 超级管理员专用菜单
  if (userRole === 'SUPER_ADMIN') {
    menuList.push(
      {
        path: '/users',
        title: '用户管理',
        icon: 'User'
      },
      {
        path: '/all-servers',
        title: '服务器信息',
        icon: 'Monitor'
      },
      {
        path: '/all-orders',
        title: '订单管理',
        icon: 'Document'
      },
      {
        path: '/email-config',
        title: '邮箱配置',
        icon: 'Message'
      }
    )
  }

  // 管理员专用菜单
  if (userRole === 'ADMIN') {
    menuList.push(
      {
        path: '/servers',
        title: '服务器管理',
        icon: 'Monitor'
      },
      {
        path: '/managed-users',
        title: '用户管理',
        icon: 'User'
      },
      {
        path: '/sources',
        title: '货源管理',
        icon: 'Goods'
      },
      {
        path: '/links',
        title: '链接管理',
        icon: 'Link',
        children: [
          { path: '/links-tcp', title: 'TCP链接', icon: 'Link' },
          { path: '/links-udp', title: 'UDP链接', icon: 'Link' },
          { path: '/links-http', title: 'HTTP链接', icon: 'Link' },
          { path: '/links-https', title: 'HTTPS链接', icon: 'Link' },
          { path: '/links-stcp', title: 'STCP链接', icon: 'Link' },
          { path: '/links-sudp', title: 'SUDP链接', icon: 'Link' }
        ]
      },
      {
        path: '/payment-methods',
        title: '支付方式',
        icon: 'Wallet'
      },
      {
        path: '/payment-channels',
        title: '支付渠道',
        icon: 'DocumentCopy'
      },
      {
        path: '/support-config',
        title: '售后服务',
        icon: 'Service'
      },
      {
        path: '/finance',
        title: '财务管理',
        icon: 'Wallet'
      },
      {
        path: '/project-install',
        title: '项目安装',
        icon: 'Download',
        children: [
          { path: '/project-install/frps', title: 'FRPS安装', icon: 'Monitor' },
          { path: '/project-install/xianyu', title: '闲鱼自动回复安装', icon: 'ChatDotRound' }
        ]
      },
      {
        path: '/system',
        title: '系统设置',
        icon: 'Setting',
        children: [
          { path: '/system/datadict', title: '数据字典', icon: 'Collection' },
          { path: '/system/scheduled-tasks', title: '定时任务', icon: 'Timer' }
        ]
      }
    )
  }

  // 普通用户菜单
  if (userRole === 'USER') {
    menuList.push(
      {
        path: '/available-servers',
        title: '服务器管理',
        icon: 'Monitor'
      },
      {
        path: '/packages',
        title: '套餐管理',
        icon: 'Goods'
      },
      {
        path: '/orders',
        title: '订单信息',
        icon: 'Document'
      },
      {
        path: '/user-links',
        title: '链接管理',
        icon: 'Connection',
        children: [
          {
            path: '/user-links-tcp',
            title: 'TCP链接',
            icon: 'Connection'
          },
          {
            path: '/user-links-udp',
            title: 'UDP链接',
            icon: 'Connection'
          },
          {
            path: '/user-links-http',
            title: 'HTTP链接',
            icon: 'Connection'
          },
          {
            path: '/user-links-https',
            title: 'HTTPS链接',
            icon: 'Connection'
          },
          {
            path: '/user-links-stcp',
            title: 'STCP链接',
            icon: 'Connection'
          },
          {
            path: '/user-links-sudp',
            title: 'SUDP链接',
            icon: 'Connection'
          }
        ]
      },
      {
        path: '/tutorial',
        title: '使用教程',
        icon: 'Document',
        children: [
          {
            path: '/tutorial/system-guide',
            title: '系统使用教程',
            icon: 'Reading'
          },
          {
            path: '/tutorial/special-notes',
            title: '特别说明',
            icon: 'Warning'
          },
          {
            path: '/tutorial/windows-guide',
            title: 'Windows教程',
            icon: 'Platform'
          },
          {
            path: '/tutorial/linux-guide',
            title: 'Linux教程',
            icon: 'Monitor'
          },
          {
            path: '/tutorial/android-guide',
            title: '安卓教程',
            icon: 'Iphone'
          },
          {
            path: '/tutorial/ios-guide',
            title: '苹果教程',
            icon: 'Apple'
          },
          {
            path: '/tutorial/fnnas-guide',
            title: '飞牛NAS教程',
            icon: 'Monitor'
          },
          {
            path: '/tutorial/synology-guide',
            title: '群辉NAS教程',
            icon: 'Monitor'
          },
          {
            path: '/tutorial/docker-guide',
            title: 'Docker部署教程',
            icon: 'Setting'
          }
        ]
      },
      {
        path: '/customer-service',
        title: '客服服务',
        icon: 'Service'
      }
    )
  }

  // 个人中心 - 所有用户都可以访问
  menuList.push({
    path: '/profile',
    title: '个人中心',
    icon: 'UserFilled'
  })

  return menuList
})

// 方法
const toggleSidebar = () => {
  isCollapse.value = !isCollapse.value
}

const handleThemeChange = (themeName: string) => {
  themeStore.setTheme(themeName)
  ElMessage.success('主题切换成功')
}

const handleUserCommand = async (command: string) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'logout':
      try {
        await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        await authStore.logout()
        ElMessage.success('退出登录成功')
        router.push('/login')
      } catch (error) {
        // 用户取消
      }
      break
  }
}

// 检查是否为移动设备
const checkMobile = () => {
  isMobile.value = window.innerWidth < 768
  if (isMobile.value) {
    isCollapse.value = true
  }
}

// 生命周期
onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
})

// 监听路由变化，移动端自动收起侧边栏
watch(route, () => {
  if (isMobile.value) {
    isCollapse.value = true
  }
})
</script>

<style scoped>
.layout-container {
  height: 100vh;
  display: flex;
}

.sidebar {
  background: var(--el-bg-color);
  border-right: 1px solid var(--el-border-color-darker);
  transition: width 0.3s;
  box-shadow: 2px 0 6px rgba(0, 0, 0, 0.06);
}

.logo-container {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 16px;
  border-bottom: 1px solid var(--el-border-color-darker);
  background: var(--el-fill-color);
}

.logo {
  height: 32px;
  margin-right: 8px;
}

.logo-placeholder {
  width: 40px;
  height: 32px;
  background: linear-gradient(135deg, var(--el-color-primary), var(--el-color-success));
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: bold;
  font-size: 12px;
  margin-right: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.logo-text {
  font-size: 18px;
  font-weight: bold;
  color: var(--el-color-primary);
}

.logo-icon {
  font-size: 24px;
  color: var(--el-color-primary);
}

.sidebar-menu {
  border: none;
  height: calc(100vh - 60px);
  overflow-y: auto;
  background-color: var(--el-bg-color);
}

/* 菜单项默认状态 - 深色文字，透明背景 */
.sidebar-menu .el-menu-item,
.sidebar-menu .el-sub-menu__title {
  color: var(--el-text-color-regular) !important;
  font-weight: 500;
  background-color: transparent;
  margin: 2px 8px;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.sidebar-menu .el-menu-item span,
.sidebar-menu .el-sub-menu__title span {
  color: var(--el-text-color-regular) !important;
  font-weight: 500;
}

.sidebar-menu .el-menu-item.is-active {
  color: #ffffff !important;
  background-color: var(--el-color-primary) !important;
  font-weight: 600;
  border-radius: 6px;
  margin: 2px 8px;
}

.sidebar-menu .el-menu-item.is-active span {
  color: #ffffff !important;
  font-weight: 600;
}

/* 菜单项hover状态 - 主题色背景，白色文字，高对比度 */
.sidebar-menu .el-menu-item:hover,
.sidebar-menu .el-sub-menu__title:hover {
  background-color: var(--el-color-primary) !important;
  color: #ffffff !important;
  transform: translateX(2px);
}

.sidebar-menu .el-menu-item:hover span,
.sidebar-menu .el-sub-menu__title:hover span {
  color: #ffffff !important;
}

/* 已选中菜单项的hover状态 - 保持高对比度 */
.sidebar-menu .el-menu-item.is-active:hover {
  color: #ffffff !important;
  background-color: var(--el-color-primary) !important;
  opacity: 0.9;
  transform: translateX(2px);
  transition: all 0.2s ease;
}

.sidebar-menu .el-menu-item.is-active:hover span {
  color: #ffffff !important;
}

.sidebar-menu .el-menu-item.is-active:hover .el-icon {
  color: #ffffff !important;
}

/* 菜单图标样式 */
.sidebar-menu .el-icon {
  width: 16px;
  height: 16px;
  margin-right: 8px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: var(--el-text-color-regular) !important;
  transition: color 0.2s ease;
}

/* 激活状态的图标 - 白色 */
.sidebar-menu .el-menu-item.is-active .el-icon {
  color: #ffffff !important;
}

/* hover状态的图标 - 白色 */
.sidebar-menu .el-menu-item:hover .el-icon,
.sidebar-menu .el-sub-menu__title:hover .el-icon {
  color: #ffffff !important;
}

.sidebar-menu .el-menu-item .el-icon,
.sidebar-menu .el-sub-menu__title .el-icon {
  min-width: 16px;
  font-size: 16px;
}

/* 专门的菜单图标样式 */
.menu-icon {
  width: 16px !important;
  height: 16px !important;
  font-size: 16px !important;
  margin-right: 8px !important;
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
  flex-shrink: 0 !important;
  vertical-align: middle !important;
}

/* 暗色主题适配 */
html.dark .sidebar-menu .el-menu-item,
html.dark .sidebar-menu .el-sub-menu__title {
  color: rgba(255, 255, 255, 0.85) !important;
}

html.dark .sidebar-menu .el-menu-item span,
html.dark .sidebar-menu .el-sub-menu__title span {
  color: rgba(255, 255, 255, 0.85) !important;
}

html.dark .sidebar-menu .el-icon {
  color: rgba(255, 255, 255, 0.75) !important;
}

/* 暗色主题下的hover和激活状态保持不变，因为已经使用白色文字 */

.main-container {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.header {
  background: var(--el-bg-color);
  border-bottom: 1px solid var(--el-border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
}

.header-left {
  display: flex;
  align-items: center;
}

.collapse-btn {
  margin-right: 16px;
}

.breadcrumb {
  font-size: 14px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-btn {
  display: flex;
  align-items: center;
  gap: 4px;
}

.theme-dropdown,
.user-dropdown {
  cursor: pointer;
}

.theme-item {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--el-text-color-regular);
  font-weight: 500;
}

.theme-color {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  border: 1px solid var(--el-border-color);
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.user-name {
  font-size: 14px;
}

.user-arrow {
  font-size: 12px;
  transition: transform 0.3s;
}

/* 主题下拉菜单样式优化 - 提高对比度 */
.theme-dropdown .el-dropdown-menu__item {
  color: var(--el-text-color-regular) !important;
  font-weight: 500;
}

.theme-dropdown .el-dropdown-menu__item:hover {
  background-color: var(--el-color-primary) !important;
  color: #ffffff !important;
}

.theme-dropdown .el-dropdown-menu__item:hover .theme-item {
  color: #ffffff !important;
}

.theme-dropdown .el-dropdown-menu__item.is-active {
  background-color: var(--el-color-primary-light-3) !important;
  color: var(--el-color-primary) !important;
  font-weight: 600;
}

.theme-dropdown .el-dropdown-menu__item.is-active .theme-item {
  color: var(--el-color-primary) !important;
  font-weight: 600;
}

/* 用户下拉菜单样式优化 - 提高对比度 */
.user-dropdown .el-dropdown-menu__item {
  color: var(--el-text-color-regular) !important;
  font-weight: 500;
}

.user-dropdown .el-dropdown-menu__item:hover {
  background-color: var(--el-color-primary) !important;
  color: #ffffff !important;
}

.main-content {
  background: var(--el-bg-color-page);
  overflow-y: auto;
}

/* 页面切换动画 */
.fade-transform-enter-active,
.fade-transform-leave-active {
  transition: all 0.3s;
}

.fade-transform-enter-from {
  opacity: 0;
  transform: translateX(30px);
}

.fade-transform-leave-to {
  opacity: 0;
  transform: translateX(-30px);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header {
    padding: 0 8px;
  }

  .header-right {
    gap: 8px;
  }

  .breadcrumb {
    display: none;
  }

  /* 移动端菜单图标优化 */
  .sidebar-menu .el-icon {
    width: 18px;
    height: 18px;
    font-size: 18px;
  }
}

/* 高分辨率屏幕优化 */
@media (min-resolution: 2dppx) {
  .sidebar-menu .el-icon {
    transform: translateZ(0);
    -webkit-font-smoothing: antialiased;
  }
}

/* 暗色模式优化 */
html.dark .sidebar {
  background: var(--el-bg-color-darker);
  border-right: 1px solid var(--el-border-color);
}

html.dark .logo-container {
  background: var(--el-bg-color-darker);
  border-bottom: 1px solid var(--el-border-color);
}

html.dark .sidebar-menu {
  background-color: var(--el-bg-color-darker);
}

html.dark .sidebar-menu .el-menu-item,
html.dark .sidebar-menu .el-sub-menu__title {
  color: var(--el-text-color-primary) !important;
}

html.dark .sidebar-menu .el-menu-item span,
html.dark .sidebar-menu .el-sub-menu__title span {
  color: var(--el-text-color-primary) !important;
}

html.dark .sidebar-menu .el-icon {
  color: var(--el-text-color-primary) !important;
}

/* 暗色模式下已选中菜单项的hover状态 - 保持高对比度 */
html.dark .sidebar-menu .el-menu-item.is-active:hover {
  color: #ffffff !important;
  background-color: var(--el-color-primary) !important;
  opacity: 0.9;
}

html.dark .sidebar-menu .el-menu-item.is-active:hover span {
  color: #ffffff !important;
}

html.dark .sidebar-menu .el-menu-item.is-active:hover .el-icon {
  color: #ffffff !important;
}

/* 暗色模式下的下拉菜单优化 */
html.dark .theme-dropdown .el-dropdown-menu__item,
html.dark .user-dropdown .el-dropdown-menu__item {
  color: rgba(255, 255, 255, 0.85) !important;
}

html.dark .theme-dropdown .el-dropdown-menu__item:hover,
html.dark .user-dropdown .el-dropdown-menu__item:hover {
  background-color: var(--el-color-primary) !important;
  color: #ffffff !important;
}

html.dark .theme-dropdown .el-dropdown-menu__item:hover .theme-item {
  color: #ffffff !important;
}

/* 确保图标在缩放时不会消失 */
@media (min-width: 769px) and (max-width: 1200px) {
  .sidebar-menu .el-icon {
    width: 16px;
    height: 16px;
    font-size: 16px;
    margin-right: 6px;
  }
}
</style>
