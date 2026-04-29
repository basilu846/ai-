<template>
  <div class="modify-password-container">
    <!-- 装饰背景 -->
    <div class="bg-decoration">
      <div class="blob blob-1"></div>
      <div class="blob blob-2"></div>
      <div class="blob blob-3"></div>
    </div>

    <div class="modify-password-box">
      <div class="header">
        <div class="icon-wrapper"><el-icon :size="32"><Lock /></el-icon></div>
        <h2>首次登录 - 修改密码</h2>
        <p>为保障账号安全，请修改初始密码</p>
      </div>

      <el-form ref="formRef" :model="form" :rules="rules" class="password-form" @submit.prevent="handleSubmit">
        <el-form-item prop="oldPassword">
          <el-input v-model="form.oldPassword" type="password" placeholder="请输入旧密码" size="large" :prefix-icon="Lock" show-password />
        </el-form-item>
        <el-form-item prop="newPassword">
          <el-input v-model="form.newPassword" type="password" placeholder="请输入新密码（至少6位）" size="large" :prefix-icon="Lock" show-password />
        </el-form-item>
        <el-form-item prop="confirmPassword">
          <el-input v-model="form.confirmPassword" type="password" placeholder="请再次输入新密码" size="large" :prefix-icon="Lock" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="large" :loading="loading" class="submit-btn" @click="handleSubmit">确认修改</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage, FormInstance, FormRules } from 'element-plus'
import { Lock } from '@element-plus/icons-vue'

const router = useRouter(); const userStore = useUserStore()
const formRef = ref<FormInstance>(); const loading = ref(false)
const form = reactive({ oldPassword: '', newPassword: '', confirmPassword: '' })

const validateConfirm = (rule: any, value: any, callback: any) => { if (value !== form.newPassword) callback(new Error('两次输入的密码不一致')); else callback() }
const rules: FormRules = {
  oldPassword: [{ required: true, message: '请输入旧密码', trigger: 'blur' }],
  newPassword: [{ required: true, message: '请输入新密码', trigger: 'blur' }, { min: 6, message: '密码至少6位', trigger: 'blur' }],
  confirmPassword: [{ required: true, message: '请再次输入新密码', trigger: 'blur' }, { validator: validateConfirm, trigger: 'blur' }]
}

async function handleSubmit() {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return; loading.value = true
    const result = await userStore.changePasswordAction(form.oldPassword, form.newPassword); loading.value = false
    if (result.success) { router.push({ name: 'Dashboard' }) }
  })
}
</script>

<style scoped lang="scss">
.modify-password-container {
  width: 100%; height: 100vh; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, #e8f0f8 0%, #f0f6fc 40%, #f5f8fc 70%, #fafcfe 100%);
  position: relative; overflow: hidden;

  .bg-decoration { position: absolute; inset: 0; pointer-events: none;
    .blob { position: absolute; border-radius: 50%; filter: blur(80px); opacity: 0.45; animation: floatBlob 8s ease-in-out infinite; }
    .blob-1 { width: 400px; height: 400px; background: radial-gradient(circle, rgba(122,168,212,0.4), transparent 70%); top: -100px; left: -100px; }
    .blob-2 { width: 320px; height: 320px; background: radial-gradient(circle, rgba(168,200,232,0.35), transparent 70%); bottom: -60px; right: -60px; animation-delay: -3s; }
    .blob-3 { width: 260px; height: 260px; background: radial-gradient(circle, rgba(196,220,240,0.4), transparent 70%); top: 50%; left: 50%; transform: translate(-50%, -50%); animation-delay: -5s; }
  }
  @keyframes floatBlob { 0%, 100% { transform: translate(0, 0) scale(1); } 33% { transform: translate(30px, -20px) scale(1.05); } 66% { transform: translate(-20px, 20px) scale(0.95); } }
}

.modify-password-box {
  width: 420px; padding: 44px 40px; position: relative; z-index: 1;
  background: rgba(255, 255, 255, 0.65);
  backdrop-filter: blur(40px) saturate(180%);
  -webkit-backdrop-filter: blur(40px) saturate(180%);
  border-radius: 24px;
  border: 1px solid rgba(255, 255, 255, 0.6);
  box-shadow:
    0 20px 60px rgba(122, 168, 212, 0.2),
    0 4px 16px rgba(122, 168, 212, 0.1),
    inset 0 1px 1px rgba(255, 255, 255, 0.8);

  .header { text-align: center; margin-bottom: 32px;
    .icon-wrapper { width: 64px; height: 64px; margin: 0 auto 16px; border-radius: 18px; background: linear-gradient(135deg, #7aa8d4, #5a9ac4); display: flex; align-items: center; justify-content: center; box-shadow: 0 6px 20px rgba(122, 168, 212, 0.3); .el-icon { color: #fff; } }
    h2 { font-size: 22px; font-weight: 700; color: #1a2530; margin: 0 0 8px; }
    p { font-size: 14px; color: #2d3d4d; margin: 0; }
  }

  .submit-btn { width: 100%; border-radius: 13px !important; font-size: 16px; letter-spacing: 2px;
    background: linear-gradient(135deg, rgba(168, 200, 232, 0.95), rgba(122, 168, 212, 0.95)) !important;
    border: 1px solid rgba(255, 255, 255, 0.4) !important;
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    box-shadow: 0 6px 24px rgba(122, 168, 212, 0.35), inset 0 1px 1px rgba(255, 255, 255, 0.4);
    transition: all 0.35s cubic-bezier(.4, 0, .2, 1);
    &:hover { transform: translateY(-3px); box-shadow: 0 10px 32px rgba(122, 168, 212, 0.45), inset 0 1px 2px rgba(255, 255, 255, 0.5); }
  }
}

::deep(.el-input__wrapper) {
  border-radius: 13px;
  background: rgba(255, 255, 255, 0.6) !important;
  backdrop-filter: blur(12px) saturate(150%);
  -webkit-backdrop-filter: blur(12px) saturate(150%);
  border: 1px solid rgba(168, 200, 232, 0.25) !important;
  box-shadow: 0 2px 10px rgba(122, 168, 212, 0.12), inset 0 1px 1px rgba(255, 255, 255, 0.5);
  transition: all 0.3s ease;
  &.is-focus {
    background: rgba(255, 255, 255, 0.8) !important;
    border-color: rgba(122, 168, 212, 0.5) !important;
    box-shadow: 0 4px 16px rgba(122, 168, 212, 0.25), 0 0 0 2px rgba(122, 168, 212, 0.3), inset 0 1px 2px rgba(255, 255, 255, 0.6);
  }
}
</style>
