<template>
  <div class="profile-container">
    <el-row :gutter="20">
      <el-col :span="6">
        <!-- 个人信息卡片 -->
        <el-card class="user-card">
          <div class="user-info">
            <el-avatar :size="80" :src="userStore.user?.avatar">
              {{ userStore.username.charAt(0).toUpperCase() }}
            </el-avatar>
            <h3>{{ userStore.username }}</h3>
            <p class="user-email">{{ userStore.user?.email }}</p>
            <el-tag :type="userStore.isAdmin ? 'danger' : 'primary'">
              {{ userStore.isAdmin ? '管理员' : '普通用户' }}
            </el-tag>
          </div>
        </el-card>

        <!-- 统计信息 -->
        <el-card class="stats-card">
          <div class="stat-item">
            <div class="stat-value">{{ dashboardData.my_accounts || 0 }}</div>
            <div class="stat-label">我的账号</div>
          </div>
          <el-divider />
          <div class="stat-item">
            <div class="stat-value">{{ dashboardData.my_pending || 0 }}</div>
            <div class="stat-label">待审核</div>
          </div>
          <el-divider />
          <div class="stat-item">
            <div class="stat-value">{{ dashboardData.my_approved || 0 }}</div>
            <div class="stat-label">已通过</div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="18">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="我的账号" name="accounts">
            <my-accounts />
          </el-tab-pane>
          <el-tab-pane label="数据统计" name="analytics">
            <my-analytics />
          </el-tab-pane>
          <el-tab-pane label="个人设置" name="settings">
            <user-settings />
          </el-tab-pane>
        </el-tabs>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ElMessage } from 'element-plus'
import { onMounted, ref } from 'vue'
import { analyticsAPI } from '../api'
import MyAccounts from '../components/MyAccounts.vue'
import MyAnalytics from '../components/MyAnalytics.vue'
import UserSettings from '../components/UserSettings.vue'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const activeTab = ref('accounts')
const dashboardData = ref({})

const fetchDashboard = async () => {
  try {
    const response = await analyticsAPI.getDashboard()
    dashboardData.value = response
  } catch (error) {
    ElMessage({
      message: '获取仪表盘数据失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  }
}

onMounted(() => {
  fetchDashboard()
})
</script>

<style scoped>
.profile-container {
  width: 100%;
  padding: 20px 40px;
}

.user-card {
  margin-bottom: 20px;
}

.user-info {
  text-align: center;
  padding: 20px 0;
}

.user-info h3 {
  margin: 16px 0 8px 0;
  color: #333;
}

.user-email {
  margin: 8px 0 16px 0;
  color: #999;
  font-size: 14px;
}

.stats-card {
  text-align: center;
}

.stat-item {
  padding: 16px 0;
}

.stat-value {
  font-size: 32px;
  font-weight: 600;
  color: #409eff;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  color: #666;
}
</style>
