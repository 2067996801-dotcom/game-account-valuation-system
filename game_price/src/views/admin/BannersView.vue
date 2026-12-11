<template>
  <div class="banners-view">
    <div class="header-actions">
      <el-button type="primary" @click="showCreateDialog">
        <el-icon>
          <Plus />
        </el-icon>
        添加轮播图
      </el-button>
    </div>

    <el-table :data="banners" v-loading="loading" style="width: 100%">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column label="图片" width="200">
        <template #default="{ row }">
          <el-image :src="row.image_url" :preview-src-list="[row.image_url]" fit="cover"
            style="width: 150px; height: 80px; border-radius: 4px;" />
        </template>
      </el-table-column>
      <el-table-column prop="title" label="标题" min-width="150" />
      <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
      <el-table-column prop="link_url" label="跳转链接" min-width="150" show-overflow-tooltip />
      <el-table-column prop="sort_order" label="排序" width="100" />
      <el-table-column prop="is_active" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'danger'">
            {{ row.is_active ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="editBanner(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteBanner(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 创建/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑轮播图' : '添加轮播图'" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="轮播图图片" prop="image_url">
          <div class="upload-row">
            <el-upload :file-list="bannerImageList" @update:file-list="updateBannerFileList" action="#"
              :auto-upload="false" list-type="picture-card" :limit="1" :before-upload="beforeBannerUpload"
              :on-change="handleBannerChange" :on-remove="handleBannerRemove" :on-preview="handleBannerPreview">
              <el-icon>
                <Plus />
              </el-icon>
            </el-upload>
            <div class="upload-hints">
              <div class="form-tip">选择图片后会自动上传并填充地址（最多1张，≤5MB）</div>
              <el-input v-model="form.image_url" placeholder="图片地址（自动填充，也可手动粘贴）" clearable />
            </div>
          </div>
        </el-form-item>

        <el-form-item label="标题">
          <el-input v-model="form.title" placeholder="请输入标题（可选）" clearable />
        </el-form-item>

        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入描述（可选）" clearable />
        </el-form-item>

        <el-form-item label="跳转链接">
          <el-input v-model="form.link_url" placeholder="点击轮播图跳转的链接（可选）" clearable />
          <div class="form-tip">可以是外部链接（http://）或内部路由（如：/account/123）</div>
        </el-form-item>

        <el-form-item label="排序">
          <el-input-number v-model="form.sort_order" :min="0" :precision="0" placeholder="数字越小越靠前"
            style="width: 200px" />
        </el-form-item>

        <el-form-item label="状态">
          <el-switch v-model="form.is_active" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          确定
        </el-button>
      </template>
    </el-dialog>

    <!-- 预览图片 -->
    <el-dialog v-model="previewDialogVisible" title="预览图片" width="720px">
      <img class="preview-img" :src="previewImageUrl" alt="banner preview" />
    </el-dialog>
  </div>
</template>

<script setup>
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'
import { bannersAPI } from '../../api'

const banners = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const formRef = ref(null)
const currentBannerId = ref(null)
const bannerImageList = ref([])
const previewDialogVisible = ref(false)
const previewImageUrl = ref('')

const form = reactive({
  image_url: '',
  title: '',
  description: '',
  link_url: '',
  sort_order: 0,
  is_active: true
})

const rules = {
  image_url: [
    { required: true, message: '请上传轮播图图片', trigger: 'blur' }
  ]
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api'
const API_ORIGIN = API_BASE_URL.replace(/\/api\/?$/, '')

const updateBannerFileList = (list) => {
  bannerImageList.value = list
}

const beforeBannerUpload = (file) => {
  const isImage = file.type?.startsWith('image/')
  const isLt5M = file.size / 1024 / 1024 < 5
  if (!isImage) {
    ElMessage({ message: '只能上传图片文件', type: 'error' })
    return false
  }
  if (!isLt5M) {
    ElMessage({ message: '图片大小不能超过 5MB', type: 'error' })
    return false
  }
  return true
}

const uploadBannerImage = async (rawFile) => {
  const token = localStorage.getItem('token')
  const formData = new FormData()
  formData.append('file', rawFile)

  const res = await fetch(`${API_BASE_URL}/upload/image`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` },
    body: formData
  })

  const data = await res.json()
  if (!res.ok) throw new Error(data?.error || '上传失败')

  // 后端返回 /uploads/images/xxx，转成可直接访问的完整URL
  const url = data.url?.startsWith('http') ? data.url : `${API_ORIGIN}${data.url}`
  return url
}

const handleBannerChange = async (file, fileList) => {
  // Element Plus 会先把 fileList 推进来；我们只取最新那张上传
  bannerImageList.value = fileList.slice(-1)
  const latest = bannerImageList.value[0]
  if (!latest?.raw) return

  try {
    submitting.value = true
    const url = await uploadBannerImage(latest.raw)
    form.image_url = url
    // 让列表里也显示可预览的 url
    bannerImageList.value = [{ ...latest, url }]
    ElMessage({ message: '图片上传成功', type: 'success' })
  } catch (e) {
    form.image_url = ''
    bannerImageList.value = []
    ElMessage({ message: `图片上传失败：${e.message || '未知错误'}`, type: 'error' })
  } finally {
    submitting.value = false
  }
}

const handleBannerRemove = () => {
  bannerImageList.value = []
  form.image_url = ''
}

const handleBannerPreview = (file) => {
  previewImageUrl.value = file.url || ''
  previewDialogVisible.value = true
}

const fetchBanners = async () => {
  loading.value = true
  try {
    const response = await bannersAPI.getAllBanners()
    banners.value = response.banners || []
  } catch (error) {
    ElMessage({
      message: '获取轮播图列表失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    loading.value = false
  }
}

const showCreateDialog = () => {
  isEdit.value = false
  currentBannerId.value = null
  form.image_url = ''
  form.title = ''
  form.description = ''
  form.link_url = ''
  form.sort_order = 0
  form.is_active = true
  bannerImageList.value = []
  dialogVisible.value = true
}

const editBanner = (banner) => {
  isEdit.value = true
  currentBannerId.value = banner.id
  form.image_url = banner.image_url
  form.title = banner.title || ''
  form.description = banner.description || ''
  form.link_url = banner.link_url || ''
  form.sort_order = banner.sort_order || 0
  form.is_active = banner.is_active
  bannerImageList.value = banner.image_url ? [{ name: 'banner', url: banner.image_url }] : []
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        if (isEdit.value) {
          await bannersAPI.updateBanner(currentBannerId.value, form)
          ElMessage({
            message: '更新成功',
            type: 'success'
          })
        } else {
          await bannersAPI.createBanner(form)
          ElMessage({
            message: '创建成功',
            type: 'success'
          })
        }
        dialogVisible.value = false
        fetchBanners()
      } catch (error) {
        ElMessage({
          message: '操作失败：' + (error.message || '未知错误'),
          type: 'error'
        })
      } finally {
        submitting.value = false
      }
    }
  })
}

const deleteBanner = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个轮播图吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await bannersAPI.deleteBanner(id)
    ElMessage({
      message: '删除成功',
      type: 'success'
    })
    fetchBanners()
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
  fetchBanners()
})
</script>

<style scoped>
.banners-view {
  padding: 20px;
}

.header-actions {
  margin-bottom: 20px;
}

.form-tip {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.upload-row {
  display: flex;
  gap: 16px;
  align-items: flex-start;
  width: 100%;
}

.upload-hints {
  flex: 1;
  min-width: 0;
}

.preview-img {
  width: 100%;
  display: block;
  border-radius: 8px;
}
</style>
