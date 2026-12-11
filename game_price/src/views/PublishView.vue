<template>
  <div class="publish-container" v-loading="loading">
    <el-card>
      <template #header>
        <h2>{{ isEditMode ? '编辑账号' : '发布账号' }}</h2>
      </template>

      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px" label-position="left">
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入账号标题（简短标题，如：贵族等级 V7 皮肤数量308  英雄数量 120 ）" clearable />
        </el-form-item>

        <el-form-item label="详细描述" prop="detail_description">
          <el-input v-model="form.detail_description" type="textarea" :rows="6"
            placeholder="请输入详细描述，包含账号所有信息（温馨提示：信息越详细 价格越准确哦~ ），例如：&#10;【贵族等级 V7 段位 永恒钻石 英雄数量 120 皮肤数量 308 荣耀典藏 1个 弑枪猎影 无双至尊 0个 传说皮肤 8个 炽阳神光,游龙清影,一念神魔,零号·赤焰,李逍遥,乞巧织情,无双飞将,逐花归海 星传说 0个】[***]tt营地号***-有二次-安卓qq-v7-贵族积分4.1w-308皮-1典藏：弑枪猎影-14传说" />
        </el-form-item>

        <el-form-item label="账号图片">
          <el-upload v-model:file-list="imageList" action="#" list-type="picture-card" :auto-upload="false"
            :on-preview="handlePictureCardPreview" :on-remove="handleRemove" :before-upload="beforeUpload" :limit="9"
            multiple>
            <el-icon>
              <Plus />
            </el-icon>
          </el-upload>
          <el-dialog v-model="dialogVisible" title="预览图片">
            <img w-full :src="dialogImageUrl" alt="Preview Image" />
          </el-dialog>
          <div class="form-tip">最多上传9张图片，支持jpg、png格式，单张不超过5MB</div>
        </el-form-item>

        <el-divider />

        <el-form-item label="段位">
          <el-select v-model="form.rank" placeholder="请选择段位" clearable style="width: 100%">
            <el-option v-for="rank in rankOptions" :key="rank" :label="rank" :value="rank" />
          </el-select>
        </el-form-item>

        <el-form-item label="贵族等级">
          <el-select v-model="form.vip_level" placeholder="请选择贵族等级" clearable style="width: 100%">
            <el-option v-for="vip in vipOptions" :key="vip" :label="vip" :value="vip" />
          </el-select>
        </el-form-item>

        <el-form-item label="皮肤数量">
          <el-input-number v-model="form.skin_count" :min="0" :precision="0" placeholder="请输入皮肤数量"
            style="width: 100%" />
        </el-form-item>

        <el-form-item label="英雄数量">
          <el-input-number v-model="form.hero_count" :min="0" :precision="0" placeholder="请输入英雄数量"
            style="width: 100%" />
        </el-form-item>

        <el-form-item label="二次实名">
          <el-select v-model="form.second_auth" placeholder="请选择" clearable style="width: 100%">
            <el-option label="可二次" value="可二次" />
            <el-option label="不可二次" value="不可二次" />
          </el-select>
        </el-form-item>

        <el-form-item label="防沉迷限制">
          <el-select v-model="form.anti_addiction" placeholder="请选择" clearable style="width: 100%">
            <el-option label="无防沉迷" value="无防沉迷" />
            <el-option label="有防沉迷" value="有防沉迷" />
          </el-select>
        </el-form-item>

        <el-form-item label="系统版本">
          <el-input v-model="form.system_version" placeholder="如：安卓版、iOS版" clearable />
        </el-form-item>

        <el-form-item label="账号类型">
          <el-select v-model="form.account_type" placeholder="请选择" clearable style="width: 100%">
            <el-option label="QQ" value="QQ" />
            <el-option label="微信" value="微信" />
          </el-select>
        </el-form-item>

        <el-form-item label="服务区">
          <el-input v-model="form.service_area" placeholder="如：全区" clearable />
        </el-form-item>

        <el-form-item label="服务器">
          <el-input v-model="form.server" placeholder="如：全服" clearable />
        </el-form-item>

        <el-divider />

        <el-form-item label="价格设置">
          <el-radio-group v-model="usePredictedPrice">
            <el-radio :label="false">手动输入价格</el-radio>
            <el-radio :label="true">使用模型预测价格</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="价格" prop="price" v-if="!usePredictedPrice">
          <el-input-number v-model="form.price" :min="0" :precision="2" placeholder="请输入价格" style="width: 100%" />
        </el-form-item>

        <el-form-item label="预测价格" v-if="usePredictedPrice && predictedPrice">
          <div class="predicted-price-display">
            <span class="price-value">¥{{ predictedPrice.toFixed(2) }}</span>
            <el-button size="small" @click="predictPrice" :loading="predicting">重新预测</el-button>
          </div>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="predictPrice" :loading="predicting" v-if="!usePredictedPrice">
            预测价格（参考）
          </el-button>
          <span v-if="predictedPrice && !usePredictedPrice" class="predicted-price-hint">
            模型预测价格：¥{{ predictedPrice.toFixed(2) }}
          </span>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="handleSubmit" size="large">
            {{ isEditMode ? '更新账号' : '发布账号' }}
          </el-button>
          <el-button @click="handleReset" size="large">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { accountsAPI, adminAPI } from '../api'
import { useUserStore } from '../stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const formRef = ref(null)
const submitting = ref(false)
const predicting = ref(false)
const usePredictedPrice = ref(false)
const predictedPrice = ref(null)
const imageList = ref([])
const dialogVisible = ref(false)
const dialogImageUrl = ref('')
const isEditMode = ref(false)
const accountId = ref(null)
const loading = ref(false)
const isAdminEdit = ref(false) // 是否为管理员编辑模式

const form = reactive({
  title: '',
  detail_description: '',
  description: '',
  price: null,
  rank: '',
  vip_level: '',
  skin_count: null,
  hero_count: null,
  second_auth: '',
  anti_addiction: '',
  system_version: '',
  account_type: '',
  service_area: '',
  server: ''
})

const rankOptions = [
  '倔强青铜', '秩序白银', '荣耀黄金', '尊贵铂金',
  '永恒钻石', '至尊星耀', '最强王者', '无双王者',
  '荣耀王者', '非凡王者', '至圣王者', '传奇王者'
]

const vipOptions = ['V0', 'V1', 'V2', 'V3', 'V4', 'V5', 'V6', 'V7', 'V8', 'V9', 'V10']

const rules = {
  title: [
    { required: true, message: '请输入标题', trigger: 'blur' }
  ],
  detail_description: [
    { required: true, message: '请输入详细描述', trigger: 'blur' }
  ],
  price: [
    {
      required: true, message: '请输入价格', trigger: 'blur', validator: (rule, value, callback) => {
        if (!usePredictedPrice.value && (!value || value <= 0)) {
          callback(new Error('请输入有效的价格'))
        } else {
          callback()
        }
      }
    }
  ]
}

// 图片上传相关
const beforeUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt5M = file.size / 1024 / 1024 < 5

  if (!isImage) {
    ElMessage({
      message: '只能上传图片文件！',
      type: 'error'
    })
    return false
  }
  if (!isLt5M) {
    ElMessage({
      message: '图片大小不能超过 5MB！',
      type: 'error'
    })
    return false
  }
  return true
}

const handleRemove = (file, fileList) => {
  imageList.value = fileList
}

const handlePictureCardPreview = (file) => {
  dialogImageUrl.value = file.url || URL.createObjectURL(file.raw)
  dialogVisible.value = true
}

// 上传图片到服务器
const uploadImages = async () => {
  const uploadedUrls = []
  const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api'

  for (const fileItem of imageList.value) {
    if (fileItem.raw) {
      const formData = new FormData()
      formData.append('file', fileItem.raw)

      try {
        const token = localStorage.getItem('token')
        const response = await fetch(`${API_BASE_URL}/upload/image`, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`
          },
          body: formData
        })

        if (response.ok) {
          const data = await response.json()
          // 拼接完整URL
          const fullUrl = data.url.startsWith('http') ? data.url : `${API_BASE_URL.replace('/api', '')}${data.url}`
          uploadedUrls.push(fullUrl)
        } else {
          const errorData = await response.json()
          throw new Error(errorData.error || '上传失败')
        }
      } catch (error) {
        ElMessage({
          message: `图片 ${fileItem.name} 上传失败：${error.message}`,
          type: 'error'
        })
        throw error
      }
    } else if (fileItem.url) {
      // 如果已经有URL（编辑时保留的图片）
      uploadedUrls.push(fileItem.url)
    }
  }
  return uploadedUrls
}

const predictPrice = async () => {
  if (!form.title || !form.detail_description) {
    ElMessage({
      message: '请先输入标题和详细描述',
      type: 'warning'
    })
    return
  }

  // 拼接完整标题用于预测
  const fullTitle = `${form.title} ${form.detail_description}`

  predicting.value = true
  try {
    const response = await accountsAPI.predictPrice({
      title: fullTitle,
      rank: form.rank,
      second_auth: form.second_auth,
      vip_level: form.vip_level,
      skin_count: form.skin_count,
      anti_addiction: form.anti_addiction
    })
    predictedPrice.value = response.predicted_price
    if (usePredictedPrice.value) {
      form.price = predictedPrice.value
    }
    ElMessage({
      message: '价格预测成功',
      type: 'success'
    })
  } catch (error) {
    ElMessage({
      message: '价格预测失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    predicting.value = false
  }
}

// 加载账号数据（编辑模式）
const loadAccount = async (id) => {
  loading.value = true
  try {
    const response = await accountsAPI.getAccount(id)
    const account = response.account
    
    // 分离标题和详细描述
    // 如果title包含description，尝试分离
    const fullTitle = account.title || ''
    const description = account.description || ''
    
    // 如果description存在且不为空，使用description作为详细描述
    // 否则使用title作为详细描述
    if (description && description.trim()) {
      form.detail_description = description
      // 如果title包含description的内容，尝试提取简短标题
      if (fullTitle.includes(description.substring(0, Math.min(50, description.length)))) {
        // 尝试从title开头提取简短标题（前100个字符）
        const shortTitle = fullTitle.substring(0, 100).trim()
        form.title = shortTitle
      } else {
        // 如果title不包含description，使用title的前100个字符作为标题
        form.title = fullTitle.substring(0, 100).trim()
      }
    } else {
      // 如果没有description，将title作为详细描述，提取前100个字符作为标题
      form.detail_description = fullTitle
      form.title = fullTitle.substring(0, 100).trim()
    }
    
    form.price = account.price
    form.rank = account.rank || ''
    form.vip_level = account.vip_level || ''
    form.skin_count = account.skin_count
    form.hero_count = account.hero_count
    form.second_auth = account.second_auth || ''
    form.anti_addiction = account.anti_addiction || ''
    form.system_version = account.system_version || ''
    form.account_type = account.account_type || ''
    form.service_area = account.service_area || ''
    form.server = account.server || ''
    
    usePredictedPrice.value = account.use_predicted_price || false
    predictedPrice.value = account.predicted_price
    
    // 加载图片
    if (account.images && account.images.length > 0) {
      imageList.value = account.images.map(url => ({
        url: url,
        name: url.split('/').pop()
      }))
    }
  } catch (error) {
    ElMessage({
      message: '加载账号信息失败：' + (error.message || '未知错误'),
      type: 'error'
    })
    router.push('/profile')
  } finally {
    loading.value = false
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (valid) {
      if (usePredictedPrice.value && !predictedPrice.value) {
        ElMessage({
          message: '请先预测价格',
          type: 'warning'
        })
        await predictPrice()
        if (!predictedPrice.value) return
      }

      submitting.value = true
      try {
        // 上传图片（只上传新添加的图片）
        let imageUrls = []
        if (imageList.value.length > 0) {
          imageUrls = await uploadImages()
        }

        // 拼接完整标题
        const fullTitle = `${form.title} ${form.detail_description}`

        const data = {
          title: fullTitle,  // 使用拼接后的完整标题
          description: form.detail_description,  // 详细描述作为description
          detail_description: form.detail_description,  // 保留原始详细描述
          price: usePredictedPrice.value ? predictedPrice.value : form.price,
          use_predicted_price: usePredictedPrice.value,
          rank: form.rank,
          second_auth: form.second_auth,
          vip_level: form.vip_level,
          skin_count: form.skin_count,
          hero_count: form.hero_count,
          anti_addiction: form.anti_addiction,
          system_version: form.system_version,
          account_type: form.account_type,
          service_area: form.service_area,
          server: form.server,
          images: imageUrls
        }

        if (isEditMode.value && accountId.value) {
          // 更新账号
          if (isAdminEdit.value && userStore.isAdmin) {
            // 管理员编辑，使用管理员API，修改后不用审核
            await adminAPI.updateAccount(accountId.value, data)
            ElMessage({
              message: '账号更新成功',
              type: 'success'
            })
            router.push('/admin/accounts')
          } else {
            // 普通用户编辑，需要重新审核
            await accountsAPI.updateAccount(accountId.value, data)
            ElMessage({
              message: '账号更新成功，等待重新审核',
              type: 'success'
            })
            router.push('/profile')
          }
        } else {
          // 创建账号
          await accountsAPI.createAccount(data)
          ElMessage({
            message: '账号发布成功，等待审核',
            type: 'success'
          })
        }
        router.push('/profile')
      } catch (error) {
        ElMessage({
          message: (isEditMode.value ? '更新失败' : '发布失败') + '：' + (error.message || '未知错误'),
          type: 'error'
        })
      } finally {
        submitting.value = false
      }
    }
  })
}

const handleReset = () => {
  formRef.value?.resetFields()
  predictedPrice.value = null
  usePredictedPrice.value = false
  imageList.value = []
  // 如果是编辑模式，重新加载数据
  if (isEditMode.value && accountId.value) {
    loadAccount(accountId.value)
  }
}

// 初始化
onMounted(() => {
  const id = route.query.id
  const admin = route.query.admin
  if (id) {
    isEditMode.value = true
    accountId.value = parseInt(id)
    isAdminEdit.value = admin === 'true' || admin === true
    loadAccount(accountId.value)
  }
})
</script>

<style scoped>
.publish-container {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px 40px;
}

.form-tip {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.predicted-price-display {
  display: flex;
  align-items: center;
  gap: 12px;
}

.price-value {
  font-size: 24px;
  font-weight: 600;
  color: #f56c6c;
}

.predicted-price-hint {
  margin-left: 12px;
  color: #409eff;
  font-size: 14px;
}
</style>
