<template>
  <div class="messages-container">
    <div class="chat-layout">
      <!-- 左侧：对话列表 -->
      <div class="conversations-sidebar">
        <div class="sidebar-header">
          <h3>消息</h3>
          <el-badge :value="totalUnreadCount" :hidden="totalUnreadCount === 0" class="unread-badge">
            <el-icon :size="20">
              <Message />
            </el-icon>
          </el-badge>
        </div>
        <div class="conversations-list" v-loading="loadingConversations">
          <div v-if="conversations.length === 0" class="empty-conversations">
            <el-empty description="暂无对话" :image-size="100" />
          </div>
          <div
            v-for="conv in conversations"
            :key="conv.user_id"
            class="conversation-item"
            :class="{ active: selectedUserId === conv.user_id }"
            @click="selectConversation(conv)"
          >
            <el-avatar :size="50" :src="conv.avatar" class="conversation-avatar">
              {{ conv.username?.charAt(0).toUpperCase() }}
            </el-avatar>
            <div class="conversation-info">
              <div class="conversation-header">
                <span class="conversation-name">{{ conv.username }}</span>
                <span class="conversation-time">{{ formatTime(conv.last_message_time) }}</span>
              </div>
              <div class="conversation-preview">
                <span class="last-message">{{ truncateMessage(conv.last_message) }}</span>
                <el-badge
                  :value="conv.unread_count"
                  :hidden="conv.unread_count === 0"
                  class="message-badge"
                />
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：聊天区域 -->
      <div class="chat-main">
        <!-- 调试信息（开发时可见） -->
        <div v-if="false" style="padding: 10px; background: #f0f0f0; font-size: 12px;">
          selectedUserId: {{ selectedUserId }}<br>
          selectedUser: {{ JSON.stringify(selectedUser) }}<br>
          route.query: {{ JSON.stringify(route.query) }}
        </div>
        <div v-if="!selectedUserId" class="no-selection">
          <el-empty description="请选择一个对话开始聊天" :image-size="150" />
        </div>
        <div v-else class="chat-content">
          <!-- 聊天头部 -->
          <div class="chat-header">
            <div class="chat-user-info">
              <el-avatar :size="40" :src="selectedUser?.avatar">
                {{ (selectedUser?.username || '用户')?.charAt(0).toUpperCase() }}
              </el-avatar>
              <div class="user-details">
                <span class="user-name">{{ selectedUser?.username || '用户' }}</span>
                <span v-if="selectedAccountId" class="account-link">
                  <el-link type="primary" :href="`/account/${selectedAccountId}`" target="_blank">
                    查看相关账号
                  </el-link>
                </span>
              </div>
            </div>
          </div>

          <!-- 消息列表 -->
          <div class="messages-area" ref="messagesAreaRef" v-loading="loadingMessages">
            <div v-if="messages.length === 0" class="empty-messages">
              <p>还没有消息，开始对话吧~</p>
            </div>
            <div
              v-for="message in messages"
              :key="message.id"
              class="message-bubble"
              :class="{ 'message-sent': message.sender_id === currentUserId }"
            >
              <div class="message-content">
                <div class="message-text">{{ message.content }}</div>
                <div class="message-time">{{ formatTime(message.created_at) }}</div>
              </div>
            </div>
          </div>

          <!-- 输入区域 -->
          <div class="chat-input-area">
            <div class="input-wrapper">
              <el-input
                v-model="inputMessage"
                type="textarea"
                :rows="3"
                placeholder="输入消息..."
                :maxlength="500"
                show-word-limit
                @keydown.ctrl.enter="handleSendMessage"
                @keydown.meta.enter="handleSendMessage"
              />
              <div class="input-actions">
                <el-button type="primary" @click="handleSendMessage" :loading="sending" :disabled="!inputMessage.trim()">
                  发送 (Ctrl+Enter)
                </el-button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { Message } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { messagesAPI, accountsAPI } from '../api'
import { useUserStore } from '../stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const conversations = ref([])
const selectedUserId = ref(null)
const selectedUser = ref(null)
const selectedAccountId = ref(null)
const messages = ref([])
const inputMessage = ref('')
const loadingConversations = ref(false)
const loadingMessages = ref(false)
const sending = ref(false)
const messagesAreaRef = ref(null)
const totalUnreadCount = ref(0)

const currentUserId = computed(() => userStore.userId)

// 格式化时间
const formatTime = (timeString) => {
  if (!timeString) return ''
  const date = new Date(timeString)
  const now = new Date()
  const diff = now - date
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  
  if (days === 0) {
    // 今天，只显示时间
    return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  } else if (days === 1) {
    return '昨天 ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  } else if (days < 7) {
    return `${days}天前`
  } else {
    return date.toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
  }
}

// 截断消息预览
const truncateMessage = (message) => {
  if (!message) return ''
  return message.length > 30 ? message.substring(0, 30) + '...' : message
}

// 获取对话列表
const fetchConversations = async () => {
  loadingConversations.value = true
  try {
    const response = await messagesAPI.getConversations()
    conversations.value = response.conversations || []
    
    // 计算总未读数
    totalUnreadCount.value = conversations.value.reduce((sum, conv) => sum + (conv.unread_count || 0), 0)
    
    // 如果从账号详情页跳转过来，自动选择对应的卖家
    // 优先使用 seller_id，如果没有则从 account_id 获取账号信息
    let sellerId = null
    let accountId = null
    let sellerName = '卖家'
    
    if (route.query.seller_id) {
      sellerId = parseInt(route.query.seller_id, 10)
      accountId = route.query.account_id ? parseInt(route.query.account_id, 10) : null
      sellerName = route.query.seller_name || '卖家'
    } else if (route.query.account_id) {
      // 如果没有 seller_id，但有 account_id，尝试从账号信息获取卖家ID
      accountId = parseInt(route.query.account_id, 10)
      sellerName = route.query.seller_name || '卖家'
      
      try {
        // 获取账号详情以获取卖家ID
        const accountResponse = await accountsAPI.getAccount(accountId)
        if (accountResponse.account && accountResponse.account.seller_id) {
          sellerId = accountResponse.account.seller_id
          sellerName = accountResponse.account.seller?.username || sellerName
          console.log('[DEBUG] 从账号详情获取到seller_id:', sellerId)
        } else if (accountResponse.account && accountResponse.account.seller?.id) {
          sellerId = accountResponse.account.seller.id
          sellerName = accountResponse.account.seller.username || sellerName
          console.log('[DEBUG] 从账号详情获取到seller.id:', sellerId)
        }
      } catch (error) {
        console.error('[DEBUG] 获取账号详情失败:', error)
      }
    }
    
    if (sellerId) {
      console.log('[DEBUG] 从账号详情页跳转，seller_id:', sellerId, 'account_id:', accountId, 'seller_name:', sellerName)
      
      // 先设置基本状态，确保界面能显示（必须在任何异步操作之前）
      selectedUserId.value = sellerId
      selectedAccountId.value = accountId
      selectedUser.value = {
        id: sellerId,
        username: sellerName,
        avatar: null
      }
      
      console.log('[DEBUG] 已设置基本状态，selectedUserId:', selectedUserId.value, 'selectedUser:', selectedUser.value)
      
      // 查找对应的对话
      const conversation = conversations.value.find(c => c.user_id === sellerId)
      if (conversation) {
        // 如果已有对话，使用对话中的信息
        console.log('[DEBUG] 找到已有对话')
        selectedUser.value = {
          id: conversation.user_id,
          username: conversation.username,
          avatar: conversation.avatar
        }
        // 获取该对话的所有消息
        try {
          await fetchMessagesWithUser(sellerId)
        } catch (error) {
          console.error('[DEBUG] 获取消息失败，但保持状态:', error)
        }
      } else {
        // 如果没有对话，尝试获取该用户的消息（即使没有消息，也能获取用户信息）
        console.log('[DEBUG] 没有找到对话，尝试获取用户信息')
        try {
          await fetchMessagesWithUser(sellerId)
        } catch (error) {
          // 如果获取失败，保持使用query参数中的基本信息
          console.log('[DEBUG] 获取用户信息失败，使用query参数中的信息', error)
          messages.value = []
          // 确保状态仍然存在
          if (!selectedUserId.value) {
            selectedUserId.value = sellerId
            selectedAccountId.value = accountId
            selectedUser.value = {
              id: sellerId,
              username: sellerName,
              avatar: null
            }
          }
        }
      }
      
      // 清除query参数（在设置完状态之后，确保状态已经设置）
      console.log('[DEBUG] 清除query参数前，selectedUserId:', selectedUserId.value)
      router.replace({ name: 'messages', query: {} })
      console.log('[DEBUG] 清除query参数后，selectedUserId:', selectedUserId.value)
    }
  } catch (error) {
    ElMessage({
      message: '获取对话列表失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    loadingConversations.value = false
  }
}

// 获取用户信息
const fetchUserInfo = async (userId) => {
  // 这里可以调用用户API，暂时从对话列表中查找
  const conversation = conversations.value.find(c => c.user_id === userId)
  if (conversation) {
    selectedUser.value = {
      id: conversation.user_id,
      username: conversation.username,
      avatar: conversation.avatar
    }
  }
}

// 选择对话
const selectConversation = async (conversation) => {
  selectedUserId.value = conversation.user_id
  selectedAccountId.value = conversation.account_id
  selectedUser.value = {
    id: conversation.user_id,
    username: conversation.username,
    avatar: conversation.avatar
  }
  
  // 获取该对话的所有消息
  await fetchMessagesWithUser(conversation.user_id)
}

// 获取与特定用户的消息
const fetchMessagesWithUser = async (userId) => {
  loadingMessages.value = true
  try {
    console.log('[DEBUG] 获取与用户的消息，userId:', userId)
    const response = await messagesAPI.getMessagesWithUser(userId)
    messages.value = response.messages || []
    
    // 更新用户信息（如果API返回了）
    if (response.other_user) {
      selectedUser.value = response.other_user
      console.log('[DEBUG] 更新用户信息:', selectedUser.value)
    }
    
    // 滚动到底部
    await nextTick()
    scrollToBottom()
    
    // 刷新对话列表（更新未读数）- 但不在这里清除selectedUserId
    // 只在后台刷新，不影响当前选中的对话
    fetchConversations().catch(err => {
      console.error('刷新对话列表失败:', err)
    })
  } catch (error) {
    // 如果获取失败，至少保持当前用户信息不变
    console.error('[DEBUG] 获取聊天记录失败:', error)
    messages.value = []
    
    // 不要在这里调用fetchConversations，避免重置状态
    // 只有在用户信息不存在时才显示错误
    if (!selectedUser.value || !selectedUser.value.id) {
      ElMessage({
        message: '获取聊天记录失败：' + (error.message || '未知错误'),
        type: 'error'
      })
    }
  } finally {
    loadingMessages.value = false
  }
}

// 发送消息
const handleSendMessage = async () => {
  if (!inputMessage.value.trim() || !selectedUserId.value) {
    return
  }
  
  sending.value = true
  try {
    await messagesAPI.sendMessage({
      receiver_id: selectedUserId.value,
      account_id: selectedAccountId.value,
      content: inputMessage.value.trim()
    })
    
    inputMessage.value = ''
    
    // 刷新消息列表
    await fetchMessagesWithUser(selectedUserId.value)
    
    // 刷新对话列表
    await fetchConversations()
  } catch (error) {
    ElMessage({
      message: '发送失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    sending.value = false
  }
}

// 滚动到底部
const scrollToBottom = () => {
  if (messagesAreaRef.value) {
    messagesAreaRef.value.scrollTop = messagesAreaRef.value.scrollHeight
  }
}

// 监听消息变化，自动滚动
watch(messages, () => {
  nextTick(() => {
    scrollToBottom()
  })
}, { deep: true })

// 监听路由query变化
watch(
  () => route.query,
  (newQuery) => {
    if (newQuery.seller_id && !selectedUserId.value) {
      console.log('[DEBUG] 路由query变化，重新处理seller_id')
      fetchConversations()
    }
  },
  { immediate: false }
)

onMounted(async () => {
  console.log('[DEBUG] MessagesView mounted, query:', route.query)
  await fetchConversations()
  console.log('[DEBUG] fetchConversations完成, selectedUserId:', selectedUserId.value)
})
</script>

<style scoped>
.messages-container {
  width: 100%;
  height: calc(100vh - 130px);
  padding: 20px;
  box-sizing: border-box;
}

.chat-layout {
  display: flex;
  height: 100%;
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

/* 左侧对话列表 */
.conversations-sidebar {
  width: 320px;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
}

.sidebar-header {
  padding: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #e4e7ed;
  background: #fff;
}

.sidebar-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.conversations-list {
  flex: 1;
  overflow-y: auto;
  background: #fff;
}

.empty-conversations {
  padding: 40px 20px;
}

.conversation-item {
  display: flex;
  padding: 15px 20px;
  cursor: pointer;
  border-bottom: 1px solid #f0f0f0;
  transition: background-color 0.2s;
}

.conversation-item:hover {
  background-color: #f5f7fa;
}

.conversation-item.active {
  background-color: #e6f4ff;
  border-left: 3px solid #409eff;
}

.conversation-avatar {
  margin-right: 12px;
  flex-shrink: 0;
}

.conversation-info {
  flex: 1;
  min-width: 0;
}

.conversation-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.conversation-name {
  font-weight: 500;
  font-size: 15px;
  color: #303133;
}

.conversation-time {
  font-size: 12px;
  color: #909399;
  flex-shrink: 0;
}

.conversation-preview {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.last-message {
  font-size: 13px;
  color: #606266;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.message-badge {
  margin-left: 8px;
}

/* 右侧聊天区域 */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #fff;
}

.no-selection {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.chat-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.chat-header {
  padding: 15px 20px;
  border-bottom: 1px solid #e4e7ed;
  background: #fff;
}

.chat-user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-details {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.user-name {
  font-weight: 500;
  font-size: 16px;
  color: #303133;
}

.account-link {
  font-size: 12px;
}

.messages-area {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f5f7fa;
}

.empty-messages {
  text-align: center;
  padding: 40px;
  color: #909399;
}

.message-bubble {
  margin-bottom: 16px;
  display: flex;
}

.message-sent {
  justify-content: flex-end;
}

.message-received {
  justify-content: flex-start;
}

.message-content {
  max-width: 60%;
  padding: 10px 14px;
  border-radius: 8px;
  position: relative;
}

.message-sent .message-content {
  background: #409eff;
  color: #fff;
  border-bottom-right-radius: 2px;
}

.message-received .message-content {
  background: #fff;
  color: #303133;
  border-bottom-left-radius: 2px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
}

.message-text {
  word-wrap: break-word;
  line-height: 1.5;
  margin-bottom: 4px;
}

.message-time {
  font-size: 11px;
  opacity: 0.7;
  text-align: right;
}

.message-received .message-time {
  text-align: left;
}

.chat-input-area {
  padding: 15px 20px;
  border-top: 1px solid #e4e7ed;
  background: #fff;
}

.input-wrapper {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.input-actions {
  display: flex;
  justify-content: flex-end;
}

/* 滚动条样式 */
.conversations-list::-webkit-scrollbar,
.messages-area::-webkit-scrollbar {
  width: 6px;
}

.conversations-list::-webkit-scrollbar-track,
.messages-area::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.conversations-list::-webkit-scrollbar-thumb,
.messages-area::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.conversations-list::-webkit-scrollbar-thumb:hover,
.messages-area::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>
