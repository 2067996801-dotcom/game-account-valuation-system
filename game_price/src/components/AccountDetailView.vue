<template>
  <div class="account-detail">
    <el-descriptions :column="2" border>
      <el-descriptions-item label="标题">{{ account.title }}</el-descriptions-item>
      <el-descriptions-item label="价格">¥{{ account.price.toFixed(2) }}</el-descriptions-item>
      <el-descriptions-item label="段位">{{ account.rank || '未知' }}</el-descriptions-item>
      <el-descriptions-item label="贵族等级">{{ account.vip_level || '未知' }}</el-descriptions-item>
      <el-descriptions-item label="皮肤数量">{{ account.skin_count || 0 }}个</el-descriptions-item>
      <el-descriptions-item label="英雄数量">{{ account.hero_count || 0 }}个</el-descriptions-item>
      <el-descriptions-item label="二次实名">{{ account.second_auth || '未知' }}</el-descriptions-item>
      <el-descriptions-item label="防沉迷">{{ account.anti_addiction || '未知' }}</el-descriptions-item>
      <el-descriptions-item label="系统版本">{{ account.system_version || '未知' }}</el-descriptions-item>
      <el-descriptions-item label="账号类型">{{ account.account_type || '未知' }}</el-descriptions-item>
    </el-descriptions>

    <div v-if="account.description" class="description">
      <h4>详细描述</h4>
      <p>{{ account.description }}</p>
    </div>
  </div>
</template>

<script setup>
defineProps({
  account: {
    type: Object,
    required: true
  }
})
</script>

<style scoped>
.account-detail {
  padding: 20px 0;
}

.description {
  margin-top: 20px;
  padding: 16px;
  background-color: #f9f9f9;
  border-radius: 4px;
}

.description h4 {
  margin-top: 0;
  margin-bottom: 12px;
}

.description p {
  margin: 0;
  line-height: 1.6;
  color: #666;
}
</style>
