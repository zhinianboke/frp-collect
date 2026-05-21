import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { buildUrlWithInviteCode } from '@/utils/inviteCode'

// 路由配置
const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/auth/Login.vue'),
    meta: { requiresAuth: false, title: '用户登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/auth/Register.vue'),
    meta: { requiresAuth: false, title: '用户注册' }
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('@/layout/index.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '仪表板', icon: 'DataBoard' }
      },
      // 超级管理员专用
      {
        path: 'users',
        name: 'Users',
        component: () => import('@/views/users/index.vue'),
        meta: { title: '用户管理', icon: 'User', roles: ['SUPER_ADMIN'] }
      },
      {
        path: 'all-servers',
        name: 'AllServers',
        component: () => import('@/views/admin/all-servers.vue'),
        meta: { title: '服务器信息', icon: 'Monitor', roles: ['SUPER_ADMIN'] }
      },
      {
        path: 'all-orders',
        name: 'AllOrders',
        component: () => import('@/views/admin/all-orders.vue'),
        meta: { title: '订单管理', icon: 'Document', roles: ['SUPER_ADMIN'] }
      },
      {
        path: 'email-config',
        name: 'EmailConfig',
        component: () => import('@/views/admin/email-config.vue'),
        meta: { title: '邮箱配置', icon: 'Message', roles: ['SUPER_ADMIN'] }
      },

      // 管理员功能
      {
        path: 'servers',
        name: 'Servers',
        component: () => import('@/views/servers/index.vue'),
        meta: { title: '服务器管理', icon: 'Monitor', roles: ['ADMIN'] }
      },
      {
        path: 'managed-users',
        name: 'ManagedUsers',
        component: () => import('@/views/admin/managed-users.vue'),
        meta: { title: '用户管理', icon: 'User', roles: ['ADMIN'] }
      },
      {
        path: 'sources',
        name: 'Sources',
        component: () => import('@/views/admin/sources.vue'),
        meta: { title: '货源管理', icon: 'Box', roles: ['ADMIN'] }
      },
      // 链接管理 - 直接作为独立页面，不使用嵌套路由
      {
        path: 'links-tcp',
        name: 'LinksTcp',
        component: () => import('@/views/admin/links/tcp.vue'),
        meta: { title: 'TCP链接', icon: 'Connection', roles: ['ADMIN'] }
      },
      {
        path: 'links-udp',
        name: 'LinksUdp',
        component: () => import('@/views/admin/links/udp.vue'),
        meta: { title: 'UDP链接', icon: 'Connection', roles: ['ADMIN'] }
      },
      {
        path: 'links-http',
        name: 'LinksHttp',
        component: () => import('@/views/admin/links/http.vue'),
        meta: { title: 'HTTP链接', icon: 'Connection', roles: ['ADMIN'] }
      },
      {
        path: 'links-https',
        name: 'LinksHttps',
        component: () => import('@/views/admin/links/https.vue'),
        meta: { title: 'HTTPS链接', icon: 'Connection', roles: ['ADMIN'] }
      },
      {
        path: 'links-stcp',
        name: 'LinksStcp',
        component: () => import('@/views/admin/links/stcp.vue'),
        meta: { title: 'STCP链接', icon: 'Connection', roles: ['ADMIN'] }
      },
      {
        path: 'links-sudp',
        name: 'LinksSudp',
        component: () => import('@/views/admin/links/sudp.vue'),
        meta: { title: 'SUDP链接', icon: 'Connection', roles: ['ADMIN'] }
      },
      {
        path: 'payment-methods',
        name: 'PaymentMethods',
        component: () => import('@/views/admin/payment-methods.vue'),
        meta: { title: '支付方式', icon: 'CreditCard', roles: ['ADMIN'] }
      },
      {
        path: 'payment-channels',
        name: 'PaymentChannels',
        component: () => import('@/views/admin/payment-channels.vue'),
        meta: { title: '支付渠道', icon: 'DocumentCopy', roles: ['ADMIN'] }
      },
      {
        path: 'data-dictionary',
        name: 'DataDictionary',
        component: () => import('@/views/admin/data-dictionary.vue'),
        meta: { title: '数据字典', icon: 'Collection', roles: ['ADMIN'] }
      },
      {
        path: 'support-config',
        name: 'SupportConfig',
        component: () => import('@/views/admin/support-config.vue'),
        meta: { title: '售后服务', icon: 'Service', roles: ['ADMIN'] }
      },
      {
        path: 'finance',
        name: 'Finance',
        component: () => import('@/views/admin/finance.vue'),
        meta: { title: '财务管理', icon: 'Money', roles: ['ADMIN'] }
      },

      // 项目安装菜单
      {
        path: 'project-install',
        name: 'ProjectInstall',
        redirect: '/project-install/frps',
        meta: { title: '项目安装', icon: 'Download', roles: ['ADMIN'] },
        children: [
          {
            path: 'frps',
            name: 'ProjectInstallFrps',
            component: () => import('@/views/admin/frps-install.vue'),
            meta: { title: 'FRPS安装', icon: 'Monitor', roles: ['ADMIN'] }
          },
          {
            path: 'xianyu',
            name: 'ProjectInstallXianyu',
            component: () => import('@/views/admin/xianyu-install.vue'),
            meta: { title: '闲鱼自动回复安装', icon: 'ChatDotRound', roles: ['ADMIN'] }
          }
        ]
      },

      // 系统设置菜单
      {
        path: 'system',
        name: 'SystemSettings',
        redirect: '/system/datadict',
        meta: { title: '系统设置', icon: 'Setting', roles: ['ADMIN'] },
        children: [
          {
            path: 'datadict',
            name: 'DataDict',
            component: () => import('@/views/admin/datadict.vue'),
            meta: { title: '数据字典', icon: 'Collection', roles: ['ADMIN'] }
          },
          {
            path: 'scheduled-tasks',
            name: 'ScheduledTasks',
            component: () => import('@/views/admin/scheduled-tasks.vue'),
            meta: { title: '定时任务', icon: 'Timer', roles: ['ADMIN'] }
          },
          {
            path: 'frp-status-dict-test',
            name: 'FrpStatusDictTest',
            component: () => import('@/views/test/frp-status-dict.vue'),
            meta: { title: '状态字典测试', icon: 'TestTube', roles: ['ADMIN'] }
          }
        ]
      },

      // 普通用户功能
      {
        path: 'available-servers',
        name: 'AvailableServers',
        component: () => import('@/views/user/available-servers.vue'),
        meta: { title: '服务器管理', icon: 'Monitor', roles: ['USER'] }
      },
      {
        path: 'packages',
        name: 'Packages',
        component: () => import('@/views/user/packages.vue'),
        meta: { title: '套餐管理', icon: 'Box', roles: ['USER'] }
      },
      {
        path: 'orders',
        name: 'UserOrders',
        component: () => import('@/views/user/orders.vue'),
        meta: { title: '订单信息', icon: 'Document', roles: ['USER'] }
      },

      // 链接管理（普通用户）
      {
        path: 'user-links-tcp',
        name: 'UserLinksTcp',
        component: () => import('@/views/user/links/tcp.vue'),
        meta: { title: 'TCP链接', icon: 'Connection', roles: ['USER'] }
      },
      {
        path: 'user-links-udp',
        name: 'UserLinksUdp',
        component: () => import('@/views/user/links/udp.vue'),
        meta: { title: 'UDP链接', icon: 'Connection', roles: ['USER'] }
      },
      {
        path: 'user-links-http',
        name: 'UserLinksHttp',
        component: () => import('@/views/user/links/http.vue'),
        meta: { title: 'HTTP链接', icon: 'Connection', roles: ['USER'] }
      },
      {
        path: 'user-links-https',
        name: 'UserLinksHttps',
        component: () => import('@/views/user/links/https.vue'),
        meta: { title: 'HTTPS链接', icon: 'Connection', roles: ['USER'] }
      },
      {
        path: 'user-links-stcp',
        name: 'UserLinksStcp',
        component: () => import('@/views/user/links/stcp.vue'),
        meta: { title: 'STCP链接', icon: 'Connection', roles: ['USER'] }
      },
      {
        path: 'user-links-sudp',
        name: 'UserLinksSudp',
        component: () => import('@/views/user/links/sudp.vue'),
        meta: { title: 'SUDP链接', icon: 'Connection', roles: ['USER'] }
      },

      // 使用教程
      {
        path: 'tutorial',
        name: 'Tutorial',
        meta: { title: '使用教程', icon: 'Document', roles: ['USER'] },
        children: [
          {
            path: 'system-guide',
            name: 'SystemGuide',
            component: () => import('@/views/user/tutorial/system-guide.vue'),
            meta: { title: '系统使用教程', icon: 'Reading', roles: ['USER'] }
          },
          {
            path: 'windows-guide',
            name: 'WindowsGuide',
            component: () => import('@/views/user/tutorial/windows-guide.vue'),
            meta: { title: 'Windows教程', icon: 'Platform', roles: ['USER'] }
          },
          {
            path: 'linux-guide',
            name: 'LinuxGuide',
            component: () => import('@/views/user/tutorial/linux-guide.vue'),
            meta: { title: 'Linux教程', icon: 'Monitor', roles: ['USER'] }
          },
          {
            path: 'android-guide',
            name: 'AndroidGuide',
            component: () => import('@/views/user/tutorial/android-guide.vue'),
            meta: { title: '安卓教程', icon: 'Iphone', roles: ['USER'] }
          },
          {
            path: 'ios-guide',
            name: 'IosGuide',
            component: () => import('@/views/user/tutorial/ios-guide.vue'),
            meta: { title: '苹果教程', icon: 'Apple', roles: ['USER'] }
          },
          {
            path: 'fnnas-guide',
            name: 'FnnasGuide',
            component: () => import('@/views/user/tutorial/fnnas-guide.vue'),
            meta: { title: '飞牛NAS教程', icon: 'Monitor', roles: ['USER'] }
          },
          {
            path: 'synology-guide',
            name: 'SynologyGuide',
            component: () => import('@/views/user/tutorial/synology-guide.vue'),
            meta: { title: '群辉NAS教程', icon: 'Box', roles: ['USER'] }
          },
          {
            path: 'docker-guide',
            name: 'DockerGuide',
            component: () => import('@/views/user/tutorial/docker-guide.vue'),
            meta: { title: 'Docker部署教程', icon: 'Setting', roles: ['USER'] }
          },
          {
            path: 'special-notes',
            name: 'SpecialNotes',
            component: () => import('@/views/user/tutorial/special-notes.vue'),
            meta: { title: '特别说明', icon: 'Warning', roles: ['USER'] }
          }
        ]
      },

      // 客服服务
      {
        path: 'customer-service',
        name: 'CustomerService',
        component: () => import('@/views/user/customer-service.vue'),
        meta: { title: '客服服务', icon: 'Service', roles: ['USER'] }
      },

      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/profile/index.vue'),
        meta: { title: '个人中心', icon: 'UserFilled' }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/error/404.vue'),
    meta: { title: '页面不存在' }
  }
]

// 创建路由实例
const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  }
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()

  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - FRP代理服务管理系统` : 'FRP代理服务管理系统'

  // 检查是否需要认证
  if (to.meta.requiresAuth !== false) {
    if (!authStore.isAuthenticated) {
      // 尝试从本地存储恢复登录状态
      await authStore.checkAuth()

      if (!authStore.isAuthenticated) {
        const loginUrl = buildUrlWithInviteCode('/login')
        next(loginUrl)
        return
      }
    }

    // 检查角色权限
    if (to.meta.roles && !authStore.hasRole(to.meta.roles as string[])) {
      next('/dashboard')
      return
    }
  }

  // 已登录用户访问登录或注册页面，重定向到仪表板
  if ((to.path === '/login' || to.path === '/register') && authStore.isAuthenticated) {
    next('/dashboard')
    return
  }

  next()
})

export default router
