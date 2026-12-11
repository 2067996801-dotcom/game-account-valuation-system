import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('../views/HomeView.vue'),
      meta: { title: '首页' }
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
      meta: { title: '登录', requiresAuth: false }
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('../views/RegisterView.vue'),
      meta: { title: '注册', requiresAuth: false }
    },
    {
      path: '/account/:id',
      name: 'account-detail',
      component: () => import('../views/AccountDetailView.vue'),
      meta: { title: '账号详情' }
    },
    {
      path: '/publish',
      name: 'publish',
      component: () => import('../views/PublishView.vue'),
      meta: { title: '发布账号', requiresAuth: true }
    },
    {
      path: '/messages',
      name: 'messages',
      component: () => import('../views/MessagesView.vue'),
      meta: { title: '消息', requiresAuth: true }
    },
    {
      path: '/orders',
      name: 'orders',
      component: () => import('../views/OrdersView.vue'),
      meta: { title: '订单', requiresAuth: true }
    },
    {
      path: '/order/:id',
      name: 'order-detail',
      component: () => import('../views/OrderDetailView.vue'),
      meta: { title: '订单详情', requiresAuth: true }
    },
    {
      path: '/profile',
      name: 'profile',
      component: () => import('../views/ProfileView.vue'),
      meta: { title: '我的', requiresAuth: true }
    },
    {
      path: '/admin',
      name: 'admin',
      component: () => import('../views/AdminView.vue'),
      redirect: '/admin/audit',
      meta: { title: '管理员', requiresAuth: true, requiresAdmin: true },
      children: [
        {
          path: 'audit',
          name: 'admin-audit',
          component: () => import('../views/admin/AuditView.vue'),
          meta: { title: '审核管理' }
        },
        {
          path: 'analytics',
          name: 'admin-analytics',
          component: () => import('../views/admin/AnalyticsView.vue'),
          meta: { title: '数据分析' }
        },
        {
          path: 'accounts',
          name: 'admin-accounts',
          component: () => import('../views/admin/AccountsView.vue'),
          meta: { title: '账号管理', requiresAuth: true }
        },
        {
          path: 'sold',
          name: 'admin-sold',
          component: () => import('../views/admin/SoldAccountsView.vue'),
          meta: { title: '已购买账号', requiresAuth: true }
        },
        {
          path: 'users',
          name: 'admin-users',
          component: () => import('../views/admin/UsersView.vue'),
          meta: { title: '用户管理' }
        },
        {
          path: 'banners',
          name: 'admin-banners',
          component: () => import('../views/admin/BannersView.vue'),
          meta: { title: '轮播图管理' }
        }
      ]
    },
    {
      path: '/about',
      name: 'about',
      component: () => import('../views/AboutView.vue'),
      meta: { title: '关于' }
    }
  ]
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()

  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - 王者荣耀账号交易平台` : '王者荣耀账号交易平台'

  // 如果有 token，尝试加载用户信息（不强制要求成功）
  if (userStore.token) {
    // 如果用户信息未加载，尝试加载
    if (!userStore.isAuthenticated) {
      try {
        const result = await userStore.fetchCurrentUser()
        // 如果加载失败，不清除token，让后续请求再试
        // 静默处理，不显示错误（可能是网络问题）
        if (!result.success) {
          // 只有在明确是认证错误时才清除token
          const errorMsg = result.error || ''
          if (errorMsg.includes('未登录') ||
            errorMsg.includes('过期') ||
            errorMsg.includes('无效') ||
            errorMsg.includes('Token') ||
            errorMsg.includes('缺少')) {
            userStore.logout()
          }
        }
      } catch (error) {
        // 静默处理，不清除token，可能是网络问题
      }
    }
  }

  // 检查是否需要登录
  if (to.meta.requiresAuth) {
    // 如果没有token，直接跳转登录
    if (!userStore.token) {
      next({ name: 'login', query: { redirect: to.fullPath } })
      return
    }

    // 如果有token但未认证，尝试恢复
    if (!userStore.isAuthenticated) {
      const result = await userStore.fetchCurrentUser()
      if (!result.success) {
        // 恢复失败，清除token并跳转登录
        userStore.logout()
        next({ name: 'login', query: { redirect: to.fullPath } })
        return
      }
    }

    // 检查是否需要管理员权限
    if (to.meta.requiresAdmin && !userStore.isAdmin) {
      next({ name: 'home' })
      return
    }
  }

  // 允许访问
  next()
})

export default router
