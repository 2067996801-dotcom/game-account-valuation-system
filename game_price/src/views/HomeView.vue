<template>
  <div class="home-container">
    <!-- 轮播图区域（80%宽度，居中） -->
    <div class="banner-section">
      <div class="banner-container">
        <el-carousel :interval="4000" height="300px" indicator-position="outside" v-if="banners.length > 0">
          <el-carousel-item v-for="banner in banners" :key="banner.id">
            <div class="banner-item" @click="handleBannerClick(banner)">
              <img :src="banner.image_url" :alt="banner.title || '轮播图'" />
              <div v-if="banner.title || banner.description" class="banner-overlay">
                <div class="banner-text">
                  <h3 v-if="banner.title">{{ banner.title }}</h3>
                  <p v-if="banner.description">{{ banner.description }}</p>
                </div>
              </div>
            </div>
          </el-carousel-item>
        </el-carousel>
        <div v-else class="banner-placeholder">
          <el-icon :size="60" color="#ccc">
            <Picture />
          </el-icon>
          <p>暂无轮播图</p>
        </div>
      </div>
    </div>

    <!-- 账号列表区域（80%宽度，居中） -->
    <div class="accounts-section">
      <div class="accounts-container">
        <!-- 分类/热门关键词 -->
        <div class="categories-section">
          <div class="category-title">热门分类：</div>
          <div class="category-tags">
            <span class="category-tag" :class="{ active: !searchForm.search }" @click="clearKeyword">
              全部
            </span>
            <span v-for="keyword in hotKeywords" :key="keyword" class="category-tag"
              :class="{ active: searchForm.search === keyword }" @click="searchByKeyword(keyword)">
              {{ keyword }}
            </span>
          </div>
        </div>

        <!-- 筛选区域 -->
        <div class="filter-bar">
          <div class="sort-buttons">
            <el-button :type="sortBy === 'comprehensive' ? 'primary' : ''" @click="setSort('comprehensive')"
              size="small">
              综合
            </el-button>
            <el-button :type="sortBy === 'price_drop' ? 'primary' : ''" @click="setSort('price_drop')" size="small">
              新降价
            </el-button>
            <el-button :type="sortBy === 'new' ? 'primary' : ''" @click="setSort('new')" size="small">
              新发布
            </el-button>
          </div>

          <div class="filter-options">
            <el-select v-model="searchForm.rank" placeholder="段位" clearable size="small" style="width: 120px"
              @change="handleFilterChange">
              <el-option v-for="rank in rankOptions" :key="rank" :label="rank" :value="rank" />
            </el-select>
            <el-select v-model="searchForm.vip_level" placeholder="贵族" clearable size="small"
              style="width: 100px; margin-left: 8px" @change="handleFilterChange">
              <el-option v-for="vip in vipOptions" :key="vip" :label="vip" :value="vip" />
            </el-select>
            <div class="price-filter">
              <span class="filter-label">价格：</span>
              <el-input-number v-model="searchForm.min_price" :min="0" :precision="0" placeholder="最低" size="small"
                style="width: 100px" @change="handleFilterChange" />
              <span style="margin: 0 8px">-</span>
              <el-input-number v-model="searchForm.max_price" :min="0" :precision="0" placeholder="最高" size="small"
                style="width: 100px" @change="handleFilterChange" />
            </div>
            <el-button type="default" size="small" style="margin-left: 12px" @click="resetFilters">
              重置
            </el-button>
          </div>
        </div>

        <!-- 账号列表 -->
        <div v-if="accounts.length === 0 && !loading" class="empty-state">
          <div class="empty-illustration">
            <el-icon :size="120" color="#ccc">
              <Box />
            </el-icon>
          </div>
          <p class="empty-text">没有找到你想要的账号~</p>
          <p class="empty-hint">减少筛选内容试试</p>
        </div>

        <div v-else class="accounts-grid" v-loading="loading">
          <div v-for="account in accounts" :key="account.id" class="account-card" @click="goToDetail(account.id)">
            <div class="account-image">
              <img v-if="account.images && account.images.length > 0" :src="account.images[0]" alt="账号图片" />
              <div v-else class="no-image">
                <el-icon :size="40">
                  <Picture />
                </el-icon>
              </div>
              <div class="account-status-badge">
                <el-tag :type="getStatusType(account.status)" size="small">
                  {{ getStatusText(account.status) }}
                </el-tag>
              </div>
            </div>

            <div class="account-info">
              <h3 class="account-title" :title="account.title">
                {{ account.title.length > 40 ? account.title.substring(0, 40) + '...' : account.title }}
              </h3>

              <div class="account-meta">
                <span class="meta-item">{{ account.rank || '未知段位' }}</span>
                <span class="meta-divider">|</span>
                <span class="meta-item">{{ account.vip_level || '未知' }}</span>
                <span class="meta-divider">|</span>
                <span class="meta-item">{{ account.skin_count || 0 }}皮肤</span>
              </div>

              <div class="account-price-row">
                <span class="price">¥{{ account.price.toFixed(2) }}</span>
                <span v-if="account.predicted_price" class="predicted-hint">
                  预测: ¥{{ account.predicted_price.toFixed(2) }}
                </span>
              </div>

              <div class="account-footer">
                <span class="seller-name">{{ account.seller?.username || '未知' }}</span>
                <span class="view-count">浏览 {{ account.view_count }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 分页 -->
        <div class="pagination-wrapper" v-if="total > 0">
          <el-pagination :current-page="currentPage" :page-size="pageSize" :total="total" :page-sizes="[24, 48, 96]"
            layout="total, prev, pager, next, jumper" @current-change="handlePageChange" @size-change="handleSizeChange" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { Box, Picture } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { onMounted, onUnmounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { accountsAPI, bannersAPI } from '../api'
import { getStatusText, getStatusType } from '../utils/request'

const router = useRouter()
const route = useRoute()

const accounts = ref([])
const banners = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(24)
const sortBy = ref('comprehensive')

const searchForm = reactive({
  search: '',
  rank: '',
  vip_level: '',
  min_price: null,
  max_price: null
})

const hotKeywords = [
  'V10账号', '王者段位', '全皮肤', '荣耀典藏',
  '传说皮肤', '星传说', '满英雄', '高段位'
]

const rankOptions = [
  '倔强青铜', '秩序白银', '荣耀黄金', '尊贵铂金',
  '永恒钻石', '至尊星耀', '最强王者', '无双王者',
  '荣耀王者', '非凡王者', '至圣王者', '传奇王者'
]

const vipOptions = ['V0', 'V1', 'V2', 'V3', 'V4', 'V5', 'V6', 'V7', 'V8', 'V9', 'V10']

const fetchBanners = async () => {
  try {
    const response = await bannersAPI.getBanners()
    banners.value = response.banners || []
  } catch (error) {
    // 静默处理轮播图获取失败（不影响主要功能）
  }
}

const fetchAccounts = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      per_page: pageSize.value,
      status: 'approved',
      ...searchForm
    }

    // 移除空值
    Object.keys(params).forEach(key => {
      if (params[key] === '' || params[key] === null) {
        delete params[key]
      }
    })

    const response = await accountsAPI.getAccounts(params)
    let fetchedAccounts = response.accounts || []

    // 根据排序选项排序
    if (sortBy.value === 'price_drop') {
      fetchedAccounts.sort((a, b) => a.price - b.price)
    } else if (sortBy.value === 'new') {
      fetchedAccounts.sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    }

    accounts.value = fetchedAccounts
    total.value = response.total || 0
  } catch (error) {
    ElMessage({
      message: '获取账号列表失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
  fetchAccounts()
}

const searchByKeyword = (keyword) => {
  searchForm.search = keyword
  handleSearch()
}

const clearKeyword = () => {
  searchForm.search = ''
  handleSearch()
}

// 筛选条件改变时自动触发筛选
const handleFilterChange = () => {
  currentPage.value = 1
  fetchAccounts()
}

// 重置所有筛选条件
const resetFilters = () => {
  searchForm.rank = ''
  searchForm.vip_level = ''
  searchForm.min_price = null
  searchForm.max_price = null
  searchForm.search = ''
  currentPage.value = 1
  fetchAccounts()
}

const setSort = (sort) => {
  sortBy.value = sort
  fetchAccounts()
}

const handlePageChange = (page) => {
  // 更新当前页码
  currentPage.value = page
  fetchAccounts()
  // 滚动到账号列表区域
  setTimeout(() => {
    const accountsSection = document.querySelector('.accounts-section')
    if (accountsSection) {
      window.scrollTo({ top: accountsSection.offsetTop - 100, behavior: 'smooth' })
    }
  }, 100)
}

const handleSizeChange = () => {
  currentPage.value = 1
  fetchAccounts()
}

const goToDetail = (id) => {
  router.push(`/account/${id}`)
}

const handleBannerClick = (banner) => {
  if (banner.link_url) {
    if (banner.link_url.startsWith('http')) {
      window.open(banner.link_url, '_blank')
    } else {
      router.push(banner.link_url)
    }
  }
}

// 监听顶部搜索事件
const handleHeaderSearch = (event) => {
  if (event && event.detail) {
    searchForm.search = event.detail
    handleSearch()
  }
}

onMounted(() => {
  fetchBanners()

  // 从路由查询参数获取搜索关键词
  if (route.query.search) {
    searchForm.search = route.query.search
  }

  fetchAccounts()

  // 监听顶部搜索事件
  window.addEventListener('header-search', handleHeaderSearch)

  // 监听路由变化
  router.afterEach((to) => {
    if (to.path === '/' && to.query.search) {
      searchForm.search = to.query.search
      handleSearch()
    }
  })
})

onUnmounted(() => {
  window.removeEventListener('header-search', handleHeaderSearch)
})
</script>

<style scoped>
.home-container {
  width: 100%;
  background-color: #f5f5f5;
  min-height: calc(100vh - 70px);
}

/* 轮播图区域（80%宽度，居中） */
.banner-section {
  width: 100%;
  padding: 30px 0;
  background: white;
}

.banner-container {
  width: 80%;
  max-width: 1400px;
  margin: 0 auto;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.banner-item {
  width: 100%;
  height: 100%;
  position: relative;
  cursor: pointer;
}

.banner-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.banner-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.7), transparent);
  padding: 30px;
  color: white;
}

.banner-text h3 {
  margin: 0 0 8px 0;
  font-size: 24px;
  font-weight: 600;
}

.banner-text p {
  margin: 0;
  font-size: 16px;
  opacity: 0.9;
}

.banner-placeholder {
  height: 300px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #ccc;
  background: #f5f5f5;
}

.banner-placeholder p {
  margin-top: 12px;
  font-size: 14px;
}

/* 账号列表区域（80%宽度，居中） */
.accounts-section {
  width: 100%;
  padding: 20px 0 40px;
}

.accounts-container {
  width: 80%;
  max-width: 1400px;
  margin: 0 auto;
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

/* 分类区域 */
.categories-section {
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e0e0e0;
}

.category-title {
  font-size: 14px;
  color: #666;
  margin-bottom: 12px;
  font-weight: 500;
}

.category-tags {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.category-tag {
  padding: 6px 16px;
  background: #f5f5f5;
  border: 1px solid #e0e0e0;
  border-radius: 16px;
  font-size: 13px;
  color: #666;
  cursor: pointer;
  transition: all 0.3s;
}

.category-tag:hover {
  background: #e8f4ff;
  border-color: #409eff;
  color: #409eff;
}

.category-tag.active {
  background: #409eff;
  border-color: #409eff;
  color: white;
}

.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e0e0e0;
  flex-wrap: wrap;
  gap: 16px;
}

.sort-buttons {
  display: flex;
  gap: 8px;
}

.filter-options {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.price-filter {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-left: 8px;
}

.filter-label {
  font-size: 14px;
  color: #666;
}

.empty-state {
  text-align: center;
  padding: 80px 20px;
}

.empty-illustration {
  margin-bottom: 20px;
}

.empty-text {
  font-size: 18px;
  color: #999;
  margin: 12px 0;
}

.empty-hint {
  font-size: 14px;
  color: #ccc;
}

.accounts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.account-card {
  background: white;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s;
}

.account-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.12);
  border-color: #ff6a00;
}

.account-image {
  width: 100%;
  height: 180px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.account-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-image {
  color: rgba(255, 255, 255, 0.6);
}

.account-status-badge {
  position: absolute;
  top: 8px;
  right: 8px;
}

.account-info {
  padding: 12px;
}

.account-title {
  font-size: 14px;
  font-weight: 500;
  color: #333;
  margin: 0 0 8px 0;
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  min-height: 40px;
}

.account-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #999;
  margin-bottom: 8px;
}

.meta-divider {
  color: #ddd;
}

.account-price-row {
  margin: 8px 0;
  display: flex;
  align-items: baseline;
  gap: 8px;
}

.price {
  font-size: 20px;
  font-weight: 700;
  color: #ff6a00;
}

.predicted-hint {
  font-size: 11px;
  color: #999;
}

.account-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #999;
  padding-top: 8px;
  border-top: 1px solid #f0f0f0;
}

.seller-name {
  color: #666;
}

.view-count {
  color: #999;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 30px;
}

@media (max-width: 1200px) {

  .banner-container,
  .accounts-container {
    width: 90%;
  }

  .accounts-grid {
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  }
}

@media (max-width: 768px) {

  .banner-container,
  .accounts-container {
    width: 95%;
  }

  .accounts-grid {
    grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
    gap: 12px;
  }

  .filter-bar {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
