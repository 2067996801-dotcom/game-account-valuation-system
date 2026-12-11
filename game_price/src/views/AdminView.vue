<template>
  <div class="admin-container">
    <el-card>
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane label="审核管理" name="audit">
          <router-view />
        </el-tab-pane>
        <el-tab-pane label="账号管理" name="accounts">
          <router-view />
        </el-tab-pane>
        <el-tab-pane label="已购买账号" name="sold">
          <router-view />
        </el-tab-pane>
        <el-tab-pane label="数据分析" name="analytics">
          <router-view />
        </el-tab-pane>
        <el-tab-pane label="用户管理" name="users">
          <router-view />
        </el-tab-pane>
        <el-tab-pane label="轮播图管理" name="banners">
          <router-view />
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const router = useRouter()
const route = useRoute()
const activeTab = ref(route.name === 'admin' ? 'audit' : route.name.replace('admin-', ''))

const handleTabChange = (tab) => {
  router.push(`/admin/${tab}`)
}

watch(() => route.name, (newName) => {
  if (newName && newName.startsWith('admin-')) {
    activeTab.value = newName.replace('admin-', '')
  }
})
</script>

<style scoped>
.admin-container {
  width: 100%;
  padding: 20px 40px;
}
</style>
