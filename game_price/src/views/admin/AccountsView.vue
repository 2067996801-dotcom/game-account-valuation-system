<template>
  <div class="accounts-view">
    <div class="filter-bar">
      <el-input v-model="searchKeyword" placeholder="搜索账号标题" clearable style="width: 300px; margin-right: 12px"
        @keyup.enter="handleSearch" @clear="handleSearch">
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
      <el-select v-model="statusFilter" placeholder="筛选状态" clearable style="width: 150px; margin-right: 12px"
        @change="handleStatusChange">
        <el-option label="全部" value="" />
        <el-option label="待审核" value="pending" />
        <el-option label="已通过" value="approved" />
        <el-option label="已拒绝" value="rejected" />
        <el-option label="已下架" value="sold" />
      </el-select>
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
          <el-tag :type="getStatusType(row.status)">
            {{ getStatusText(row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="view_count" label="浏览次数" width="100" />
      <el-table-column prop="created_at" label="发布时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="300" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="viewDetail(row.id)">查看</el-button>
          <el-button size="small" type="primary" @click="editAccount(row)">编辑</el-button>
          <el-button v-if="row.status === 'approved'" size="small" type="warning" @click="toggleStatus(row, 'sold')">
            下架
          </el-button>
          <el-button v-if="row.status === 'sold'" size="small" type="success" @click="toggleStatus(row, 'approved')">
            上架
          </el-button>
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
import { formatDate, getStatusText, getStatusType } from '../../utils/request'

const router = useRouter()

const accounts = ref([])
const loading = ref(false)
const statusFilter = ref('')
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
    if (statusFilter.value) {
      params.status = statusFilter.value
    }
    if (searchKeyword.value) {
      params.search = searchKeyword.value
    }

    const response = await adminAPI.getAllAccounts(params)
    accounts.value = response.accounts || []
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

const handleStatusChange = () => {
  currentPage.value = 1
  fetchAccounts()
}

const handlePageChange = (page) => {
  fetchAccounts(page)
}

const viewDetail = (id) => {
  router.push(`/account/${id}`)
}

const editAccount = (account) => {
  router.push({
    name: 'publish',
    query: { id: account.id, admin: true }
  })
}

const toggleStatus = async (account, newStatus) => {
  try {
    const action = newStatus === 'sold' ? '下架' : '上架'
    await ElMessageBox.confirm(
      `确定要${action}该账号吗？`,
      '确认操作',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await adminAPI.toggleAccountStatus(account.id, newStatus)
    ElMessage({
      message: `${action}成功`,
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
.accounts-view {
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
