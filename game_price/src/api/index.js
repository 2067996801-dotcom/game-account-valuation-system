/**
 * API服务
 */
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api'

// 创建axios实例
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器 - 添加token
api.interceptors.request.use(
  config => {
    // 从 localStorage 获取最新的 token
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
      // 调试：打印 token 信息（仅用于调试）
      if (config.url && config.url.includes('/auth/me')) {
        console.log('[DEBUG] Request with token:', token.substring(0, 20) + '...')
      }
    } else {
      // 如果没有 token，移除 Authorization 头
      delete config.headers.Authorization
      if (config.url && !config.url.includes('/auth/')) {
        console.warn('[DEBUG] Request without token:', config.url)
      }
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器 - 处理错误
api.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    if (error.response) {
      const status = error.response.status
      const errorData = error.response.data || {}
      const errorMessage = errorData.error || errorData.message || '请求失败'

      // 401 或 422 表示 token 无效或过期
      if (status === 401 || status === 422) {
        const url = error.config?.url || ''
        console.error('[DEBUG] Token error:', {
          status,
          url,
          errorMessage,
          token: localStorage.getItem('token') ? localStorage.getItem('token').substring(0, 20) + '...' : 'NO TOKEN'
        })
        // 只有在 /auth/me 请求失败时才清除 token，其他请求让调用方处理
        if (url.includes('/auth/me')) {
          localStorage.removeItem('token')
          return Promise.reject(new Error('未登录或登录已过期'))
        }
        // 其他请求返回错误，但不清除 token（可能是临时网络问题）
        return Promise.reject(new Error(errorMessage))
      }

      return Promise.reject(new Error(errorMessage))
    }
    // 网络错误或其他错误
    return Promise.reject(error)
  }
)

// 认证相关
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  getCurrentUser: () => api.get('/auth/me'),
  updateProfile: (data) => api.put('/auth/update', data),
  changePassword: (data) => api.post('/auth/change-password', data)
}

// 账号相关
export const accountsAPI = {
  getAccounts: (params) => api.get('/accounts', { params }),
  getAccount: (id) => api.get(`/accounts/${id}`),
  createAccount: (data) => api.post('/accounts', data),
  updateAccount: (id, data) => api.put(`/accounts/${id}`, data),
  deleteAccount: (id) => api.delete(`/accounts/${id}`),
  getMyAccounts: (params) => api.get('/accounts/my', { params }),
  predictPrice: (data) => api.post('/accounts/predict', data)
}

// 上传相关
export const uploadAPI = {
  uploadImage: (formData) => {
    const token = localStorage.getItem('token')
    return fetch(`${API_BASE_URL}/upload/image`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`
      },
      body: formData
    }).then(res => res.json())
  }
}

// 消息相关
export const messagesAPI = {
  getMessages: (params) => api.get('/messages', { params }),
  getUnreadCount: () => api.get('/messages/unread-count'),
  sendMessage: (data) => api.post('/messages', data),
  markAsRead: (id) => api.put(`/messages/${id}/read`),
  markAllAsRead: () => api.put('/messages/read-all'),
  deleteMessage: (id) => api.delete(`/messages/${id}`),
  getConversations: () => api.get('/messages/conversations'),
  getMessagesWithUser: (userId) => api.get(`/messages/with/${userId}`)
}

// 管理员相关
export const adminAPI = {
  getPendingAccounts: (params) => api.get('/admin/accounts/pending', { params }),
  getAllAccounts: (params) => api.get('/admin/accounts', { params }),
  getSoldAccounts: (params) => api.get('/admin/accounts/sold', { params }),
  approveAccount: (id, data) => api.post(`/admin/accounts/${id}/approve`, data),
  rejectAccount: (id, data) => api.post(`/admin/accounts/${id}/reject`, data),
  updateAccount: (id, data) => api.put(`/admin/accounts/${id}`, data),
  toggleAccountStatus: (id, status) => api.post(`/admin/accounts/${id}/toggle-status`, { status }),
  getUsers: (params) => api.get('/admin/users', { params }),
  toggleUserActive: (id) => api.put(`/admin/users/${id}/toggle-active`),
  getAuditLogs: (params) => api.get('/admin/audit-logs', { params })
}

// 数据分析相关
export const analyticsAPI = {
  getDashboard: () => api.get('/analytics/dashboard'),
  getPriceDistribution: () => api.get('/analytics/price-distribution'),
  getRankDistribution: () => api.get('/analytics/rank-distribution'),
  getVipDistribution: () => api.get('/analytics/vip-distribution'),
  getTimeTrend: () => api.get('/analytics/time-trend'),
  getPriceVsFeatures: () => api.get('/analytics/price-vs-features'),
  getOrderStats: () => api.get('/analytics/order-stats'),
  getUserStats: () => api.get('/analytics/user-stats'),
  getAccountQuality: () => api.get('/analytics/account-quality')
}

// 订单相关
export const ordersAPI = {
  createOrder: (data) => api.post('/orders', data),
  getOrders: (params) => api.get('/orders', { params }),
  getOrder: (id) => api.get(`/orders/${id}`),
  payOrder: (id, data) => api.post(`/orders/${id}/pay`, data),
  shipOrder: (id) => api.post(`/orders/${id}/ship`),
  completeOrder: (id) => api.post(`/orders/${id}/complete`),
  cancelOrder: (id) => api.post(`/orders/${id}/cancel`),
  rateOrder: (id, data) => api.post(`/orders/${id}/rate`, data)
}

// 轮播图相关
export const bannersAPI = {
  getBanners: () => api.get('/banners'),
  getAllBanners: () => api.get('/banners/all'),
  createBanner: (data) => api.post('/banners', data),
  updateBanner: (id, data) => api.put(`/banners/${id}`, data),
  deleteBanner: (id) => api.delete(`/banners/${id}`)
}

export default api
