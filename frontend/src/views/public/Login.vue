<template>
  <div class="login-page" ref="pageRef">
    <!-- Mouse Glow Effect -->
    <div
      class="cursor-glow"
      :style="{ left: mouseX + 'px', top: mouseY + 'px' }"
    ></div>
    <div
      class="cursor-glow-secondary"
      :style="{ left: mouseX + 'px', top: mouseY + 'px' }"
    ></div>

    <!-- 毛玻璃背景遮罩 -->
    <div class="glass-overlay"></div>
    <div class="glass-overlay overlay-2"></div>
    <div class="glass-overlay overlay-3"></div>

    <!-- Ambient Background -->
    <div class="bg-gradient"></div>
    <div class="bg-grid"></div>
    <div class="bg-blob blob-1"></div>
    <div class="bg-blob blob-2"></div>
    <div class="bg-blob blob-3"></div>

    <!-- Main Container -->
    <div class="login-container">
      <!-- Left Brand Section -->
      <div class="brand-section">
        <div class="brand-decoration">
          <div class="deco-circle dc-1"></div>
          <div class="deco-circle dc-2"></div>
          <div class="deco-circle dc-3"></div>
          <div class="deco-ring dr-1"></div>
          <div class="deco-ring dr-2"></div>
        </div>

        <div class="brand-content">
          <div class="brand-badge">
            <div class="badge-icon">
              <svg viewBox="0 0 40 40" fill="none">
                <circle cx="20" cy="20" r="18" stroke="currentColor" stroke-width="1.5"/>
                <path d="M20 6V34M6 20H34" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
                <circle cx="20" cy="20" r="6" fill="currentColor"/>
              </svg>
            </div>
          </div>

          <h1 class="brand-title">
            <span class="title-line">AI 学院</span>
            <span class="title-line accent">工作室管理系统</span>
          </h1>

          <p class="brand-desc">
            专业的团队协作平台<br/>
            连接创意与成就
          </p>

          <div class="brand-features">
            <div class="feature">
              <div class="feature-dot"></div>
              <span>智能化项目管理</span>
            </div>
            <div class="feature">
              <div class="feature-dot"></div>
              <span>精细化权限管控</span>
            </div>
            <div class="feature">
              <div class="feature-dot"></div>
              <span>数据化运营分析</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Right Login Section -->
      <div class="login-section">
        <div class="glass-card">
          <div class="glass-shine"></div>

          <div class="card-body">
            <div class="card-header">
              <h2>欢迎回来</h2>
              <p>请登录您的账号</p>
            </div>

            <el-form ref="formRef" :model="form" :rules="rules" class="login-form" @submit.prevent="handleLogin">
              <div class="form-group">
                <label class="form-label">账号</label>
                <el-form-item prop="account" class="form-item">
                  <el-input
                    v-model="form.account"
                    placeholder="请输入学号/工号"
                    size="large"
                    :prefix-icon="User"
                    class="custom-input"
                  />
                </el-form-item>
              </div>

              <div class="form-group">
                <label class="form-label">密码</label>
                <el-form-item prop="password" class="form-item">
                  <el-input
                    v-model="form.password"
                    :type="showPassword ? 'text' : 'password'"
                    placeholder="请输入密码"
                    size="large"
                    :prefix-icon="Lock"
                    class="custom-input"
                  >
                    <template #suffix>
                      <el-icon @click="showPassword = !showPassword" class="eye-icon">
                        <View v-if="showPassword" />
                        <Hide v-else />
                      </el-icon>
                    </template>
                  </el-input>
                </el-form-item>
              </div>

              <div class="form-options">
                <el-checkbox v-model="rememberMe" class="remember-check">
                  记住登录状态
                </el-checkbox>
                <button type="button" class="forgot-link" @click="showForgetDialog">
                  忘记密码 ?
                </button>
              </div>

              <el-button type="primary" class="login-btn liquid-btn" :loading="loading" @click="handleLogin">
                <span v-if="!loading">登 录</span>
                <span v-else class="loading-dots">
                  <span></span><span></span><span></span>
                </span>
              </el-button>
            </el-form>

            <div class="card-footer">
              <div class="divider-text">
                <span>还没有账号？</span>
              </div>
              <el-button class="register-btn liquid-btn" @click="showRegisterDialog">
                <el-icon><User /></el-icon>
                <span>立即注册</span>
              </el-button>
              <el-button class="guest-btn liquid-btn" @click="goToStudioHall">
                <el-icon><OfficeBuilding /></el-icon>
                <span>游客模式 - 浏览工作室</span>
              </el-button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Forget Password Dialog -->
    <el-dialog v-model="forgetDialogVisible" title="忘记密码" width="440px" class="forget-dialog">
      <div class="dialog-inner">
        <div class="dialog-icon">
          <el-icon><Key /></el-icon>
        </div>
        <p class="dialog-text">
          输入您的账号信息，管理员将处理您的密码重置请求
        </p>
      </div>
      <el-form ref="forgetFormRef" :model="forgetForm" :rules="forgetRules" label-width="80px" class="forget-form">
        <el-form-item label="账号" prop="account">
          <el-input v-model="forgetForm.account" placeholder="请输入学号/工号" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="forgetForm.email" placeholder="请输入注册邮箱" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button class="dialog-cancel-btn" @click="forgetDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitForgetRequest">提交申请</el-button>
      </template>
    </el-dialog>

    <!-- Register Dialog -->
    <el-dialog v-model="registerDialogVisible" title="用户注册" width="480px" class="register-dialog">
      <div class="dialog-inner">
        <div class="dialog-icon register-icon">
          <el-icon><Plus /></el-icon>
        </div>
        <p class="dialog-text">
          创建一个新账号，开始使用 AI 学院工作室管理系统
        </p>
      </div>
      <el-form ref="registerFormRef" :model="registerForm" :rules="registerRules" label-width="90px" class="register-form">
        <el-form-item label="学号/工号" prop="student_id">
          <el-input v-model="registerForm.student_id" placeholder="请输入学号/工号" />
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="registerForm.name" placeholder="请输入真实姓名" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="registerForm.role" style="width: 100%">
            <el-option label="学生" value="student" />
            <el-option label="教师" value="teacher" />
          </el-select>
        </el-form-item>
        <el-form-item label="专业" prop="major">
          <el-input v-model="registerForm.major" placeholder="请输入专业（选填）" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="registerForm.password" type="password" placeholder="请输入密码（至少6位）" show-password />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input v-model="registerForm.confirmPassword" type="password" placeholder="请再次输入密码" show-password />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button class="dialog-cancel-btn" @click="registerDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="registerLoading" @click="submitRegister">立即注册</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage, FormInstance, FormRules } from 'element-plus'
import { User, Lock, View, Hide, OfficeBuilding, Key, Plus } from '@element-plus/icons-vue'
import request from '@/api/request'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const mouseX = ref(0)
const mouseY = ref(0)

let targetX = 0
let targetY = 0
let currentX = 0
let currentY = 0
let animationFrame: number

function handleMouseMove(e: MouseEvent) {
  targetX = e.clientX
  targetY = e.clientY
}

function animateGlow() {
  currentX += (targetX - currentX) * 0.1
  currentY += (targetY - currentY) * 0.1

  mouseX.value = currentX
  mouseY.value = currentY

  animationFrame = requestAnimationFrame(animateGlow)
}

onMounted(() => {
  window.addEventListener('mousemove', handleMouseMove)
  animateGlow()
})

onUnmounted(() => {
  window.removeEventListener('mousemove', handleMouseMove)
  cancelAnimationFrame(animationFrame)
})

const formRef = ref<FormInstance>()
const loading = ref(false)
const forgetDialogVisible = ref(false)
const forgetFormRef = ref<FormInstance>()
const submitting = ref(false)
const showPassword = ref(false)
const rememberMe = ref(false)

// Register
const registerDialogVisible = ref(false)
const registerFormRef = ref<FormInstance>()
const registerLoading = ref(false)

const form = reactive({
  account: '',
  password: ''
})

// Register form
const registerForm = reactive({
  student_id: '',
  name: '',
  role: 'student',
  major: '',
  password: '',
  confirmPassword: ''
})

// Register validation rules
const registerRules: FormRules = {
  student_id: [
    { required: true, message: '请输入学号/工号', trigger: 'blur' },
    { min: 3, max: 20, message: '学号/工号长度为3-20位', trigger: 'blur' }
  ],
  name: [
    { required: true, message: '请输入姓名', trigger: 'blur' },
    { min: 1, max: 50, message: '姓名长度为1-50位', trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 100, message: '密码至少6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    {
      validator: (_rule: any, value: string, callback: any) => {
        if (value !== registerForm.password) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const rules: FormRules = {
  account: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const forgetForm = reactive({
  account: '',
  email: ''
})

const forgetRules: FormRules = {
  account: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ]
}

async function handleLogin() {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    loading.value = true
    const result = await userStore.loginAction(form.account, form.password)
    loading.value = false

    if (result.success) {
      const redirect = route.query.redirect as string
      if (redirect) {
        router.push(redirect)
      } else {
        router.push({ name: 'Dashboard' })
      }
    }
  })
}

function goToStudioHall() {
  router.push({ name: 'StudioHall' })
}

function showForgetDialog() {
  forgetForm.account = form.account
  forgetForm.email = ''
  forgetDialogVisible.value = true
}

async function submitForgetRequest() {
  if (!forgetFormRef.value) return

  await forgetFormRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      ElMessage.success('密码重置申请已提交，请等待管理员处理')
      forgetDialogVisible.value = false
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '提交失败，请稍后重试')
    } finally {
      submitting.value = false
    }
  })
}

function showRegisterDialog() {
  registerForm.student_id = ''
  registerForm.name = ''
  registerForm.role = 'student'
  registerForm.major = ''
  registerForm.password = ''
  registerForm.confirmPassword = ''
  registerDialogVisible.value = true
}

async function submitRegister() {
  if (!registerFormRef.value) return

  await registerFormRef.value.validate(async (valid) => {
    if (!valid) return

    registerLoading.value = true
    try {
      const res = await request({
        url: '/v1/public/register',
        method: 'POST',
        data: {
          student_id: registerForm.student_id,
          name: registerForm.name,
          role: registerForm.role,
          major: registerForm.major || undefined,
          password: registerForm.password
        }
      })
      if (res.code === 200) {
        ElMessage.success('注册成功！请使用学号/工号和密码登录')
        registerDialogVisible.value = false
      } else {
        ElMessage.error(res.detail || '注册失败，请稍后重试')
      }
    } catch (error: any) {
      const detail = error.response?.data?.detail
      if (detail) {
        ElMessage.error(detail)
      } else {
        ElMessage.error('注册失败，请稍后重试')
      }
    } finally {
      registerLoading.value = false
    }
  })
}
</script>

<style scoped>
/* ===== CSS Variables - iOS 26 Liquid Glass Palette (高对比度) ===== */
.login-page {
  --primary: #7aa8d4;
  --primary-light: #a8c8e8;
  --primary-dark: #5a9ac4;
  --accent: #f0c8a8;
  --accent-light: #ffe4d4;
  --accent-secondary: #c8e8e4;
  --text-primary: #1a2530;
  --text-secondary: #2d3d4d;
  --text-muted: #4a5c6c;
  --glass-bg: rgba(255, 255, 255, 0.5);
  --glass-border: rgba(255, 255, 255, 0.8);
  --shadow-glow: 0 0 80px rgba(122, 168, 212, 0.25);
  /* iOS 26 Liquid Glass Variables */
  --liquid-blur: 45px;
  --liquid-shine: linear-gradient(
    135deg,
    rgba(255, 255, 255, 0.5) 0%,
    rgba(255, 255, 255, 0.1) 30%,
    rgba(255, 255, 255, 0.3) 50%,
    rgba(255, 255, 255, 0.1) 70%,
    rgba(255, 255, 255, 0.4) 100%
  );
  --liquid-refraction: linear-gradient(
    135deg,
    rgba(168, 200, 232, 0.15) 0%,
    rgba(255, 255, 255, 0.3) 25%,
    rgba(255, 255, 255, 0.1) 50%,
    rgba(255, 255, 255, 0.25) 75%,
    rgba(168, 200, 232, 0.1) 100%
  );
}

/* ===== Page Layout ===== */
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(
    150deg,
    #f5f8fc 0%,
    #eef4f8 30%,
    #f0f5f8 60%,
    #f8fafc 100%
  );
  position: relative;
  overflow: hidden;
}

/* ===== Mouse Glow Effect ===== */
.cursor-glow {
  position: fixed;
  width: 600px;
  height: 600px;
  border-radius: 50%;
  background: radial-gradient(
    circle at center,
    rgba(168, 200, 232, 0.35) 0%,
    rgba(168, 200, 232, 0.2) 20%,
    rgba(196, 220, 240, 0.1) 40%,
    transparent 60%
  );
  transform: translate(-50%, -50%);
  pointer-events: none;
  z-index: 1;
  transition: left 0.15s ease-out, top 0.15s ease-out;
}

.cursor-glow-secondary {
  position: fixed;
  width: 350px;
  height: 350px;
  border-radius: 50%;
  background: radial-gradient(
    circle at center,
    rgba(200, 220, 240, 0.25) 0%,
    rgba(168, 200, 232, 0.15) 30%,
    transparent 60%
  );
  transform: translate(-50%, -50%);
  pointer-events: none;
  z-index: 1;
}

/* ===== iOS 26 液态玻璃背景遮罩 ===== */
.login-page {
  position: relative;
  min-height: 100vh;
}

.glass-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 0;
  backdrop-filter: blur(var(--liquid-blur)) saturate(180%);
  -webkit-backdrop-filter: blur(var(--liquid-blur)) saturate(180%);
  background: var(--liquid-refraction);
  animation: liquidPulse 12s ease-in-out infinite;
}

.glass-overlay::before {
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse 120% 80% at 10% 20%, rgba(168, 200, 232, 0.25) 0%, transparent 50%),
    radial-gradient(ellipse 80% 60% at 90% 80%, rgba(168, 200, 232, 0.2) 0%, transparent 50%),
    radial-gradient(ellipse 60% 50% at 50% 50%, rgba(196, 220, 240, 0.15) 0%, transparent 50%);
  animation: liquidShift 15s ease-in-out infinite reverse;
}

.overlay-2 {
  backdrop-filter: blur(calc(var(--liquid-blur) * 0.7)) saturate(150%);
  -webkit-backdrop-filter: blur(calc(var(--liquid-blur) * 0.7)) saturate(150%);
  opacity: 0.8;
}

.overlay-2::before {
  background:
    radial-gradient(ellipse 100% 70% at 30% 70%, rgba(122, 168, 212, 0.22) 0%, transparent 50%),
    radial-gradient(ellipse 70% 50% at 80% 30%, rgba(168, 200, 232, 0.18) 0%, transparent 50%);
  animation: liquidShift 18s ease-in-out infinite;
}

.overlay-3 {
  backdrop-filter: blur(calc(var(--liquid-blur) * 1.5)) saturate(200%);
  -webkit-backdrop-filter: blur(calc(var(--liquid-blur) * 1.5)) saturate(200%);
  opacity: 0.6;
}

.overlay-3::before {
  background:
    radial-gradient(ellipse 90% 60% at 60% 20%, rgba(200, 220, 240, 0.22) 0%, transparent 45%),
    radial-gradient(ellipse 80% 80% at 20% 80%, rgba(122, 168, 212, 0.18) 0%, transparent 50%);
  animation: liquidShift 20s ease-in-out infinite reverse;
}

@keyframes liquidPulse {
  0%, 100% { opacity: 0.5; }
  50% { opacity: 0.7; }
}

@keyframes liquidShift {
  0%, 100% { transform: scale(1) translate(0, 0); }
  33% { transform: scale(1.02) translate(5px, -5px); }
  66% { transform: scale(0.98) translate(-5px, 5px); }
}

/* 确保内容在遮罩之上 */
.login-container,
.brand-section,
.login-section {
  position: relative;
  z-index: 1;
}

/* ===== Background Elements ===== */
.bg-gradient {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse 100% 80% at 10% 20%, rgba(168, 200, 232, 0.15) 0%, transparent 50%),
    radial-gradient(ellipse 80% 60% at 90% 80%, rgba(168, 200, 232, 0.1) 0%, transparent 50%),
    radial-gradient(ellipse 60% 50% at 50% 50%, rgba(196, 220, 240, 0.08) 0%, transparent 50%);
  pointer-events: none;
}

.bg-grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(168, 200, 232, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(168, 200, 232, 0.03) 1px, transparent 1px);
  background-size: 45px 45px;
  pointer-events: none;
}

.bg-blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(70px);
  opacity: 0.5;
  animation: blobFloat 22s ease-in-out infinite;
}

.blob-1 {
  width: 400px;
  height: 400px;
  background: linear-gradient(135deg, rgba(168, 200, 232, 0.4) 0%, rgba(196, 220, 240, 0.2) 100%);
  top: -100px;
  right: 8%;
  animation-delay: 0s;
}

.blob-2 {
  width: 300px;
  height: 300px;
  background: linear-gradient(135deg, rgba(168, 200, 232, 0.3) 0%, rgba(200, 220, 240, 0.15) 100%);
  bottom: -60px;
  left: 15%;
  animation-delay: -8s;
}

.blob-3 {
  width: 250px;
  height: 250px;
  background: linear-gradient(135deg, rgba(196, 220, 240, 0.3) 0%, rgba(212, 232, 248, 0.15) 100%);
  top: 30%;
  left: 5%;
  animation-delay: -16s;
}

@keyframes blobFloat {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(20px, -30px) scale(1.02); }
  66% { transform: translate(-15px, 15px) scale(0.98); }
}

/* ===== Main Container ===== */
.login-container {
  display: flex;
  width: 100%;
  max-width: 1080px;
  min-height: 580px;
  margin: 20px;
  position: relative;
  z-index: 10;
}

/* ===== Brand Section - iOS 26 Liquid Glass ===== */
.brand-section {
  flex: 1.08;
  background: linear-gradient(
    155deg,
    rgba(122, 168, 212, 0.9) 0%,
    rgba(168, 200, 232, 0.85) 35%,
    rgba(196, 220, 240, 0.8) 70%,
    rgba(216, 232, 244, 0.75) 100%
  );
  backdrop-filter: blur(30px) saturate(150%);
  -webkit-backdrop-filter: blur(30px) saturate(150%);
  border-radius: 32px;
  margin: 12px;
  margin-right: 0;
  padding: 44px 40px;
  display: flex;
  align-items: center;
  position: relative;
  overflow: hidden;
  box-shadow:
    0 20px 60px rgba(122, 168, 212, 0.25),
    0 8px 24px rgba(122, 168, 212, 0.15),
    inset 0 2px 2px rgba(255, 255, 255, 0.5),
    inset 0 -2px 4px rgba(122, 168, 212, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.4);
  animation: slideInLeft 0.7s cubic-bezier(0.16, 1, 0.3, 1);
}

.brand-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(255, 255, 255, 0.8) 30%,
    rgba(255, 255, 255, 1) 50%,
    rgba(255, 255, 255, 0.8) 70%,
    transparent 100%
  );
}

.brand-decoration {
  position: absolute;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
}

.deco-circle {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
}

.dc-1 { width: 200px; height: 200px; top: -50px; right: -40px; }
.dc-2 { width: 130px; height: 130px; bottom: 50px; left: -35px; }
.dc-3 { width: 85px; height: 85px; top: 55%; right: 18%; }

.deco-ring {
  position: absolute;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.dr-1 { width: 280px; height: 280px; top: -70px; right: -70px; }
.dr-2 { width: 200px; height: 200px; bottom: -45px; left: -45px; }

@keyframes slideInLeft {
  from { opacity: 0; transform: translateX(-25px); }
  to { opacity: 1; transform: translateX(0); }
}

.brand-content {
  position: relative;
  z-index: 1;
  color: #fff;
}

.brand-badge {
  margin-bottom: 28px;
  animation: fadeInUp 0.5s ease-out 0.15s both;
}

.badge-icon {
  width: 52px;
  height: 52px;
  background: rgba(255, 255, 255, 0.25);
  backdrop-filter: blur(16px) saturate(150%);
  -webkit-backdrop-filter: blur(16px) saturate(150%);
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  border: 1px solid rgba(255, 255, 255, 0.4);
  box-shadow:
    0 4px 16px rgba(122, 168, 212, 0.2),
    inset 0 1px 1px rgba(255, 255, 255, 0.4);
  transition: all 0.3s ease;
}

.badge-icon:hover {
  transform: scale(1.05);
  box-shadow:
    0 6px 24px rgba(122, 168, 212, 0.3),
    inset 0 1px 2px rgba(255, 255, 255, 0.5);
}

.badge-icon svg {
  width: 30px;
  height: 30px;
}

.brand-title {
  display: flex;
  flex-direction: column;
  margin: 0 0 16px;
  animation: fadeInUp 0.5s ease-out 0.25s both;
}

.title-line {
  font-size: 30px;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: -0.3px;
}

.title-line.accent {
  font-size: 18px;
  font-weight: 500;
  opacity: 0.85;
}

.brand-desc {
  font-size: 15px;
  line-height: 1.7;
  opacity: 0.8;
  margin: 0 0 36px;
  animation: fadeInUp 0.5s ease-out 0.35s both;
}

.brand-features {
  display: flex;
  flex-direction: column;
  gap: 14px;
  animation: fadeInUp 0.5s ease-out 0.45s both;
}

.feature {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
}

.feature-dot {
  width: 7px;
  height: 7px;
  background: rgba(255, 255, 255, 0.8);
  border-radius: 50%;
}

@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(15px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ===== Login Section ===== */
.login-section {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 12px;
  animation: slideInRight 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.1s both;
}

@keyframes slideInRight {
  from { opacity: 0; transform: translateX(25px); }
  to { opacity: 1; transform: translateX(0); }
}

/* ===== iOS 26 液态玻璃卡片 ===== */
.glass-card {
  width: 100%;
  max-width: 400px;
  background: var(--glass-bg);
  backdrop-filter: blur(var(--liquid-blur)) saturate(180%);
  -webkit-backdrop-filter: blur(var(--liquid-blur)) saturate(180%);
  border-radius: 28px;
  border: 1px solid var(--glass-border);
  box-shadow:
    var(--shadow-glow),
    0 8px 32px rgba(122, 168, 212, 0.15),
    inset 0 1px 1px rgba(255, 255, 255, 0.6),
    inset 0 -1px 1px rgba(122, 168, 212, 0.1);
  position: relative;
  overflow: hidden;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.glass-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(255, 255, 255, 0.8) 20%,
    rgba(255, 255, 255, 0.9) 50%,
    rgba(255, 255, 255, 0.8) 80%,
    transparent 100%
  );
  z-index: 10;
}

.glass-card::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--liquid-shine);
  pointer-events: none;
  opacity: 0.6;
  animation: glassShimmer 4s ease-in-out infinite;
}

.glass-shine {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    135deg,
    rgba(196, 220, 240, 0.5) 0%,
    rgba(255, 255, 255, 0.15) 30%,
    rgba(255, 255, 255, 0.1) 50%,
    rgba(168, 200, 232, 0.25) 70%,
    rgba(196, 220, 240, 0.4) 100%
  );
  pointer-events: none;
  z-index: 5;
}

@keyframes glassShimmer {
  0%, 100% { opacity: 0.5; transform: translateX(-100%) rotate(0deg); }
  50% { opacity: 0.7; transform: translateX(100%) rotate(2deg); }
}

.glass-card:hover {
  transform: translateY(-2px);
  box-shadow:
    0 12px 48px rgba(122, 168, 212, 0.25),
    0 4px 16px rgba(122, 168, 212, 0.15),
    inset 0 2px 2px rgba(255, 255, 255, 0.7),
    inset 0 -1px 1px rgba(122, 168, 212, 0.15);
}

.card-body {
  padding: 40px;
  position: relative;
}

.card-header {
  text-align: center;
  margin-bottom: 32px;
}

.card-header h2 {
  font-size: 26px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 6px;
}

.card-header p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

/* ===== Form ===== */
.login-form {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 6px;
  padding-left: 2px;
}

.form-item {
  margin: 0;
}

.custom-input :deep(.el-input__wrapper) {
  padding: 0 14px;
  height: 48px;
  border-radius: 13px;
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(12px) saturate(150%);
  -webkit-backdrop-filter: blur(12px) saturate(150%);
  border: 1px solid rgba(168, 200, 232, 0.25);
  box-shadow:
    0 2px 8px rgba(168, 200, 232, 0.1),
    inset 0 1px 1px rgba(255, 255, 255, 0.5);
  transition: all 0.3s ease;
}

.custom-input :deep(.el-input__wrapper:hover) {
  background: rgba(255, 255, 255, 0.7);
  border-color: rgba(168, 200, 232, 0.35);
  box-shadow: 0 4px 12px rgba(168, 200, 232, 0.15);
}

.custom-input :deep(.el-input__wrapper.is-focus) {
  background: rgba(255, 255, 255, 0.8);
  border-color: rgba(122, 168, 212, 0.5);
  box-shadow:
    0 0 0 3px rgba(168, 200, 232, 0.18),
    0 4px 16px rgba(168, 200, 232, 0.18),
    inset 0 1px 2px rgba(255, 255, 255, 0.6);
}

.custom-input :deep(.el-input__inner) {
  font-size: 15px;
  color: var(--text-primary);
}

.custom-input :deep(.el-input__inner::placeholder) {
  color: var(--text-muted);
}

.eye-icon {
  cursor: pointer;
  color: var(--text-muted);
  transition: color 0.2s;
}

.eye-icon:hover {
  color: var(--primary);
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 2px;
}

.remember-check {
  --el-checkbox-checked-bg-color: var(--primary);
  --el-checkbox-checked-input-border-color: var(--primary);
}

.forgot-link {
  background: none;
  border: none;
  font-size: 13px;
  color: var(--primary);
  cursor: pointer;
  padding: 4px 0;
  transition: color 0.2s;
}

.forgot-link:hover {
  color: var(--primary-dark);
}

/* ===== iOS 26 Liquid Glass Login Button with Refraction Effect ===== */
.login-btn {
  width: 100%;
  height: 46px;
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 1px;
  background: linear-gradient(
    135deg,
    rgba(168, 200, 232, 0.95) 0%,
    rgba(122, 168, 212, 0.95) 100%
  );
  backdrop-filter: blur(12px) saturate(150%);
  -webkit-backdrop-filter: blur(12px) saturate(150%);
  border: 1px solid rgba(255, 255, 255, 0.4);
  border-radius: 13px;
  color: #fff;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: all 0.3s ease;
  margin-top: 6px;
  box-shadow:
    0 4px 16px rgba(122, 168, 212, 0.35),
    0 2px 8px rgba(122, 168, 212, 0.2),
    inset 0 1px 1px rgba(255, 255, 255, 0.4);
}

.login-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(255, 255, 255, 0.35) 50%,
    transparent 100%
  );
  transition: left 0.5s ease;
}

.login-btn::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(255, 255, 255, 0.7) 50%,
    transparent 100%
  );
}

.login-btn:hover::before {
  left: 100%;
}

.login-btn:hover {
  transform: translateY(-2px);
  background: linear-gradient(
    135deg,
    rgba(168, 200, 232, 1) 0%,
    rgba(122, 168, 212, 1) 100%
  );
  box-shadow:
    0 8px 24px rgba(122, 168, 212, 0.45),
    0 4px 12px rgba(122, 168, 212, 0.25),
    inset 0 2px 2px rgba(255, 255, 255, 0.5);
}

/* 点击时的液态玻璃折射散射效果 */
.login-btn .liquid-ripple {
  position: absolute;
  border-radius: 50%;
  background: radial-gradient(
    circle,
    rgba(255, 255, 255, 0.8) 0%,
    rgba(168, 200, 232, 0.6) 20%,
    rgba(122, 168, 212, 0.3) 40%,
    transparent 70%
  );
  transform: scale(0);
  animation: liquidRefraction 0.8s cubic-bezier(0.4, 0, 0.2, 1) forwards;
  pointer-events: none;
}

@keyframes liquidRefraction {
  0% {
    transform: scale(0);
    opacity: 1;
  }
  50% {
    opacity: 0.8;
  }
  100% {
    transform: scale(4);
    opacity: 0;
  }
}

.login-btn:active {
  transform: translateY(0) scale(0.98);
  box-shadow:
    0 2px 8px rgba(122, 168, 212, 0.3),
    inset 0 2px 6px rgba(255, 255, 255, 0.4),
    inset 0 -2px 4px rgba(122, 168, 212, 0.2);
}

.loading-dots {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 4px;
}

.loading-dots span {
  width: 6px;
  height: 6px;
  background: #fff;
  border-radius: 50%;
  animation: dotBounce 1.4s ease-in-out infinite;
}

.loading-dots span:nth-child(1) { animation-delay: 0s; }
.loading-dots span:nth-child(2) { animation-delay: 0.2s; }
.loading-dots span:nth-child(3) { animation-delay: 0.4s; }

@keyframes dotBounce {
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.5; }
  40% { transform: scale(1); opacity: 1; }
}

/* ===== Card Footer ===== */
.card-footer {
  margin-top: 24px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.card-footer .register-btn,
.card-footer .guest-btn {
  margin-bottom: 0 !important;
}

.divider-text {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.divider-text::before,
.divider-text::after {
  content: '';
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(168, 200, 232, 0.4), transparent);
}

.divider-text span {
  padding: 0 14px;
  font-size: 12px;
  color: var(--text-muted);
}

/* ===== iOS 26 Liquid Glass Dialog ===== */
.forget-dialog :deep(.el-dialog) {
  border-radius: 22px;
  backdrop-filter: blur(40px) saturate(180%);
  -webkit-backdrop-filter: blur(40px) saturate(180%);
  background: rgba(255, 255, 255, 0.85);
  border: 1px solid rgba(255, 255, 255, 0.6);
  box-shadow:
    0 16px 56px rgba(122, 168, 212, 0.2),
    0 8px 24px rgba(122, 168, 212, 0.1),
    inset 0 1px 1px rgba(255, 255, 255, 0.8);
  position: relative;
  overflow: hidden;
}

.forget-dialog :deep(.el-dialog)::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(255, 255, 255, 0.8) 30%,
    rgba(255, 255, 255, 1) 50%,
    rgba(255, 255, 255, 0.8) 70%,
    transparent 100%
  );
}

.forget-dialog :deep(.el-dialog__header) {
  border-bottom: 1px solid rgba(168, 200, 232, 0.15);

  .el-dialog__title {
    color: var(--text-primary);
    font-weight: 700;
    font-size: 17px;
  }
}

.forget-dialog :deep(.el-dialog__footer .el-button--primary) {
  background: linear-gradient(135deg, rgba(168, 200, 232, 0.95), rgba(122, 168, 212, 0.95)) !important;
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.4) !important;
  border-radius: 13px !important;
  box-shadow:
    0 4px 14px rgba(122, 168, 212, 0.35),
    inset 0 1px 1px rgba(255, 255, 255, 0.4) !important;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(122, 168, 212, 0.45), inset 0 1px 2px rgba(255, 255, 255, 0.5) !important;
  }
}

.dialog-inner {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 24px;
}

.dialog-icon {
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, #a8c8e8 0%, #c4dcf0 100%);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 26px;
  margin-bottom: 14px;
}

.dialog-text {
  text-align: center;
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
  margin: 0;
}

.forget-form :deep(.el-form-item__label) {
  font-weight: 500;
  color: var(--text-primary);
}

/* ===== Register Dialog - iOS 26 Liquid Glass ===== */
.register-dialog :deep(.el-dialog) {
  border-radius: 22px;
  backdrop-filter: blur(40px) saturate(180%);
  -webkit-backdrop-filter: blur(40px) saturate(180%);
  background: rgba(255, 255, 255, 0.85);
  border: 1px solid rgba(255, 255, 255, 0.6);
  box-shadow:
    0 16px 56px rgba(122, 168, 212, 0.2),
    0 8px 24px rgba(122, 168, 212, 0.1),
    inset 0 1px 1px rgba(255, 255, 255, 0.8);
  position: relative;
  overflow: hidden;
}

.register-dialog :deep(.el-dialog)::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(255, 255, 255, 0.8) 30%,
    rgba(255, 255, 255, 1) 50%,
    rgba(255, 255, 255, 0.8) 70%,
    transparent 100%
  );
}

.register-dialog :deep(.el-dialog__header) {
  border-bottom: 1px solid rgba(168, 200, 232, 0.15);

  .el-dialog__title {
    color: var(--text-primary);
    font-weight: 700;
    font-size: 17px;
  }
}

.register-dialog :deep(.el-dialog__footer .el-button--primary) {
  background: linear-gradient(135deg, rgba(168, 200, 232, 0.95), rgba(122, 168, 212, 0.95)) !important;
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.4) !important;
  border-radius: 13px !important;
  box-shadow:
    0 4px 14px rgba(122, 168, 212, 0.35),
    inset 0 1px 1px rgba(255, 255, 255, 0.4) !important;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(122, 168, 212, 0.45), inset 0 1px 2px rgba(255, 255, 255, 0.5) !important;
  }
}

.register-dialog .dialog-icon.register-icon {
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
}

.register-form :deep(.el-form-item__label) {
  font-weight: 500;
  color: var(--text-primary);
}

.register-form :deep(.el-select) {
  width: 100%;
}

/* ===== Dialog Cancel Button ===== */
.dialog-cancel-btn {
  border: 1.5px solid rgba(168, 200, 232, 0.4) !important;
  border-radius: 13px !important;
  background: rgba(168, 200, 232, 0.08) !important;
  color: var(--text-secondary) !important;
  height: 36px;
  padding: 0 20px;
  font-size: 14px;
  transition: all 0.3s ease;

  &:hover {
    border-color: var(--primary) !important;
    background: rgba(168, 200, 232, 0.15) !important;
    color: var(--primary) !important;
  }
}

/* ===== Register Button with Liquid Glass ===== */
.register-btn {
  width: 100%;
  height: 46px;
  border: 1.5px solid rgba(168, 200, 232, 0.4);
  border-radius: 13px;
  background: rgba(168, 200, 232, 0.12);
  backdrop-filter: blur(12px) saturate(150%);
  -webkit-backdrop-filter: blur(12px) saturate(150%);
  color: var(--text-secondary);
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  transition: all 0.3s ease;
  padding: 0 12px;
  box-sizing: border-box;
  margin: 0;
  min-width: 0;
  box-shadow:
    inset 0 1px 1px rgba(255, 255, 255, 0.4),
    0 2px 8px rgba(122, 168, 212, 0.1);
  position: relative;
  overflow: hidden;
}

.register-btn:hover {
  border-color: var(--primary);
  background: rgba(168, 200, 232, 0.2);
  color: var(--primary);
  transform: translateY(-1px);
  box-shadow:
    inset 0 1px 2px rgba(255, 255, 255, 0.5),
    0 4px 16px rgba(122, 168, 212, 0.15);
}

/* ===== Guest Button with Liquid Glass ===== */
.guest-btn {
  width: 100%;
  height: 46px;
  border: 1.5px solid rgba(168, 200, 232, 0.3);
  border-radius: 13px;
  background: rgba(168, 200, 232, 0.08);
  backdrop-filter: blur(12px) saturate(150%);
  -webkit-backdrop-filter: blur(12px) saturate(150%);
  color: var(--text-secondary);
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  transition: all 0.3s ease;
  padding: 0 12px;
  box-sizing: border-box;
  margin: 0;
  min-width: 0;
}

.guest-btn:hover {
  border-color: var(--primary);
  background: rgba(168, 200, 232, 0.15);
  color: var(--primary);
  transform: translateY(-1px);
  box-shadow:
    inset 0 1px 2px rgba(255, 255, 255, 0.5),
    0 4px 16px rgba(122, 168, 212, 0.12);
}

/* ===== iOS 26 Liquid Glass Button Shared Styles ===== */
.liquid-btn {
  position: relative;
  overflow: hidden;
}

.liquid-btn::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  border-radius: 50%;
  background: radial-gradient(
    circle,
    rgba(255, 255, 255, 0.9) 0%,
    rgba(168, 200, 232, 0.7) 20%,
    rgba(122, 168, 212, 0.4) 40%,
    transparent 70%
  );
  transform: translate(-50%, -50%);
  opacity: 0;
  pointer-events: none;
}

.liquid-btn:active::before {
  animation: liquidRipple 0.6s cubic-bezier(0.4, 0, 0.2, 1) forwards;
}

@keyframes liquidRipple {
  0% {
    width: 0;
    height: 0;
    opacity: 0.8;
  }
  50% {
    opacity: 0.5;
  }
  100% {
    width: 300px;
    height: 300px;
    opacity: 0;
  }
}

/* ===== Responsive ===== */
@media (max-width: 900px) {
  .login-container {
    flex-direction: column;
    max-width: 460px;
  }

  .brand-section {
    border-radius: 26px;
    margin: 12px;
    padding: 32px 28px;
    min-height: 180px;
  }

  .brand-title {
    font-size: 24px;
  }

  .title-line.accent {
    font-size: 15px;
  }

  .brand-features {
    display: none;
  }

  .login-section {
    padding: 0 12px 12px;
  }

  .card-body {
    padding: 28px 20px;
  }
}
</style>
