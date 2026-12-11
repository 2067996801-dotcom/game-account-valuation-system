<template>
  <div class="sold-accounts-view">
    <div class="filter-bar">
      <el-input v-model="searchKeyword" placeholder="搜索账号标题" clearable style="width: 300px; margin-right: 12px"
        @keyup.enter="handleSearch" @clear="handleSearch">
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
      <el-button type="primary" @click="handleSearch">搜索</el-button>
    </div>

    <el-table :data="accounts" v-loading="loading" style="width: 100%">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip />
      <el-table-column prop="seller.username" label="发布者" width="120" />
      <el-table-column prop="price" label="价格" width="120">
        <template #default="{ row }">
          ¥{{ row.price.toFixed(2) }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag type="info">已购买</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="view_count" label="浏览次数" width="100" />
      <el-table-column prop="created_at" label="发布时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column prop="updated_at" label="购买时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.updated_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="viewDetail(row.id)">查看</el-button>
          <el-button size="small" type="success" @click="toggleStatus(row, 'approved')">重新上架</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination" v-if="total > 0">
      <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize" :total="total"
        layout="total, prev, pager, next" @current-change="handlePageChange" />
    </div>
  </div>
</template>

<script setup>
import { Search } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { adminAPI } from '../../api'
import { formatDate } from '../../utils/request'

const router = useRouter()

const accounts = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)

const fetchAccounts = async (page) => {
  loading.value = true
  try {
    if (page !== undefined) {
      currentPage.value = page
    }

    const params = {
      page: currentPage.value,
      per_page: pageSize.value
    }
    if (searchKeyword.value) {
      params.search = searchKeyword.value
    }

    const response = await adminAPI.getSoldAccounts(params)
    accounts.value = response.accounts || []
    total.value = response.total || 0
  } catch (error) {
    ElMessage({
      message: '获取已购买账号列表失败：' + (error.message || '未知错误'),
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

const handlePageChange = (page) => {
  fetchAccounts(page)
}

const viewDetail = (id) => {
  router.push(`/account/${id}`)
}

const toggleStatus = async (account, newStatus) => {
  try {
    await ElMessageBox.confirm(
      '确定要重新上架该账号吗？',
      '确认操作',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await adminAPI.toggleAccountStatus(account.id, newStatus)
    ElMessage({
      message: '重新上架成功',
      type: 'success'
    })
    fetchAccounts()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage({
        message: '操作失败：' + (error.message || '未知错误'),
        type: 'error'
      })
    }
  }
}

onMounted(() => {
  fetchAccounts()
})
</script>

<style scoped>
.sold-accounts-view {
  padding: 20px;
}

.filter-bar {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>
