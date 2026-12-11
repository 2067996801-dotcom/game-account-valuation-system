<template>
  <div class="user-settings">
    <el-card>
      <template #header>
        <h3>个人信息</h3>
      </template>

      <el-form :model="form" label-width="120px" style="max-width: 600px">
        <el-form-item label="用户名">
          <el-input v-model="form.username" disabled />
        </el-form-item>

        <el-form-item label="邮箱">
          <el-input v-model="form.email" />
        </el-form-item>

        <el-form-item label="手机号">
          <el-input v-model="form.phone" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="updateProfile" :loading="updating">
            保存
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-top: 20px">
      <template #header>
        <h3>修改密码</h3>
      </template>

      <el-form :model="passwordForm" :rules="passwordRules" ref="passwordFormRef" label-width="120px"
        style="max-width: 600px">
        <el-form-item label="旧密码" prop="old_password">
          <el-input v-model="passwordForm.old_password" type="password" show-password />
        </el-form-item>

        <el-form-item label="新密码" prop="new_password">
          <el-input v-model="passwordForm.new_password" type="password" show-password />
        </el-form-item>

        <el-form-item label="确认新密码" prop="confirm_password">
          <el-input v-model="passwordForm.confirm_password" type="password" show-password />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="changePassword" :loading="changing">
            修改密码
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ElMessage } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const passwordFormRef = ref(null)
const updating = ref(false)
const changing = ref(false)

const form = reactive({
  username: '',
  email: '',
  phone: ''
})

const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordForm.new_password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  old_password: [
    { required: true, message: '请输入旧密码', trigger: 'blur' }
  ],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const updateProfile = async () => {
  updating.value = true
  try {
    const result = await userStore.updateProfile({
      email: form.email,
      phone: form.phone
    })
    if (result.success) {
      ElMessage({
        message: '更新成功',
        type: 'success'
      })
    } else {
      ElMessage({
        message: result.error || '更新失败',
        type: 'error'
      })
    }
  } catch (error) {
    ElMessage({
      message: '更新失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    updating.value = false
  }
}

const changePassword = async () => {
  if (!passwordFormRef.value) return

  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      changing.value = true
      try {
        const result = await userStore.changePassword({
          old_password: passwordForm.old_password,
          new_password: passwordForm.new_password
        })
        if (result.success) {
          ElMessage({
            message: '密码修改成功',
            type: 'success'
          })
          passwordForm.old_password = ''
          passwordForm.new_password = ''
          passwordForm.confirm_password = ''
          passwordFormRef.value.resetFields()
        } else {
          ElMessage({
            message: result.error || '修改失败',
            type: 'error'
          })
        }
      } catch (error) {
        ElMessage({
          message: '修改失败：' + (error.message || '未知错误'),
          type: 'error'
        })
      } finally {
        changing.value = false
      }
    }
  })
}

onMounted(() => {
  if (userStore.user) {
    form.username = userStore.user.username
    form.email = userStore.user.email || ''
    form.phone = userStore.user.phone || ''
  }
})
</script>

<style scoped>
.user-settings {
  padding: 20px;
}

h3 {
  margin: 0;
  color: #333;
}
</style>
