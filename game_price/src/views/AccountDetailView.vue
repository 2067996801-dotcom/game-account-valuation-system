<template>
  <div class="detail-container" v-loading="loading">
    <el-card v-if="account">
      <template #header>
        <div class="header-content">
          <h2>{{ account.title }}</h2>
          <el-tag :type="getStatusType(account.status)">
            {{ getStatusText(account.status) }}
          </el-tag>
        </div>
      </template>

      <el-row :gutter="20">
        <el-col :span="16">
          <!-- 图片展示 -->
          <div class="images-section" v-if="account.images && account.images.length > 0">
            <el-image v-for="(img, index) in account.images" :key="index" :src="img" :preview-src-list="account.images"
              :initial-index="index" fit="cover" class="account-image" />
          </div>
          <div v-else class="no-images">暂无图片</div>

          <!-- 详细信息 -->
          <el-descriptions title="账号信息" :column="2" border class="info-section">
            <el-descriptions-item label="段位">{{ account.rank || '未知' }}</el-descriptions-item>
            <el-descriptions-item label="贵族等级">{{ account.vip_level || '未知' }}</el-descriptions-item>
            <el-descriptions-item label="皮肤数量">{{ account.skin_count || 0 }}个</el-descriptions-item>
            <el-descriptions-item label="英雄数量">{{ account.hero_count || 0 }}个</el-descriptions-item>
            <el-descriptions-item label="二次实名">{{ account.second_auth || '未知' }}</el-descriptions-item>
            <el-descriptions-item label="防沉迷">{{ account.anti_addiction || '未知' }}</el-descriptions-item>
            <el-descriptions-item label="系统版本">{{ account.system_version || '未知' }}</el-descriptions-item>
            <el-descriptions-item label="账号类型">{{ account.account_type || '未知' }}</el-descriptions-item>
            <el-descriptions-item label="服务区">{{ account.service_area || '未知' }}</el-descriptions-item>
            <el-descriptions-item label="服务器">{{ account.server || '未知' }}</el-descriptions-item>
          </el-descriptions>

          <!-- 详细描述 -->
          <div class="description-section" v-if="account.description">
            <h3>详细描述</h3>
            <p>{{ account.description }}</p>
          </div>
        </el-col>

        <el-col :span="8">
          <el-card class="price-card">
            <div class="price-info">
              <div class="main-price">
                <span class="price-label">售价</span>
                <span class="price-value">¥{{ account.price.toFixed(2) }}</span>
              </div>
              <div v-if="account.predicted_price" class="predicted-price">
                <span class="label">模型预测价格：</span>
                <span class="value">¥{{ account.predicted_price.toFixed(2) }}</span>
              </div>
            </div>

            <div class="seller-info">
              <h4>卖家信息</h4>
              <p>用户名：{{ account.seller?.username || '未知' }}</p>
              <p>发布时间：{{ formatDate(account.created_at) }}</p>
            </div>

            <div class="action-buttons">
              <el-button v-if="account.status === 'approved' && account.seller_id !== currentUserId && userStore.isAuthenticated" type="primary"
                size="large" style="width: 100%; margin-bottom: 10px" @click="handleBuy">
                立即购买
              </el-button>
              <el-button v-if="account.seller_id !== currentUserId || !userStore.isAuthenticated" type="primary" size="large" style="width: 100%; margin-bottom: 10px" @click="contactSeller">
                联系卖家
              </el-button>
              <el-button type="info" size="large" style="width: 100%; margin-bottom: 10px" @click="showPriceComparison">
                <el-icon style="margin-right: 5px"><TrendCharts /></el-icon>
                账号AI估价对比
              </el-button>
              <el-button size="large" style="width: 100%" @click="goBack">
                返回列表
              </el-button>
            </div>

            <div class="stats">
              <div class="stat-item">
                <span class="label">浏览次数：</span>
                <span class="value">{{ account.view_count }}</span>
              </div>
              <div class="stat-item">
                <span class="label">收藏次数：</span>
                <span class="value">{{ account.favorite_count }}</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </el-card>

    <!-- AI估价对比对话框 -->
    <el-dialog v-model="priceComparisonVisible" title="账号AI估价对比" width="600px" align-center>
      <div class="price-comparison-content" v-if="account">
        <div class="comparison-header">
          <h3>{{ account.title?.substring(0, 50) || '账号估价对比' }}</h3>
        </div>

        <div class="price-comparison-cards">
          <!-- 实际售价 -->
          <el-card class="price-card-item" shadow="hover">
            <div class="card-header">
              <el-icon :size="24" color="#409eff"><Money /></el-icon>
              <span class="card-title">实际售价</span>
            </div>
            <div class="card-value actual-price">
              ¥{{ account.price.toFixed(2) }}
            </div>
            <div class="card-desc">卖家设定的价格</div>
          </el-card>

          <!-- AI预测价格 -->
          <el-card class="price-card-item" shadow="hover" v-if="aiPredictedPrice !== null">
            <div class="card-header">
              <el-icon :size="24" color="#67c23a"><DataAnalysis /></el-icon>
              <span class="card-title">AI预测价格</span>
            </div>
            <div class="card-value predicted-price">
              ¥{{ aiPredictedPrice.toFixed(2) }}
            </div>
            <div class="card-desc">基于机器学习模型实时预测</div>
          </el-card>

          <!-- 预测中 -->
          <el-card class="price-card-item" shadow="hover" v-else-if="predicting">
            <div class="card-header">
              <el-icon :size="24" color="#409eff" class="is-loading"><Loading /></el-icon>
              <span class="card-title">AI预测价格</span>
            </div>
            <div class="card-value no-prediction">
              预测中...
            </div>
            <div class="card-desc">正在使用AI模型分析账号特征</div>
          </el-card>

          <!-- 未预测 -->
          <el-card class="price-card-item" shadow="hover" v-else>
            <div class="card-header">
              <el-icon :size="24" color="#909399"><Warning /></el-icon>
              <span class="card-title">AI预测价格</span>
            </div>
            <div class="card-value no-prediction">
              点击按钮获取预测
            </div>
            <div class="card-desc">点击"账号AI估价对比"按钮获取AI预测</div>
          </el-card>
        </div>

        <!-- 价格差异分析 -->
        <div class="price-difference" v-if="aiPredictedPrice !== null">
          <el-divider>价格差异分析</el-divider>
          <div class="difference-info">
            <div class="difference-item">
              <span class="label">价格差异：</span>
              <span :class="['value', getDifferenceType()]">
                {{ getPriceDifference() }}
              </span>
            </div>
            <div class="difference-item">
              <span class="label">差异百分比：</span>
              <span :class="['value', getDifferenceType()]">
                {{ getDifferencePercentage() }}
              </span>
            </div>
            <div class="difference-item">
              <span class="label">价格评估：</span>
              <el-tag :type="getAssessmentType()" size="large">
                {{ getPriceAssessment() }}
              </el-tag>
            </div>
          </div>
        </div>

        <!-- 评估建议 -->
        <div class="assessment-suggestion" v-if="aiPredictedPrice !== null">
          <el-alert :type="getSuggestionType()" :closable="false" show-icon>
            <template #title>
              <strong>购买建议</strong>
            </template>
            <template #default>
              {{ getSuggestionText() }}
            </template>
          </el-alert>
        </div>

        <!-- 账号特征 -->
        <div class="account-features">
          <el-divider>账号特征</el-divider>
          <el-descriptions :column="2" border size="small">
            <el-descriptions-item label="段位">{{ account.rank || '未知' }}</el-descriptions-item>
            <el-descriptions-item label="贵族等级">{{ account.vip_level || '未知' }}</el-descriptions-item>
            <el-descriptions-item label="皮肤数量">{{ account.skin_count || 0 }}个</el-descriptions-item>
            <el-descriptions-item label="英雄数量">{{ account.hero_count || 0 }}个</el-descriptions-item>
            <el-descriptions-item label="二次实名">{{ account.second_auth || '未知' }}</el-descriptions-item>
            <el-descriptions-item label="防沉迷">{{ account.anti_addiction || '未知' }}</el-descriptions-item>
          </el-descriptions>
        </div>

        <div class="comparison-footer">
          <el-alert type="info" :closable="false" show-icon>
            <template #default>
              <small>AI预测价格仅供参考，实际交易价格可能因市场波动、账号稀有度等因素有所差异。建议结合账号实际情况和市场行情综合考虑。</small>
            </template>
          </el-alert>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ElMessage, ElMessageBox } from 'element-plus'
import { TrendCharts, Money, DataAnalysis, Warning, Loading } from '@element-plus/icons-vue'
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { accountsAPI, ordersAPI } from '../api'
import { useUserStore } from '../stores/user'
import { formatDate, getStatusText, getStatusType } from '../utils/request'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const account = ref(null)
const loading = ref(false)
const priceComparisonVisible = ref(false)
const predicting = ref(false)
const aiPredictedPrice = ref(null)

const currentUserId = computed(() => userStore.userId)

const fetchAccount = async () => {
  loading.value = true
  try {
    const response = await accountsAPI.getAccount(route.params.id)
    account.value = response.account
    // 重置AI预测价格
    aiPredictedPrice.value = null
  } catch (error) {
    ElMessage({
      message: '获取账号详情失败：' + (error.message || '未知错误'),
      type: 'error'
    })
    router.push('/')
  } finally {
    loading.value = false
  }
}

const handleBuy = async () => {
  if (!userStore.isAuthenticated) {
    ElMessage({
      message: '请先登录',
      type: 'warning'
    })
    router.push({ name: 'login', query: { redirect: route.fullPath } })
    return
  }

  try {
    await ElMessageBox.confirm(
      `确定要购买此账号吗？\n价格：¥${account.value.price.toFixed(2)}`,
      '确认购买',
      {
        confirmButtonText: '确定购买',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    const response = await ordersAPI.createOrder({
      account_id: account.value.id
    })

    ElMessage({
      message: '订单创建成功',
      type: 'success'
    })
    router.push({ name: 'orders', query: { order_id: response.order.id } })
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage({
        message: '购买失败：' + (error.message || '未知错误'),
        type: 'error'
      })
    }
  }
}

const contactSeller = () => {
  if (!account.value) return
  if (!userStore.isAuthenticated) {
    ElMessage({
      message: '请先登录后再联系卖家',
      type: 'warning'
    })
    router.push({ name: 'login', query: { redirect: route.fullPath } })
    return
  }
  
  // 检查是否是自己的账号
  const sellerId = account.value.seller_id || account.value.seller?.id
  if (sellerId === currentUserId.value) {
    ElMessage({
      message: '不能联系自己',
      type: 'warning'
    })
    return
  }
  
  if (!sellerId) {
    ElMessage({
      message: '无法获取卖家信息',
      type: 'error'
    })
    return
  }
  
  router.push({
    name: 'messages',
    query: {
      account_id: String(account.value.id),
      seller_id: String(sellerId),
      seller_name: account.value.seller?.username || '卖家'
    }
  })
}

const goBack = () => {
  router.back()
}

// 显示价格对比
const showPriceComparison = async () => {
  priceComparisonVisible.value = true
  
  // 如果还没有预测价格，则调用API获取
  if (aiPredictedPrice.value === null && account.value) {
    await fetchAIPredictedPrice()
  }
}

// 获取AI预测价格
const fetchAIPredictedPrice = async () => {
  if (!account.value) return
  
  predicting.value = true
  try {
    // 准备预测所需的数据
    const predictData = {
      title: account.value.title || '',
      rank: account.value.rank || null,
      second_auth: account.value.second_auth || null,
      vip_level: account.value.vip_level || null,
      skin_count: account.value.skin_count || null,
      anti_addiction: account.value.anti_addiction || null
    }
    
    const response = await accountsAPI.predictPrice(predictData)
    aiPredictedPrice.value = response.predicted_price
    
    ElMessage({
      message: 'AI估价完成',
      type: 'success'
    })
  } catch (error) {
    ElMessage({
      message: 'AI估价失败：' + (error.message || '未知错误'),
      type: 'error'
    })
    aiPredictedPrice.value = null
  } finally {
    predicting.value = false
  }
}

// 获取价格差异
const getPriceDifference = () => {
  if (!account.value || aiPredictedPrice.value === null) return '--'
  const diff = account.value.price - aiPredictedPrice.value
  const sign = diff > 0 ? '+' : ''
  return `${sign}¥${diff.toFixed(2)}`
}

// 获取差异百分比
const getDifferencePercentage = () => {
  if (!account.value || aiPredictedPrice.value === null) return '--'
  const diff = ((account.value.price - aiPredictedPrice.value) / aiPredictedPrice.value) * 100
  const sign = diff > 0 ? '+' : ''
  return `${sign}${diff.toFixed(2)}%`
}

// 获取差异类型（用于样式）
const getDifferenceType = () => {
  if (!account.value || aiPredictedPrice.value === null) return ''
  const diff = account.value.price - aiPredictedPrice.value
  if (diff > 0) return 'higher' // 实际价格高于预测
  if (diff < 0) return 'lower'  // 实际价格低于预测
  return 'equal' // 相等
}

// 获取价格评估
const getPriceAssessment = () => {
  if (!account.value || aiPredictedPrice.value === null) return '无法评估'
  const diff = account.value.price - aiPredictedPrice.value
  const percentage = Math.abs((diff / aiPredictedPrice.value) * 100)
  
  if (percentage <= 5) return '价格合理'
  if (percentage <= 15) return diff > 0 ? '价格略高' : '价格略低'
  if (percentage <= 30) return diff > 0 ? '价格偏高' : '价格偏低'
  return diff > 0 ? '价格过高' : '价格较低'
}

// 获取评估类型（用于标签颜色）
const getAssessmentType = () => {
  if (!account.value || aiPredictedPrice.value === null) return 'info'
  const diff = account.value.price - aiPredictedPrice.value
  const percentage = Math.abs((diff / aiPredictedPrice.value) * 100)
  
  if (percentage <= 5) return 'success'
  if (percentage <= 15) return 'warning'
  return 'danger'
}

// 获取建议类型
const getSuggestionType = () => {
  if (!account.value || aiPredictedPrice.value === null) return 'info'
  const diff = account.value.price - aiPredictedPrice.value
  const percentage = Math.abs((diff / aiPredictedPrice.value) * 100)
  
  if (percentage <= 5) return 'success'
  if (percentage <= 15) return 'warning'
  return 'info'
}

// 获取建议文本
const getSuggestionText = () => {
  if (!account.value || aiPredictedPrice.value === null) {
    return '请先获取AI预测价格进行对比分析。'
  }
  
  const diff = account.value.price - aiPredictedPrice.value
  const percentage = Math.abs((diff / aiPredictedPrice.value) * 100)
  
  if (percentage <= 5) {
    return '实际售价与AI预测价格非常接近，价格合理，可以考虑购买。'
  } else if (percentage <= 15) {
    if (diff > 0) {
      return '实际售价略高于AI预测价格，建议与卖家协商价格或关注是否有优惠活动。'
    } else {
      return '实际售价低于AI预测价格，性价比较高，建议尽快考虑购买。'
    }
  } else if (percentage <= 30) {
    if (diff > 0) {
      return '实际售价明显高于AI预测价格，建议仔细对比同类账号，或与卖家协商价格。'
    } else {
      return '实际售价明显低于AI预测价格，可能存在价格优势，但请确认账号信息是否完整。'
    }
  } else {
    if (diff > 0) {
      return '实际售价远高于AI预测价格，建议谨慎考虑，多对比其他账号后再做决定。'
    } else {
      return '实际售价远低于AI预测价格，可能存在较大价格优势，但请仔细核实账号信息。'
    }
  }
}

onMounted(() => {
  fetchAccount()
})
</script>

<style scoped>
.detail-container {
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
  flex: 1;
}

.images-section {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 20px;
}

.account-image {
  width: 200px;
  height: 200px;
  border-radius: 4px;
}

.no-images {
  padding: 40px;
  text-align: center;
  color: #999;
  background-color: #f5f5f5;
  border-radius: 4px;
  margin-bottom: 20px;
}

.info-section {
  margin-bottom: 20px;
}

.description-section {
  margin-top: 20px;
  padding: 20px;
  background-color: #f9f9f9;
  border-radius: 4px;
}

.description-section h3 {
  margin-top: 0;
  margin-bottom: 12px;
}

.description-section p {
  margin: 0;
  line-height: 1.6;
  color: #666;
}

.price-card {
  position: sticky;
  top: 20px;
}

.price-info {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.main-price {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 12px;
}

.price-label {
  font-size: 14px;
  color: #999;
  margin-bottom: 8px;
}

.price-value {
  font-size: 32px;
  font-weight: 600;
  color: #f56c6c;
}

.predicted-price {
  text-align: center;
  font-size: 14px;
  color: #666;
}

.predicted-price .label {
  color: #999;
}

.predicted-price .value {
  color: #409eff;
  font-weight: 500;
}

.seller-info {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.seller-info h4 {
  margin-top: 0;
  margin-bottom: 12px;
}

.seller-info p {
  margin: 8px 0;
  color: #666;
  font-size: 14px;
}

.action-buttons {
  margin-bottom: 20px;
}

.stats {
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 14px;
}

.stat-item .label {
  color: #999;
}

.stat-item .value {
  color: #333;
  font-weight: 500;
}

/* 价格对比对话框样式 */
.price-comparison-content {
  padding: 10px 0;
}

.comparison-header {
  margin-bottom: 20px;
  text-align: center;
}

.comparison-header h3 {
  margin: 0;
  color: #333;
  font-size: 18px;
  font-weight: 600;
}

.price-comparison-cards {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

.price-card-item {
  text-align: center;
  transition: all 0.3s;
}

.price-card-item:hover {
  transform: translateY(-5px);
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-bottom: 15px;
}

.card-title {
  font-size: 14px;
  color: #666;
  font-weight: 500;
}

.card-value {
  font-size: 28px;
  font-weight: 600;
  margin-bottom: 10px;
}

.card-value.actual-price {
  color: #409eff;
}

.card-value.predicted-price {
  color: #67c23a;
}

.card-value.no-prediction {
  color: #909399;
  font-size: 18px;
}

.is-loading {
  animation: rotating 2s linear infinite;
}

@keyframes rotating {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

.card-desc {
  font-size: 12px;
  color: #999;
}

.price-difference {
  margin: 20px 0;
}

.difference-info {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.difference-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  background: #f5f7fa;
  border-radius: 4px;
}

.difference-item .label {
  font-size: 14px;
  color: #666;
}

.difference-item .value {
  font-size: 16px;
  font-weight: 600;
}

.difference-item .value.higher {
  color: #f56c6c;
}

.difference-item .value.lower {
  color: #67c23a;
}

.difference-item .value.equal {
  color: #409eff;
}

.assessment-suggestion {
  margin: 20px 0;
}

.account-features {
  margin: 20px 0;
}

.comparison-footer {
  margin-top: 20px;
}

.comparison-footer small {
  font-size: 12px;
  line-height: 1.6;
}

@media (max-width: 768px) {
  .price-comparison-cards {
    grid-template-columns: 1fr;
  }
}
</style>
