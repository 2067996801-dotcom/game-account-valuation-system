/**
 * 用户状态管理
 */
import { defineStore } from 'pinia'
import { authAPI } from '../api'

export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,
    token: localStorage.getItem('token') || null,
    isAuthenticated: false
  }),

  getters: {
    isAdmin: (state) => state.user?.role === 'admin',
    username: (state) => state.user?.username || '',
    userId: (state) => state.user?.id || null
  },

  actions: {
    async login(credentials) {
      try {
        const response = await authAPI.login(credentials)
        if (response && response.user && response.token) {
          this.setAuth(response.user, response.token)
          // 验证 token 是否已保存
          const savedToken = localStorage.getItem('token')
          if (!savedToken) {
            console.error('[DEBUG] Token not saved to localStorage!')
            return { success: false, error: 'Token保存失败，请重试' }
          }
          console.log('[DEBUG] Login successful, token saved:', savedToken.substring(0, 20) + '...')
          return { success: true }
        } else {
          console.error('[DEBUG] Login response missing user or token:', response)
          return { success: false, error: '登录响应格式错误' }
        }
      } catch (error) {
        console.error('[DEBUG] Login error:', error)
        return { success: false, error: error.message }
      }
    },

    async register(data) {
      try {
        const response = await authAPI.register(data)
        this.setAuth(response.user, response.token)
        return { success: true }
      } catch (error) {
        return { success: false, error: error.message }
      }
    },

    async fetchCurrentUser() {
      try {
        // 从 localStorage 同步最新的 token
        const token = localStorage.getItem('token')
        if (!token) {
          this.logout()
          return { success: false, error: '未登录' }
        }

        // 更新 store 中的 token
        this.token = token

        const response = await authAPI.getCurrentUser()
        if (response && response.user) {
          this.user = response.user
          this.isAuthenticated = true
          return { success: true }
        } else {
          // token 无效，清除
          this.logout()
          return { success: false, error: '登录已过期' }
        }
      } catch (error) {
        // 检查错误类型
        const errorMsg = error.message || ''
        // 只有在明确是认证错误（401, 422）时才清除登录状态
        if (errorMsg.includes('未登录') ||
          errorMsg.includes('过期') ||
          errorMsg.includes('无效') ||
          errorMsg.includes('Token') ||
          errorMsg.includes('缺少')) {
          // 清除登录状态
          this.logout()
          return { success: false, error: errorMsg || '登录已过期' }
        }
        // 其他错误（如网络错误）不清除登录状态
        return { success: false, error: errorMsg }
      }
    },

    setAuth(user, token) {
      this.user = user
      this.token = token
      this.isAuthenticated = true
      localStorage.setItem('token', token)
    },

    logout() {
      this.user = null
      this.token = null
      this.isAuthenticated = false
      localStorage.removeItem('token')
    },

    async updateProfile(data) {
      try {
        const response = await authAPI.updateProfile(data)
        this.user = response.user
        return { success: true }
      } catch (error) {
        return { success: false, error: error.message }
      }
    },

    async changePassword(data) {
      try {
        await authAPI.changePassword(data)
        return { success: true }
      } catch (error) {
        return { success: false, error: error.message }
      }
    }
  }
})
