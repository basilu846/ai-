<template>
  <el-dialog
    v-model="visible"
    title="安全验证"
    width="400px"
    :close-on-click-modal="false"
  >
    <div class="verify-content">
      <p class="verify-tip">为保障您的账号安全，请完成验证码验证</p>
      <el-form :model="formData" label-width="80px">
        <el-form-item label="验证方式">
          <el-radio-group v-model="verifyType">
            <el-radio label="email">邮箱验证</el-radio>
            <el-radio label="phone">手机验证</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="接收邮箱" v-if="verifyType === 'email'">
          <el-input v-model="formData.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="接收手机" v-else>
          <el-input v-model="formData.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="验证码">
          <el-input v-model="formData.code" placeholder="请输入验证码" maxlength="6" style="width: 60%" />
          <el-button @click="sendCode" :disabled="countdown > 0" style="margin-left: 10px">
            {{ countdown > 0 ? `${countdown}s` : '发送验证码' }}
          </el-button>
        </el-form-item>
      </el-form>
    </div>
    <template #footer>
      <el-button @click="handleCancel">取消</el-button>
      <el-button type="primary" @click="handleVerify" :loading="loading">确认</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { sendVerificationCode, verifyCode } from '@/api/verification'
import { useUserStore } from '@/stores/user'

const props = defineProps<{
  modelValue: boolean
  action: string
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
  (e: 'success'): void
}>()

const userStore = useUserStore()
const visible = ref(false)
const loading = ref(false)
const countdown = ref(0)
const verifyType = ref('email')
const formData = ref({
  email: '',
  phone: '',
  code: ''
})

watch(() => props.modelValue, (val) => {
  visible.value = val
  if (val) {
    // 初始化邮箱/手机
    formData.value.email = userStore.userInfo?.email || ''
    formData.value.phone = userStore.userInfo?.phone || ''
  }
})

watch(visible, (val) => {
  emit('update:modelValue', val)
})

async function sendCode() {
  if (!formData.value.email && !formData.value.phone) {
    ElMessage.warning('请输入邮箱或手机号')
    return
  }

  try {
    await sendVerificationCode({
      action: props.action,
      email: verifyType.value === 'email' ? formData.value.email : undefined,
      phone: verifyType.value === 'phone' ? formData.value.phone : undefined
    })
    ElMessage.success('验证码已发送')
    // 开始倒计时
    countdown.value = 60
    const timer = setInterval(() => {
      countdown.value--
      if (countdown.value <= 0) {
        clearInterval(timer)
      }
    }, 1000)
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '发送失败')
  }
}

async function handleVerify() {
  if (!formData.value.code) {
    ElMessage.warning('请输入验证码')
    return
  }

  loading.value = true
  try {
    await verifyCode({
      user_id: userStore.userInfo?.id || 0,
      code: formData.value.code,
      action: props.action
    })
    ElMessage.success('验证成功')
    emit('success')
    handleCancel()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '验证失败')
  } finally {
    loading.value = false
  }
}

function handleCancel() {
  visible.value = false
  formData.value.code = ''
}
</script>

<style scoped lang="scss">
.verify-content {
  .verify-tip {
    color: #909399;
    margin-bottom: 20px;
    text-align: center;
  }
}
</style>