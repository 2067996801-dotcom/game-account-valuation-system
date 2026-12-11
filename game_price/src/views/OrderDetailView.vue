<template>
  <div class="order-detail-container" v-loading="loading">
    <el-card v-if="order">
      <template #header>
        <div class="header-content">
          <h2>订单详情</h2>
          <el-tag :type="getStatusType(order.status)" size="large">
            {{ getStatusText(order.status) }}
          </el-tag>
        </div>
      </template>

      <el-descriptions title="订单信息" :column="2" border>
        <el-descriptions-item label="订单号">{{ order.order_no }}</el-descriptions-item>
        <el-descriptions-item label="订单状态">
          <el-tag :type="getStatusType(order.status)">
            {{ getStatusText(order.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="成交价格">
          <span class="price-value">¥{{ order.price.toFixed(2) }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="支付方式">{{ order.payment_method || '未支付' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDate(order.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="支付时间" v-if="order.payment_time">
          {{ formatDate(order.payment_time) }}
        </el-descriptions-item>
        <el-descriptions-item label="完成时间" v-if="order.completed_time">
          {{ formatDate(order.completed_time) }}
        </el-descriptions-item>
      </el-descriptions>

      <!-- 账号信息 -->
      <div class="account-section" v-if="order.account">
        <h3>账号信息</h3>
        <el-card shadow="hover">
          <div class="account-content">
            <div class="account-image" v-if="order.account.images && order.account.images.length > 0">
              <img :src="order.account.images[0]" alt="账号图片" />
            </div>
            <div class="account-details">
              <h4 @click="goToAccount(order.account.id)" class="account-title">
                {{ order.account.title }}
              </h4>
              <el-descriptions :column="2" size="small">
                <el-descriptions-item label="段位">{{ order.account.rank || '未知' }}</el-descriptions-item>
                <el-descriptions-item label="贵族等级">{{ order.account.vip_level || '未知' }}</el-descriptions-item>
                <el-descriptions-item label="皮肤数量">{{ order.account.skin_count || 0 }}个</el-descriptions-item>
                <el-descriptions-item label="英雄数量">{{ order.account.hero_count || 0 }}个</el-descriptions-item>
                <el-descriptions-item label="二次实名">{{ order.account.second_auth || '未知' }}</el-descriptions-item>
                <el-descriptions-item label="防沉迷">{{ order.account.anti_addiction || '未知' }}</el-descriptions-item>
              </el-descriptions>
            </div>
          </div>
        </el-card>
      </div>

      <!-- 用户信息 -->
      <div class="user-section">
        <h3>交易双方</h3>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-card shadow="hover">
              <div class="user-card">
                <el-avatar :size="50" :src="order.buyer?.avatar">
                  {{ order.buyer?.username?.charAt(0).toUpperCase() }}
                </el-avatar>
                <div class="user-info">
                  <div class="user-role">买家</div>
                  <div class="user-name">{{ order.buyer?.username || '未知' }}</div>
                  <div class="user-email" v-if="order.buyer?.email">{{ order.buyer.email }}</div>
                </div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="hover">
              <div class="user-card">
                <el-avatar :size="50" :src="order.seller?.avatar">
                  {{ order.seller?.username?.charAt(0).toUpperCase() }}
                </el-avatar>
                <div class="user-info">
                  <div class="user-role">卖家</div>
                  <div class="user-name">{{ order.seller?.username || '未知' }}</div>
                  <div class="user-email" v-if="order.seller?.email">{{ order.seller.email }}</div>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <!-- 备注信息 -->
      <div class="notes-section" v-if="order.buyer_note || order.seller_note">
        <h3>备注信息</h3>
        <el-card shadow="hover">
          <div v-if="order.buyer_note" class="note-item">
            <div class="note-label">买家备注：</div>
            <div class="note-content">{{ order.buyer_note }}</div>
          </div>
          <div v-if="order.seller_note" class="note-item">
            <div class="note-label">卖家备注：</div>
            <div class="note-content">{{ order.seller_note }}</div>
          </div>
        </el-card>
      </div>

      <!-- 评价信息 -->
      <div class="rating-section" v-if="order.buyer_rating || order.seller_rating">
        <h3>评价信息</h3>
        <el-card shadow="hover">
          <div v-if="order.buyer_rating" class="rating-item">
            <div class="rating-header">
              <span class="rating-label">买家评价：</span>
              <el-rate v-model="order.buyer_rating" disabled show-score :score-template="`${order.buyer_rating}分`" />
            </div>
            <div v-if="order.buyer_comment" class="rating-comment">{{ order.buyer_comment }}</div>
          </div>
          <div v-if="order.seller_rating" class="rating-item">
            <div class="rating-header">
              <span class="rating-label">卖家评价：</span>
              <el-rate v-model="order.seller_rating" disabled show-score :score-template="`${order.seller_rating}分`" />
            </div>
            <div v-if="order.seller_comment" class="rating-comment">{{ order.seller_comment }}</div>
          </div>
        </el-card>
      </div>

      <!-- 操作按钮 -->
      <div class="action-buttons">
        <el-button @click="goBack">返回</el-button>
        <el-button v-if="order.status === 'pending' && isBuyer" type="primary" @click="handlePay">
          立即支付
        </el-button>
        <el-button v-if="order.status === 'paid' && !isBuyer" type="success" @click="handleShip">
          发送账号
        </el-button>
        <el-button v-if="order.status === 'shipped' && isBuyer" type="success" @click="handleComplete">
          确认完成
        </el-button>
        <el-button
          v-if="order.status === 'pending' || order.status === 'paid' || order.status === 'shipped'"
          @click="handleCancel"
        >
          取消订单
        </el-button>
        <el-button
          v-if="order.status === 'completed' && !order.buyer_rating && isBuyer"
          type="warning"
          @click="handleRate"
        >
          评价订单
        </el-button>
      </div>
    </el-card>

    <!-- 支付对话框 -->
    <el-dialog v-model="payDialogVisible" title="支付订单" width="500px">
      <el-form :model="payForm" label-width="100px">
        <el-form-item label="订单号">
          <span>{{ order?.order_no }}</span>
        </el-form-item>
        <el-form-item label="支付金额">
          <span class="pay-amount">¥{{ order?.price.toFixed(2) }}</span>
        </el-form-item>
        <el-form-item label="支付方式">
          <el-select v-model="payForm.payment_method" placeholder="请选择支付方式">
            <el-option label="支付宝" value="支付宝" />
            <el-option label="微信支付" value="微信支付" />
            <el-option label="银行卡" value="银行卡" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="payDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmPay" :loading="paying">确认支付</el-button>
      </template>
    </el-dialog>

    <!-- 评价对话框 -->
    <el-dialog v-model="rateDialogVisible" title="评价订单" width="500px">
      <el-form :model="rateForm" label-width="100px">
        <el-form-item label="评分" required>
          <el-rate v-model="rateForm.rating" :max="5" />
        </el-form-item>
        <el-form-item label="评价内容">
          <el-input v-model="rateForm.comment" type="textarea" :rows="4" placeholder="请输入评价内容（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmRate" :loading="rating">提交评价</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ElMessage, ElMessageBox } from 'element-plus'
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ordersAPI } from '../api'
import { formatDate } from '../utils/request'
import { useUserStore } from '../stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const order = ref(null)
const loading = ref(false)
const payDialogVisible = ref(false)
const rateDialogVisible = ref(false)
const paying = ref(false)
const rating = ref(false)

const payForm = reactive({
  payment_method: '其他'
})

const rateForm = reactive({
  rating: 5,
  comment: ''
})

const isBuyer = computed(() => {
  return order.value && order.value.buyer_id === userStore.userId
})

const getStatusText = (status) => {
  const statusMap = {
    'pending': '待支付',
    'paid': '已支付',
    'shipped': '已发送',
    'completed': '已完成',
    'cancelled': '已取消',
    'refunded': '已退款'
  }
  return statusMap[status] || status
}

const getStatusType = (status) => {
  const typeMap = {
    'pending': 'warning',
    'paid': 'primary',
    'shipped': 'info',
    'completed': 'success',
    'cancelled': 'danger',
    'refunded': 'info'
  }
  return typeMap[status] || ''
}

const fetchOrder = async () => {
  loading.value = true
  try {
    const response = await ordersAPI.getOrder(route.params.id)
    order.value = response.order
  } catch (error) {
    ElMessage({
      message: '获取订单详情失败：' + (error.message || '未知错误'),
      type: 'error'
    })
    router.push('/orders')
  } finally {
    loading.value = false
  }
}

const handlePay = () => {
  payForm.payment_method = '其他'
  payDialogVisible.value = true
}

const confirmPay = async () => {
  if (!payForm.payment_method) {
    ElMessage({
      message: '请选择支付方式',
      type: 'warning'
    })
    return
  }

  paying.value = true
  try {
    await ordersAPI.payOrder(order.value.id, {
      payment_method: payForm.payment_method
    })
    ElMessage({
      message: '支付成功',
      type: 'success'
    })
    payDialogVisible.value = false
    await fetchOrder()
  } catch (error) {
    ElMessage({
      message: '支付失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    paying.value = false
  }
}

const handleShip = async () => {
  try {
    await ElMessageBox.confirm('确认已发送账号信息给买家吗？', '提示', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await ordersAPI.shipOrder(order.value.id)
    ElMessage({
      message: '账号信息已发送',
      type: 'success'
    })
    await fetchOrder()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage({
        message: '操作失败：' + (error.message || '未知错误'),
        type: 'error'
      })
    }
  }
}

const handleComplete = async () => {
  try {
    await ElMessageBox.confirm('确认收到账号信息并完成此订单吗？', '提示', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await ordersAPI.completeOrder(order.value.id)
    ElMessage({
      message: '订单已完成',
      type: 'success'
    })
    await fetchOrder()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage({
        message: '操作失败：' + (error.message || '未知错误'),
        type: 'error'
      })
    }
  }
}

const handleCancel = async () => {
  try {
    await ElMessageBox.confirm('确定要取消此订单吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await ordersAPI.cancelOrder(order.value.id)
    ElMessage({
      message: '订单已取消',
      type: 'success'
    })
    await fetchOrder()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage({
        message: '取消失败：' + (error.message || '未知错误'),
        type: 'error'
      })
    }
  }
}

const handleRate = () => {
  rateForm.rating = 5
  rateForm.comment = ''
  rateDialogVisible.value = true
}

const confirmRate = async () => {
  if (!rateForm.rating) {
    ElMessage({
      message: '请选择评分',
      type: 'warning'
    })
    return
  }

  rating.value = true
  try {
    await ordersAPI.rateOrder(order.value.id, {
      rating: rateForm.rating,
      comment: rateForm.comment
    })
    ElMessage({
      message: '评价成功',
      type: 'success'
    })
    rateDialogVisible.value = false
    await fetchOrder()
  } catch (error) {
    ElMessage({
      message: '评价失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    rating.value = false
  }
}

const goBack = () => {
  router.back()
}

const goToAccount = (accountId) => {
  router.push(`/account/${accountId}`)
}

onMounted(() => {
  fetchOrder()
})
</script>

<style scoped>
.order-detail-container {
  width: 100%;
  padding: 20px 40px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-content h2 {
  margin: 0;
}

.price-value {
  font-size: 20px;
  font-weight: 700;
  color: #ff6a00;
}

.account-section,
.user-section,
.notes-section,
.rating-section {
  margin-top: 30px;
}

.account-section h3,
.user-section h3,
.notes-section h3,
.rating-section h3 {
  margin-bottom: 16px;
  font-size: 18px;
  font-weight: 600;
}

.account-content {
  display: flex;
  gap: 20px;
}

.account-image {
  width: 200px;
  height: 200px;
  border-radius: 8px;
  overflow: hidden;
  background: #f5f5f5;
  flex-shrink: 0;
}

.account-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.account-details {
  flex: 1;
}

.account-title {
  font-size: 18px;
  font-weight: 500;
  color: #333;
  margin: 0 0 16px 0;
  cursor: pointer;
  transition: color 0.3s;
}

.account-title:hover {
  color: #409eff;
}

.user-card {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-info {
  flex: 1;
}

.user-role {
  font-size: 12px;
  color: #999;
  margin-bottom: 4px;
}

.user-name {
  font-size: 16px;
  font-weight: 500;
  color: #333;
  margin-bottom: 4px;
}

.user-email {
  font-size: 13px;
  color: #666;
}

.note-item {
  margin-bottom: 16px;
}

.note-item:last-child {
  margin-bottom: 0;
}

.note-label {
  font-weight: 500;
  color: #666;
  margin-bottom: 8px;
}

.note-content {
  color: #333;
  line-height: 1.6;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
}

.rating-item {
  margin-bottom: 20px;
}

.rating-item:last-child {
  margin-bottom: 0;
}

.rating-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.rating-label {
  font-weight: 500;
  color: #666;
  min-width: 80px;
}

.rating-comment {
  color: #333;
  line-height: 1.6;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
  margin-top: 8px;
}

.action-buttons {
  margin-top: 30px;
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.pay-amount {
  font-size: 24px;
  font-weight: 700;
  color: #ff6a00;
}
</style>
