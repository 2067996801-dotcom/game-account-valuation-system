<template>
  <div class="my-accounts">
    <div class="filter-bar">
      <el-select v-model="statusFilter" placeholder="筛选状态" clearable style="width: 150px" @change="handleStatusChange">
        <el-option label="全部" value="" />
        <el-option label="待审核" value="pending" />
        <el-option label="已通过" value="approved" />
        <el-option label="已拒绝" value="rejected" />
      </el-select>
      <el-button type="primary" @click="$router.push('/publish')">发布新账号</el-button>
    </div>

    <el-table :data="accounts" v-loading="loading" style="width: 100%">
      <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip />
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
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="viewDetail(row.id)">查看</el-button>
          <el-button size="small" type="primary" @click="editAccount(row)">
            编辑
          </el-button>
          <el-button size="small" type="danger" @click="deleteAccount(row.id)">
            删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination" v-if="total > 0">
      <el-pagination :current-page="currentPage" :page-size="pageSize" :total="total"
        layout="total, prev, pager, next" @current-change="fetchAccounts" />
    </div>
  </div>
</template>

<script setup>
import { ElMessage, ElMessageBox } from 'element-plus'
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { accountsAPI } from '../api'
import { formatDate, getStatusText, getStatusType } from '../utils/request'

const router = useRouter()

const accounts = ref([])
const loading = ref(false)
const statusFilter = ref('')
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

const fetchAccounts = async (page) => {
  loading.value = true
  try {
    // 如果传入了页码，更新 currentPage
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
    const response = await accountsAPI.getMyAccounts(params)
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

const viewDetail = (id) => {
  router.push(`/account/${id}`)
}

const editAccount = (account) => {
  // 跳转到发布页面，并传递账号ID用于编辑
  router.push({
    name: 'publish',
    query: { id: account.id }
  })
}

const handleStatusChange = () => {
  // 状态改变时重置到第一页
  currentPage.value = 1
  fetchAccounts()
}

const deleteAccount = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个账号吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await accountsAPI.deleteAccount(id)
    ElMessage({
      message: '删除成功',
      type: 'success'
    })
    fetchAccounts()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage({
        message: '删除失败：' + (error.message || '未知错误'),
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
.my-accounts {
  padding: 20px;
}

.filter-bar {
  display: flex;
  justify-content: space-between;
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>
