/**
 * 请求工具函数
 */

export const handleApiError = (error) => {
  if (error.response) {
    return error.response.data?.error || error.response.data?.message || '请求失败'
  }
  return error.message || '网络错误'
}

export const formatPrice = (price) => {
  if (!price) return '¥0'
  return `¥${price.toFixed(2)}`
}

export const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

export const getStatusText = (status) => {
  const statusMap = {
    'pending': '待审核',
    'approved': '已通过',
    'rejected': '已拒绝',
    'sold': '已售出'
  }
  return statusMap[status] || status
}

export const getStatusType = (status) => {
  const typeMap = {
    'pending': 'warning',
    'approved': 'success',
    'rejected': 'danger',
    'sold': 'info'
  }
  return typeMap[status] || ''
}
