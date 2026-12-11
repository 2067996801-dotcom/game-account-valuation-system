<template>
  <div id="app">
    <el-container>
      <!-- 顶部导航栏 - 登录和注册页面不显示 -->
      <el-header v-if="!isAuthPage" height="70px" class="header">
        <div class="header-content">
          <div class="logo">
            <router-link to="/" class="logo-link">
              <span class="logo-text">基于XGBoost的游戏账号估价系统</span>
            </router-link>
          </div>
          <div class="search-box">
            <el-input v-model="searchKeyword" placeholder="搜索账号标题、段位、贵族等级等" class="header-search-input"
              @keyup.enter="handleHeaderSearch" clearable>
              <template #prefix>
                <el-icon>
                  <Search />
                </el-icon>
              </template>
            </el-input>
            <el-button type="primary" @click="handleHeaderSearch" :icon="Search">搜索</el-button>
          </div>
          <div class="nav-menu">
            <router-link to="/" class="nav-item">
              <el-icon>
                <House />
              </el-icon>
              <span>首页</span>
            </router-link>
            <router-link v-if="userStore.isAuthenticated" to="/publish" class="nav-item">
              <el-icon>
                <Plus />
              </el-icon>
              <span>发布</span>
            </router-link>
            <router-link v-if="userStore.isAuthenticated" to="/messages" class="nav-item">
              <el-icon>
                <Message />
              </el-icon>
              <span>消息</span>
              <el-badge v-if="unreadCount > 0" :value="unreadCount" class="badge" />
            </router-link>
            <router-link v-if="userStore.isAuthenticated" to="/orders" class="nav-item">
              <el-icon>
                <ShoppingBag />
              </el-icon>
              <span>订单</span>
            </router-link>
            <router-link v-if="userStore.isAuthenticated" to="/profile" class="nav-item">
              <el-icon>
                <User />
              </el-icon>
              <span>我的</span>
            </router-link>
            <router-link v-if="userStore.isAdmin" to="/admin" class="nav-item admin-nav">
              <el-icon>
                <Setting />
              </el-icon>
              <span>管理</span>
            </router-link>
            <template v-if="!userStore.isAuthenticated">
              <router-link to="/login" class="nav-item login-btn">登录</router-link>
              <router-link to="/register" class="nav-item register-btn">注册</router-link>
            </template>
            <template v-else>
              <el-dropdown @command="handleCommand" class="user-dropdown">
                <span class="user-info">
                  <el-avatar :size="36" :src="userStore.user?.avatar">
                    {{ userStore.username.charAt(0).toUpperCase() }}
                  </el-avatar>
                  <span class="username">{{ userStore.username }}</span>
                  <el-icon>
                    <ArrowDown />
                  </el-icon>
                </span>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                    <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </template>
          </div>
        </div>
      </el-header>

      <!-- 主要内容区域 -->
      <el-main :class="['main-content', { 'auth-page': isAuthPage }]">
        <router-view />
      </el-main>

      <!-- 底部 - 登录和注册页面不显示 -->
      <el-footer v-if="!isAuthPage" height="60px" class="footer">
        <div class="footer-content">

          <p>&copy; 2026 王者荣耀账号交易平台. All rights reserved.</p>
        </div>
      </el-footer>
    </el-container>
  </div>
</template>

<script setup>
import { ArrowDown, House, Message, Plus, Search, Setting, ShoppingBag, User } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { messagesAPI } from './api'
import { useUserStore } from './stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const unreadCount = ref(0)
const searchKeyword = ref('')
let unreadCountTimer = null

// 判断是否是登录/注册页面
const isAuthPage = computed(() => {
  return route.path === '/login' || route.path === '/register'
})

// 获取未读消息数量
const fetchUnreadCount = async () => {
  if (userStore.isAuthenticated) {
    try {
      const response = await messagesAPI.getUnreadCount()
      unreadCount.value = response.count || 0
    } catch (error) {
      // 静默处理，不显示错误提示（未读消息数量获取失败不影响主要功能）
    }
  }
}

// 处理下拉菜单命令
const handleCommand = (command) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    userStore.logout()
    router.push('/')
    ElMessage({
      message: '已退出登录',
      type: 'success'
    })
  }
}

// 处理顶部搜索
const handleHeaderSearch = () => {
  if (router.currentRoute.value.path === '/') {
    // 如果在首页，触发搜索事件
    window.dispatchEvent(new CustomEvent('header-search', { detail: searchKeyword.value }))
  } else {
    // 如果不在首页，跳转到首页并传递搜索关键词
    router.push({ path: '/', query: { search: searchKeyword.value } })
  }
}

onMounted(async () => {
  // 如果已登录，获取用户信息和未读消息
  if (userStore.token) {
    try {
      const result = await userStore.fetchCurrentUser()
      if (result.success) {
        fetchUnreadCount()
        // 每30秒刷新一次未读消息数量
        unreadCountTimer = setInterval(fetchUnreadCount, 30000)
      } else {
        // 如果获取用户信息失败，检查是否是认证错误
        const errorMsg = result.error || ''
        if (errorMsg.includes('未登录') ||
          errorMsg.includes('过期') ||
          errorMsg.includes('无效') ||
          errorMsg.includes('Token') ||
          errorMsg.includes('缺少')) {
          // 认证错误，清除token
          userStore.logout()
        }
        // 其他错误（如网络问题）不清除token
      }
    } catch (error) {
      // 静默处理，不清除token，可能是网络问题
    }
  }

  // 监听路由查询参数，设置搜索关键词
  if (router.currentRoute.value.query.search) {
    searchKeyword.value = router.currentRoute.value.query.search
  }

  // 监听搜索事件（从首页触发）
  window.addEventListener('header-search', (event) => {
    if (event && event.detail) {
      searchKeyword.value = event.detail
    }
  })

  // 监听路由变化，更新搜索关键词
  router.afterEach((to) => {
    if (to.query.search) {
      searchKeyword.value = to.query.search
    }
  })
})

onUnmounted(() => {
  if (unreadCountTimer) {
    clearInterval(unreadCountTimer)
  }
})
</script>

<style scoped>
#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: #f5f7fa;
}

.header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.15);
  position: sticky;
  top: 0;
  z-index: 1000;
}

.header-content {
  height: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 40px;
  width: 100%;
}

.logo-link {
  text-decoration: none;
  color: white;
}

.logo-text {
  font-size: 24px;
  font-weight: 700;
  letter-spacing: 1px;
}

.search-box {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
  max-width: 500px;
  margin: 0 20px;
}

.header-search-input {
  flex: 1;
}

.header-search-input :deep(.el-input__wrapper) {
  border-radius: 20px;
}

.nav-menu {
  display: flex;
  align-items: center;
  gap: 8px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 6px;
  color: white;
  text-decoration: none;
  padding: 10px 20px;
  border-radius: 6px;
  transition: all 0.3s;
  font-size: 15px;
  font-weight: 500;
  position: relative;
}

.nav-item:hover {
  background-color: rgba(255, 255, 255, 0.15);
  transform: translateY(-1px);
}

.nav-item.router-link-active {
  background-color: rgba(255, 255, 255, 0.25);
  font-weight: 600;
}

.nav-item .el-icon {
  font-size: 18px;
}

.badge {
  position: absolute;
  top: 4px;
  right: 4px;
}

.login-btn,
.register-btn {
  margin-left: 12px;
  padding: 8px 20px;
  border: 1px solid rgba(255, 255, 255, 0.5);
  border-radius: 20px;
}

.register-btn {
  background-color: rgba(255, 255, 255, 0.2);
  border-color: white;
}

.register-btn:hover {
  background-color: rgba(255, 255, 255, 0.3);
}

.admin-nav {
  background-color: rgba(255, 193, 7, 0.2);
}

.user-dropdown {
  cursor: pointer;
  margin-left: 12px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
  color: white;
  padding: 6px 16px;
  border-radius: 25px;
  transition: background-color 0.3s;
}

.user-info:hover {
  background-color: rgba(255, 255, 255, 0.15);
}

.username {
  font-size: 15px;
  font-weight: 500;
}

.main-content {
  flex: 1;
  padding: 0;
  width: 100%;
  box-sizing: border-box;
}

/* 登录和注册页面时，main-content不占用空间 */
.main-content.auth-page {
  padding: 0;
  margin: 0;
  height: 100vh;
  overflow: hidden;
}

.footer {
  background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
  color: white;
  padding: 0;
  margin-top: 40px;
}

.footer-content {
  height: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 14px;
}

@media (max-width: 1200px) {
  .header-content {
    padding: 0 20px;
  }

  .logo-text {
    font-size: 20px;
  }

  .search-box {
    max-width: 300px;
    margin: 0 12px;
  }

  .nav-item {
    padding: 8px 16px;
    font-size: 14px;
  }
}

@media (max-width: 768px) {
  .header {
    height: auto;
    min-height: 70px;
  }

  .header-content {
    flex-direction: column;
    padding: 12px 20px;
    gap: 12px;
  }

  .search-box {
    width: 100%;
    max-width: 100%;
    margin: 0;
    order: 2;
  }

  .nav-menu {
    flex-wrap: wrap;
    justify-content: center;
    width: 100%;
    order: 3;
  }

  .nav-item {
    padding: 8px 12px;
    font-size: 13px;
  }

  .nav-item span {
    display: none;
  }
}
</style>
