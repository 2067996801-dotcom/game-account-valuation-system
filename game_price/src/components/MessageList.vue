<template>
  <div class="message-list">
    <div v-if="messages.length === 0" class="empty-state">
      <el-empty description="暂无消息" />
    </div>

    <div v-else class="messages">
      <div v-for="message in messages" :key="message.id" class="message-item" :class="{ 'unread': !message.is_read }">
        <div class="message-header">
          <div class="sender-info">
            <el-avatar :size="40" :src="message.sender?.avatar">
              {{ message.sender?.username?.charAt(0).toUpperCase() }}
            </el-avatar>
            <div class="sender-details">
              <span class="sender-name">{{ message.sender?.username || '系统' }}</span>
              <span class="message-time">{{ formatDate(message.created_at) }}</span>
            </div>
          </div>
          <div class="message-actions">
            <el-button v-if="!message.is_read" size="small" @click="markAsRead(message.id)">
              标记已读
            </el-button>
            <el-button size="small" type="danger" @click="deleteMessage(message.id)">
              删除
            </el-button>
          </div>
        </div>

        <div class="message-content">
          {{ message.content }}
        </div>

        <div v-if="message.account_id" class="message-footer">
          <el-link type="primary" :href="`/account/${message.account_id}`" target="_blank">
            查看相关账号
          </el-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ElMessage, ElMessageBox } from 'element-plus'
import { messagesAPI } from '../api'
import { formatDate } from '../utils/request'

const props = defineProps({
  messages: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['refresh'])

const markAsRead = async (id) => {
  try {
    await messagesAPI.markAsRead(id)
    emit('refresh')
  } catch (error) {
    ElMessage({
      message: '操作失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  }
}

const deleteMessage = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这条消息吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await messagesAPI.deleteMessage(id)
    ElMessage({
      message: '删除成功',
      type: 'success'
    })
    emit('refresh')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage({
        message: '删除失败：' + (error.message || '未知错误'),
        type: 'error'
      })
    }
  }
}
</script>

<style scoped>
.message-list {
  min-height: 400px;
}

.empty-state {
  padding: 40px 0;
}

.messages {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.message-item {
  padding: 16px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  background-color: #fff;
  transition: all 0.3s;
}

.message-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.message-item.unread {
  background-color: #f0f9ff;
  border-color: #409eff;
}

.message-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.sender-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.sender-details {
  display: flex;
  flex-direction: column;
}

.sender-name {
  font-weight: 500;
  color: #333;
  font-size: 14px;
}

.message-time {
  font-size: 12px;
  color: #999;
  margin-top: 2px;
}

.message-actions {
  display: flex;
  gap: 8px;
}

.message-content {
  color: #666;
  line-height: 1.6;
  margin-bottom: 8px;
  white-space: pre-wrap;
}

.message-footer {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid #f0f0f0;
}
</style>
