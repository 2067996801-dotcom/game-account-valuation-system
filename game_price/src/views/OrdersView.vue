<template>
  <div class="orders-container">
    <el-card>
      <template #header>
        <div class="header-content">
          <h2>我的订单</h2>
          <el-radio-group v-model="orderRole" @change="fetchOrders">
            <el-radio-button label="buyer">我买的</el-radio-button>
            <el-radio-button label="seller">我卖的</el-radio-button>
          </el-radio-group>
        </div>
      </template>

      <el-tabs v-model="activeStatus" @tab-change="handleStatusChange">
        <el-tab-pane label="全部" name=""></el-tab-pane>
        <el-tab-pane label="待支付" name="pending"></el-tab-pane>
        <el-tab-pane label="已支付" name="paid"></el-tab-pane>
        <el-tab-pane label="已发送" name="shipped"></el-tab-pane>
        <el-tab-pane label="已完成" name="completed"></el-tab-pane>
        <el-tab-pane label="已取消" name="cancelled"></el-tab-pane>
      </el-tabs>

      <div class="orders-list" v-loading="loading">
        <div v-if="orders.length === 0" class="empty-state">
          <el-empty description="暂无订单" />
        </div>

        <div v-else class="order-items">
          <div v-for="order in orders" :key="order.id" class="order-item">
            <el-card shadow="hover">
              <div class="order-header">
                <div class="order-info">
                  <span class="order-no">订单号：{{ order.order_no }}</span>
                  <el-tag :type="getStatusType(order.status)" size="small">
                    {{ getStatusText(order.status) }}
                  </el-tag>
                </div>
                <div class="order-time">
                  {{ formatDate(order.created_at) }}
                </div>
              </div>

              <div class="order-content">
                <div class="account-info" v-if="order.account">
                  <div class="account-image">
                    <img v-if="order.account.images && order.account.images.length > 0" :src="order.account.images[0]"
                      alt="账号图片" />
                    <div v-else class="no-image">
                      <el-icon>
                        <Picture />
                      </el-icon>
                    </div>
                  </div>
                  <div class="account-details">
                    <h4 @click="goToAccount(order.account_id)" class="account-title">
                      {{ order.account.title }}
                    </h4>
                    <div class="account-meta">
                      <span>{{ order.account.rank || '未知' }}</span>
                      <span>|</span>
                      <span>{{ order.account.vip_level || '未知' }}</span>
                      <span>|</span>
                      <span>{{ order.account.skin_count || 0 }}皮肤</span>
                    </div>
                  </div>
                </div>

                <div class="order-side">
                  <div class="price-info">
                    <span class="price-label">成交价格</span>
                    <span class="price-value">¥{{ order.price.toFixed(2) }}</span>
                  </div>

                  <div class="user-info" v-if="orderRole === 'buyer' && order.seller">
                    <span class="label">卖家：</span>
                    <span>{{ order.seller.username }}</span>
                  </div>
                  <div class="user-info" v-if="orderRole === 'seller' && order.buyer">
                    <span class="label">买家：</span>
                    <span>{{ order.buyer.username }}</span>
                  </div>
                </div>
              </div>

              <div class="order-actions">
                <el-button v-if="order.status === 'pending' && orderRole === 'buyer'" type="primary"
                  @click="handlePay(order)">
                  立即支付
                </el-button>
                <el-button v-if="order.status === 'paid' && orderRole === 'seller'" type="success"
                  @click="handleShip(order)">
                  发送账号
                </el-button>
                <el-button v-if="order.status === 'shipped' && orderRole === 'buyer'" type="success"
                  @click="handleComplete(order)">
                  确认完成
                </el-button>
                <el-button
                  v-if="order.status === 'pending' || order.status === 'paid' || order.status === 'shipped'"
                  @click="handleCancel(order)">
                  取消订单
                </el-button>
                <el-button v-if="order.status === 'completed' && !order.buyer_rating && orderRole === 'buyer'"
                  type="warning" @click="handleRate(order)">
                  评价
                </el-button>
                <el-button @click="viewOrderDetail(order.id)">查看详情</el-button>
              </div>
            </el-card>
          </div>
        </div>
      </div>

      <!-- 分页 -->
      <div class="pagination-wrapper" v-if="total > 0">
        <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize" :total="total"
          layout="total, prev, pager, next" @current-change="fetchOrders" />
      </div>
    </el-card>

    <!-- 支付对话框 -->
    <el-dialog v-model="payDialogVisible" title="支付订单" width="500px">
      <el-form :model="payForm" label-width="100px">
        <el-form-item label="订单号">
          <span>{{ currentOrder?.order_no }}</span>
        </el-form-item>
        <el-form-item label="支付金额">
          <span class="pay-amount">¥{{ currentOrder?.price.toFixed(2) }}</span>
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
import { Picture } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ordersAPI } from '../api'
import { formatDate } from '../utils/request'

const router = useRouter()

const orders = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const orderRole = ref('buyer')
const activeStatus = ref('')

const payDialogVisible = ref(false)
const rateDialogVisible = ref(false)
const paying = ref(false)
const rating = ref(false)
const currentOrder = ref(null)

const payForm = reactive({
  payment_method: '其他'
})

const rateForm = reactive({
  rating: 5,
  comment: ''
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

const fetchOrders = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      per_page: pageSize.value,
      role: orderRole.value
    }
    if (activeStatus.value) {
      params.status = activeStatus.value
    }

    const response = await ordersAPI.getOrders(params)
    orders.value = response.orders || []
    total.value = response.total || 0
  } catch (error) {
    ElMessage({
      message: '获取订单列表失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    loading.value = false
  }
}

const handleStatusChange = () => {
  currentPage.value = 1
  fetchOrders()
}

const handlePay = (order) => {
  currentOrder.value = order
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
    await ordersAPI.payOrder(currentOrder.value.id, {
      payment_method: payForm.payment_method
    })
    ElMessage({
      message: '支付成功',
      type: 'success'
    })
    payDialogVisible.value = false
    fetchOrders()
  } catch (error) {
    ElMessage({
      message: '支付失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    paying.value = false
  }
}

const handleShip = async (order) => {
  try {
    await ElMessageBox.confirm('确认已发送账号信息给买家吗？', '提示', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await ordersAPI.shipOrder(order.id)
    ElMessage({
      message: '账号信息已发送',
      type: 'success'
    })
    fetchOrders()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage({
        message: '操作失败：' + (error.message || '未知错误'),
        type: 'error'
      })
    }
  }
}

const handleComplete = async (order) => {
  try {
    await ElMessageBox.confirm('确认收到账号信息并完成此订单吗？', '提示', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await ordersAPI.completeOrder(order.id)
    ElMessage({
      message: '订单已完成',
      type: 'success'
    })
    fetchOrders()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage({
        message: '操作失败：' + (error.message || '未知错误'),
        type: 'error'
      })
    }
  }
}

const handleCancel = async (order) => {
  try {
    await ElMessageBox.confirm('确定要取消此订单吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await ordersAPI.cancelOrder(order.id)
    ElMessage({
      message: '订单已取消',
      type: 'success'
    })
    fetchOrders()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage({
        message: '取消失败：' + (error.message || '未知错误'),
        type: 'error'
      })
    }
  }
}

const handleRate = (order) => {
  currentOrder.value = order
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
    await ordersAPI.rateOrder(currentOrder.value.id, {
      rating: rateForm.rating,
      comment: rateForm.comment
    })
    ElMessage({
      message: '评价成功',
      type: 'success'
    })
    rateDialogVisible.value = false
    fetchOrders()
  } catch (error) {
    ElMessage({
      message: '评价失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    rating.value = false
  }
}

const viewOrderDetail = (orderId) => {
  router.push(`/order/${orderId}`)
}

const goToAccount = (accountId) => {
  router.push(`/account/${accountId}`)
}

onMounted(() => {
  fetchOrders()
})
</script>

<style scoped>
.orders-container {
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

.orders-list {
  margin-top: 20px;
}

.order-items {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.order-item {
  width: 100%;
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f0f0f0;
}

.order-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.order-no {
  font-size: 14px;
  color: #666;
}

.order-time {
  font-size: 12px;
  color: #999;
}

.order-content {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 16px;
}

.account-info {
  display: flex;
  gap: 16px;
  flex: 1;
}

.account-image {
  width: 120px;
  height: 120px;
  border-radius: 8px;
  overflow: hidden;
  background: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.account-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-image {
  color: #ccc;
}

.account-details {
  flex: 1;
}

.account-title {
  font-size: 16px;
  font-weight: 500;
  color: #333;
  margin: 0 0 8px 0;
  cursor: pointer;
  transition: color 0.3s;
}

.account-title:hover {
  color: #409eff;
}

.account-meta {
  font-size: 13px;
  color: #999;
  display: flex;
  gap: 8px;
}

.order-side {
  text-align: right;
  min-width: 150px;
}

.price-info {
  margin-bottom: 12px;
}

.price-label {
  display: block;
  font-size: 12px;
  color: #999;
  margin-bottom: 4px;
}

.price-value {
  font-size: 24px;
  font-weight: 700;
  color: #ff6a00;
}

.user-info {
  font-size: 13px;
  color: #666;
}

.user-info .label {
  color: #999;
}

.order-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

.pagination-wrapper {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

.pay-amount {
  font-size: 24px;
  font-weight: 700;
  color: #ff6a00;
}

.empty-state {
  padding: 60px 0;
}
</style>
