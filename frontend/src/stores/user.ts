import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login, changePassword, getCurrentUser } from '@/api/auth'
import { ElMessage } from 'element-plus'

export interface UserInfo {
  id: number
  student_id: string
  name: string
  role: 'admin' | 'teacher' | 'student'
  major?: string
  phone?: string
  email?: string
  is_password_changed: boolean
  is_active: boolean
  created_at: string
}

// 从 localStorage 恢复用户信息
function getStoredUserInfo(): UserInfo | null {
  try {
    const stored = localStorage.getItem('userInfo')
    if (stored) return JSON.parse(stored)
    return null
  } catch {
    return null
  }
}

export const useUserStore = defineStore('user', () => {
  const token = ref<string>(localStorage.getItem('token') || '')
  // 初始化时从 localStorage 恢复用户信息，解决刷新丢失问题
  const userInfo = ref<UserInfo | null>(getStoredUserInfo())

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userInfo.value?.role === 'admin')
  const isTeacher = computed(() => userInfo.value?.role === 'teacher')
  const isStudent = computed(() => userInfo.value?.role === 'student')
  const needsChangePassword = computed(() => !userInfo.value?.is_password_changed)

  async function loginAction(account: string, password: string) {
    try {
      const res = await login({ account, password })
      if (res.code === 200) {
        token.value = res.data.access_token
        userInfo.value = res.data.user_info
        localStorage.setItem('token', res.data.access_token)
        // 登录成功后获取完整的用户信息
        await fetchUserInfo()
        return { success: true }
      } else {
        ElMessage.error(res.message || '登录失败')
        return { success: false, error: res.message }
      }
    } catch (error: any) {
      ElMessage.error(error.message || '登录失败')
      return { success: false, error: error.message }
    }
  }

  async function fetchUserInfo() {
    if (!token.value) return
    try {
      const res = await getCurrentUser()
      if (res.code === 200) {
        userInfo.value = res.data
        localStorage.setItem('userInfo', JSON.stringify(res.data))
      }
    } catch (error) {
      console.error('获取用户信息失败', error)
      logout()
    }
  }

  async function changePasswordAction(oldPassword: string, newPassword: string) {
    try {
      const res = await changePassword({ old_password: oldPassword, new_password: newPassword })
      if (res.code === 200) {
        ElMessage.success('密码修改成功')
        userInfo.value!.is_password_changed = true
        return { success: true }
      } else {
        ElMessage.error(res.message || '密码修改失败')
        return { success: false, error: res.message }
      }
    } catch (error: any) {
      ElMessage.error(error.message || '密码修改失败')
      return { success: false, error: error.message }
    }
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    isAdmin,
    isTeacher,
    isStudent,
    needsChangePassword,
    loginAction,
    fetchUserInfo,
    changePasswordAction,
    logout
  }
})
