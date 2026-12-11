<template>
  <div class="audit-view">
    <el-table :data="accounts" v-loading="loading" style="width: 100%">
      <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip />
      <el-table-column prop="seller.username" label="发布者" width="120" />
      <el-table-column prop="price" label="价格" width="120">
        <template #default="{ row }">
          ¥{{ row.price.toFixed(2) }}
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="发布时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="300" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="viewDetail(row)">查看详情</el-button>
          <el-button size="small" type="success" @click="approveAccount(row.id)">
            通过
          </el-button>
          <el-button size="small" type="danger" @click="rejectAccount(row.id)">
            拒绝
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination" v-if="total > 0">
      <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize" :total="total"
        layout="total, prev, pager, next" @current-change="fetchAccounts" />
    </div>

    <!-- 审核对话框 -->
    <el-dialog v-model="auditDialogVisible" :title="auditAction === 'approve' ? '审核通过' : '审核拒绝'" width="500px">
      <el-form :model="auditForm" label-width="100px">
        <el-form-item label="备注">
          <el-input v-model="auditForm.comment" type="textarea" :rows="4"
            :placeholder="auditAction === 'approve' ? '请输入备注（可选）' : '请输入拒绝原因（必填）'" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="auditDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleAudit" :loading="auditing">
          确定
        </el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailDialogVisible" title="账号详情" width="800px">
      <account-detail-view v-if="selectedAccount" :account="selectedAccount" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ElMessage } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'
import { adminAPI } from '../../api'
import AccountDetailView from '../../components/AccountDetailView.vue'
import { formatDate } from '../../utils/request'

const accounts = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const auditDialogVisible = ref(false)
const detailDialogVisible = ref(false)
const auditing = ref(false)
const auditAction = ref('')
const selectedAccountId = ref(null)
const selectedAccount = ref(null)

const auditForm = reactive({
  comment: ''
})

const fetchAccounts = async () => {
  loading.value = true
  try {
    const response = await adminAPI.getPendingAccounts({
      page: currentPage.value,
      per_page: pageSize.value
    })
    accounts.value = response.accounts || []
    total.value = response.total || 0
  } catch (error) {
    ElMessage({
      message: '获取待审核账号失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    loading.value = false
  }
}

const viewDetail = async (account) => {
  selectedAccount.value = account
  detailDialogVisible.value = true
}

const approveAccount = (id) => {
  selectedAccountId.value = id
  auditAction.value = 'approve'
  auditForm.comment = ''
  auditDialogVisible.value = true
}

const rejectAccount = (id) => {
  selectedAccountId.value = id
  auditAction.value = 'reject'
  auditForm.comment = ''
  auditDialogVisible.value = true
}

const handleAudit = async () => {
  if (auditAction.value === 'reject' && !auditForm.comment.trim()) {
    ElMessage({
      message: '请输入拒绝原因',
      type: 'warning'
    })
    return
  }

  auditing.value = true
  try {
    if (auditAction.value === 'approve') {
      await adminAPI.approveAccount(selectedAccountId.value, {
        comment: auditForm.comment
      })
      ElMessage({
        message: '审核通过',
        type: 'success'
      })
    } else {
      await adminAPI.rejectAccount(selectedAccountId.value, {
        comment: auditForm.comment
      })
      ElMessage({
        message: '已拒绝',
        type: 'success'
      })
    }
    auditDialogVisible.value = false
    fetchAccounts()
  } catch (error) {
    ElMessage({
      message: '操作失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    auditing.value = false
  }
}

onMounted(() => {
  fetchAccounts()
})
</script>

<style scoped>
.audit-view {
  padding: 20px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>
