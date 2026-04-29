<template>
  <div class="user-management">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-left">
        <h2>用户管理</h2>
        <p>管理系统所有用户账号</p>
      </div>
      <el-button type="primary" @click="showCreateDialog" class="add-btn">
        <el-icon><Plus /></el-icon>
        添加用户
      </el-button>
    </div>

    <!-- 搜索筛选区 -->
    <el-card class="filter-card" shadow="never">
      <el-form :inline="true" :model="filterParams">
        <el-form-item>
          <el-input v-model="filterParams.keyword" placeholder="搜索姓名/学号" clearable style="width: 200px" @clear="fetchData" @keyup.enter="fetchData">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="filterParams.role" placeholder="全部" clearable style="width: 120px" @change="fetchData">
            <el-option label="管理员" value="admin" />
            <el-option label="教师" value="teacher" />
            <el-option label="学生" value="student" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filterParams.is_active" placeholder="全部" clearable style="width: 120px" @change="fetchData">
            <el-option label="启用" value="true" />
            <el-option label="禁用" value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">
            <el-icon><Search /></el-icon>搜索
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 用户列表 -->
    <el-card class="user-table-card" shadow="never" v-loading="loading">
      <!-- 批量操作栏 -->
      <div class="batch-actions" v-if="selectedUsers.length > 0">
        <div class="selected-info">
          <el-icon><Check /></el-icon>
          已选择 {{ selectedUsers.length }} 项
          <el-button type="primary" link @click="clearSelection">清空</el-button>
        </div>
        <div class="action-buttons">
          <el-button size="small" type="success" @click="batchEnable">
            <el-icon><CircleCheck /></el-icon>批量启用
          </el-button>
          <el-button size="small" type="warning" @click="batchDisable">
            <el-icon><CircleClose /></el-icon>批量禁用
          </el-button>
          <el-button size="small" type="primary" @click="batchResetPassword">
            <el-icon><Key /></el-icon>批量重置密码
          </el-button>
          <el-button size="small" type="danger" @click="batchDelete">
            <el-icon><Delete /></el-icon>批量删除
          </el-button>
        </div>
      </div>

      <el-table
        :data="users"
        stripe
        style="width: 100%"
        :row-class-name="getRowClassName"
        @selection-change="handleSelectionChange"
        ref="tableRef"
      >
        <el-table-column type="selection" width="50" :selectable="checkSelectable" />
        <el-table-column prop="student_id" label="学号/工号" width="150" />
        <el-table-column prop="name" label="姓名" width="120">
          <template #default="{ row }">
            <div class="user-name-cell">
              <el-avatar :size="32" class="user-avatar">{{ row.name?.charAt(0) }}</el-avatar>
              <span>{{ row.name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="role" label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="getRoleTagType(row.role)" size="small" effect="plain">
              {{ getRoleText(row.role) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="major" label="专业" />
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column prop="is_active" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-switch
              v-if="row.role !== 'admin'"
              :model-value="row.is_active"
              @change="(val: boolean) => toggleUserStatus(row, val)"
              active-text="启"
              inactive-text="停"
              inline-prompt
              style="--el-switch-on-color: #67c23a; --el-switch-off-color: #dcdfe6;"
            />
            <span v-else class="admin-badge">
              <el-tag type="danger" size="small" effect="plain">系统</el-tag>
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="120">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260" fixed="right" align="center">
          <template #default="{ row }">
            <template v-if="row.role === 'admin'">
              <span class="admin-locked">系统账号，不可操作</span>
            </template>
            <template v-else>
              <el-button size="small" type="primary" plain @click="editUser(row)">
                <el-icon><Edit /></el-icon>编辑
              </el-button>
              <el-button size="small" type="warning" plain @click="resetPassword(row)" class="reset-btn">
                <el-icon><Key /></el-icon>重置密码
              </el-button>
              <el-button size="small" type="danger" plain @click="deleteUser(row)">
                <el-icon><Delete /></el-icon>删除
              </el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination" v-if="total > 0">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="size"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <!-- 添加/编辑用户弹窗 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑用户' : '添加用户'" width="500px" class="user-dialog">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
        <el-form-item label="学号/工号" prop="student_id">
          <el-input v-model="form.student_id" :disabled="isEdit" placeholder="请输入学号/工号" />
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="form.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="form.role" :disabled="isEdit" style="width: 100%">
            <el-option label="管理员" value="admin" />
            <el-option label="教师" value="teacher" />
            <el-option label="学生" value="student" />
          </el-select>
        </el-form-item>
        <el-form-item label="专业" prop="major">
          <el-input v-model="form.major" placeholder="请输入专业" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="form.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitForm">
          {{ isEdit ? '保存修改' : '添加用户' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { useUserStore } from '@/stores/user'
import { getUserList, createUser, updateUser, batchOperation } from '@/api/user'
import { ElMessage, ElMessageBox, FormInstance, FormRules } from 'element-plus'
import { Plus, Search, Check, CircleCheck, CircleClose, Key, Delete, Edit } from '@element-plus/icons-vue'

const userStore = useUserStore()
const currentUserId = computed(() => userStore.userInfo?.id)

const loading = ref(false)
const page = ref(1)
const size = ref(10)
const total = ref(0)
const users = ref<any[]>([])
const selectedUsers = ref<any[]>([])
const tableRef = ref()

const filterParams = reactive({
  keyword: '',
  role: '',
  is_active: ''
})

const dialogVisible = ref(false)
const submitting = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const currentUserIdForEdit = ref<number | null>(null)

const form = reactive({
  student_id: '',
  name: '',
  role: 'student',
  major: '',
  phone: '',
  email: ''
})

const rules: FormRules = {
  student_id: [{ required: true, message: '请输入学号/工号', trigger: 'blur' }],
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }]
}

function formatDate(dateStr: string) {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

function getRoleTagType(role: string) {
  return role === 'admin' ? 'danger' : role === 'teacher' ? 'warning' : 'success'
}

function getRoleText(role: string) {
  return role === 'admin' ? '管理员' : role === 'teacher' ? '教师' : '学生'
}

async function fetchData() {
  loading.value = true
  try {
    const params: any = {
      page: page.value,
      size: size.value
    }
    if (filterParams.keyword) params.keyword = filterParams.keyword
    if (filterParams.role) params.role = filterParams.role
    if (filterParams.is_active) params.is_active = filterParams.is_active === 'true'

    const res: any = await getUserList(params)
    if (res && res.code === 200) {
      users.value = res.data?.items || []
      total.value = res.data?.total || 0
    } else {
      console.warn('用户列表返回异常:', res)
      users.value = []
      total.value = 0
    }
  } catch (error: any) {
    console.error('获取用户列表失败', error)
    users.value = []
  } finally {
    loading.value = false
  }
}

function showCreateDialog() {
  isEdit.value = false
  form.student_id = ''
  form.name = ''
  form.role = 'student'
  form.major = ''
  form.phone = ''
  form.email = ''
  dialogVisible.value = true
}

function editUser(user: any) {
  isEdit.value = true
  currentUserIdForEdit.value = user.id
  form.student_id = user.student_id
  form.name = user.name
  form.role = user.role
  form.major = user.major || ''
  form.phone = user.phone || ''
  form.email = user.email || ''
  dialogVisible.value = true
}

async function submitForm() {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      if (isEdit.value) {
        const res = await updateUser(currentUserIdForEdit.value!, {
          name: form.name,
          major: form.major || undefined,
          phone: form.phone || undefined,
          email: form.email || undefined
        })
        if (res.code === 200) {
          ElMessage.success('用户更新成功')
          dialogVisible.value = false
          fetchData()
        }
      } else {
        const res = await createUser({
          student_id: form.student_id,
          name: form.name,
          role: form.role,
          major: form.major || undefined
        })
        if (res.code === 200) {
          ElMessage.success('用户创建成功')
          dialogVisible.value = false
          fetchData()
        }
      }
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    } finally {
      submitting.value = false
    }
  })
}

async function handleToggleStatus(user: any) {
  try {
    const action = user.is_active ? '启用' : '禁用'
    await updateUser(user.id, { is_active: user.is_active })
    ElMessage.success(`${action}成功`)
  } catch (error: any) {
    // 恢复原状态
    user.is_active = !user.is_active
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

async function toggleUserStatus(user: any, val: boolean) {
  if (!val) {
    await ElMessageBox.confirm(
      `停用用户「${user.name}」后，该账号将无法登录。确定要停用吗？`,
      '确认停用',
      { type: 'warning', confirmButtonText: '确定停用', cancelButtonText: '取消' }
    )
  }
  try {
    const res = await updateUser(user.id, { is_active: val })
    if (res.code === 200) {
      ElMessage.success(val ? '账号已启用' : '账号已停用')
      fetchData()
    }
  } catch (error: any) {
    user.is_active = !val
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

async function deleteUser(user: any) {
  try {
    await ElMessageBox.confirm(
      `确定要删除用户「${user.name}」吗？此操作不可恢复！`,
      '删除确认',
      { type: 'error', confirmButtonText: '确定删除', cancelButtonText: '取消' }
    )

    const res = await batchOperation({
      user_ids: [user.id],
      action: 'delete'
    })
    if (res.code === 200) {
      ElMessage.success('用户已删除')
      fetchData()
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }
}

async function resetPassword(user: any) {
  try {
    await ElMessageBox.confirm(
      `确定要重置用户 "${user.name}" 的密码吗？重置后密码将恢复为默认密码。`,
      '密码重置',
      {
        confirmButtonText: '确定重置',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    const res = await batchOperation({
      user_ids: [user.id],
      action: 'reset_password'
    })

    if (res.code === 200) {
      ElMessage.success('密码重置成功，默认密码为 123456')
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '重置失败')
    }
  }
}

// 批量选择
function handleSelectionChange(selection: any[]) {
  selectedUsers.value = selection
}

function clearSelection() {
  tableRef.value?.clearSelection()
}

function checkSelectable(row: any) {
  return row.id !== currentUserId.value
}

function getRowClassName({ row }: { row: any }) {
  return row.role === 'admin' ? 'is-admin-row' : ''
}

// 批量启用
async function batchEnable() {
  const userIds = selectedUsers.value.map(u => u.id).filter(id => id !== currentUserId.value)
  if (userIds.length === 0) {
    ElMessage.warning('请选择要启用的用户（不能包含自己）')
    return
  }

  try {
    await ElMessageBox.confirm(
      `确定要启用选中的 ${userIds.length} 个用户吗？`,
      '批量启用',
      { type: 'success' }
    )

    const res = await batchOperation({ user_ids: userIds, action: 'enable' })
    if (res.code === 200) {
      ElMessage.success(res.message || '批量启用成功')
      clearSelection()
      fetchData()
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    }
  }
}

// 批量禁用
async function batchDisable() {
  const userIds = selectedUsers.value.map(u => u.id).filter(id => id !== currentUserId.value)
  if (userIds.length === 0) {
    ElMessage.warning('请选择要禁用的用户（不能包含自己）')
    return
  }

  try {
    await ElMessageBox.confirm(
      `确定要禁用选中的 ${userIds.length} 个用户吗？`,
      '批量禁用',
      { type: 'warning' }
    )

    const res = await batchOperation({ user_ids: userIds, action: 'disable' })
    if (res.code === 200) {
      ElMessage.success(res.message || '批量禁用成功')
      clearSelection()
      fetchData()
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    }
  }
}

// 批量重置密码
async function batchResetPassword() {
  const userIds = selectedUsers.value.map(u => u.id).filter(id => id !== currentUserId.value)
  if (userIds.length === 0) {
    ElMessage.warning('请选择要重置密码的用户（不能包含自己）')
    return
  }

  try {
    await ElMessageBox.confirm(
      `确定要重置选中的 ${userIds.length} 个用户的密码吗？密码将恢复为默认密码 123456。`,
      '批量重置密码',
      { type: 'warning' }
    )

    const res = await batchOperation({ user_ids: userIds, action: 'reset_password' })
    if (res.code === 200) {
      ElMessage.success(res.message || '批量重置密码成功')
      clearSelection()
      fetchData()
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    }
  }
}

// 批量删除
async function batchDelete() {
  const userIds = selectedUsers.value.map(u => u.id).filter(id => id !== currentUserId.value)
  if (userIds.length === 0) {
    ElMessage.warning('请选择要删除的用户（不能包含自己）')
    return
  }

  try {
    await ElMessageBox.confirm(
      `确定要删除选中的 ${userIds.length} 个用户吗？此操作不可恢复！`,
      '批量删除',
      { type: 'error' }
    )

    const res = await batchOperation({ user_ids: userIds, action: 'delete' })
    if (res.code === 200) {
      ElMessage.success(res.message || '批量删除成功')
      clearSelection()
      fetchData()
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    }
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped lang="scss">
.user-management {
  padding: 24px;
  min-height: calc(100vh - 120px);
  position: relative;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;

  .header-left {
    h2 {
      font-size: 26px;
      font-weight: 700;
      background: linear-gradient(135deg, #5a9ac4, #7aa8d4);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      margin: 0 0 6px;
    }
    p {
      color: #7a8b9a;
      margin: 0;
      font-size: 14px;
    }
  }

  .add-btn {
    padding: 12px 24px;
    border-radius: 11px !important;
  }
}

.el-card {
  border-radius: 18px !important;
  border: 1px solid rgba(122,168,212,0.22) !important;
  background: rgba(255,255,255,0.72) !important;
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122,168,212,0.10), 0 1px 3px rgba(0,0,0,0.04);
  transition: all 0.35s cubic-bezier(.4,0,.2,1);

  &:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 36px rgba(122,168,212,0.18), 0 4px 12px rgba(0,0,0,0.06);
    border-color: rgba(122,168,212,0.35) !important;
  }
}

.el-button--primary {
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
  border: none !important;
  border-radius: 11px !important;
  box-shadow: 0 4px 14px rgba(122,168,212,0.35);
  transition: all 0.3s ease;
  color: #fff !important;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(122,168,212,0.45);
  }
}

.filter-card {
  margin-bottom: 20px;

  :deep(.el-input__wrapper) {
    border-radius: 12px;
    box-shadow: 0 2px 10px rgba(122,168,212,0.12), 0 0 0 1px rgba(122,168,212,0.15);
    transition: all 0.3s ease;

    &:focus-within {
      box-shadow: 0 4px 16px rgba(122,168,212,0.25), 0 0 0 2px rgba(122,168,212,0.3);
    }
  }
}

.user-table-card {
  :deep(.el-card__body) {
    padding: 16px 20px;
  }

  .user-name-cell {
    display: flex;
    align-items: center;
    gap: 10px;

    .user-avatar {
      background: linear-gradient(135deg, #7aa8d4, #5a9ac4);
      color: #fff;
      font-size: 14px;
    }
  }
}

:deep(.el-table) {
  border-radius: 13px;
  overflow: hidden;

  th.el-table__cell {
    background: linear-gradient(135deg, #e8f0f8, #f0f6fc) !important;
    color: #4a6080;
    font-weight: 600;
  }

  .el-table__row {
    transition: background-color 0.25s ease;

    &:hover > td { background-color: rgba(122,168,212,0.06) !important; }
  }

  & tr.is-admin-row {
    background-color: #f5f7fa !important;
    opacity: 0.65;
    
    td {
      color: #b0b8c4 !important;
      cursor: not-allowed !important;
      position: relative;
      
      .el-button,
      .el-switch {
        pointer-events: none !important;
        opacity: 0.4 !important;
      }
    }
    
    &:hover > td { 
      background-color: #eff0f3 !important; 
    }
  }

  .el-button--primary.is-link,
  .el-button--primary.el-button--link,
  .el-button--link.el-button--primary {
    color: #fff !important;
    background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
    padding: 6px 12px;
    border-radius: 6px;
  }
}

.pagination {
  display: flex;
  justify-content: center;
  padding: 20px 0 10px;
}

:deep(.el-pagination) {
  .is-active {
    background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
    box-shadow: 0 3px 10px rgba(122,168,212,0.35);
  }
}

:deep(.el-dialog) {
  border-radius: 20px;
  border: 1px solid rgba(122,168,212,0.2);
  backdrop-filter: blur(30px);
  background: rgba(255,255,255,0.95);

  .el-dialog__header {
    border-bottom: 1px solid rgba(122,168,212,0.1);

    .el-dialog__title {
      color: #3a5070;
      font-weight: 700;
      font-size: 18px;
    }
  }

  .el-dialog__body { padding: 24px; }
}

.el-tag { border-radius: 8px !important; }

.batch-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4);
  border-radius: 16px;
  margin-bottom: 16px;
  animation: cardFadeIn 0.5s ease-out both;

  .selected-info {
    display: flex;
    align-items: center;
    gap: 8px;
    color: #fff;
    font-size: 14px;

    .el-icon { font-size: 16px; }

    .el-button {
      color: rgba(255,255,255,0.85);
      &:hover { color: #fff; }
    }
  }

  .action-buttons {
    display: flex;
    gap: 8px;

    .el-button {
      background: rgba(255,255,255,0.2);
      border: 1px solid rgba(255,255,255,0.3);
      color: #fff;
      border-radius: 8px !important;

      &:hover {
        background: rgba(255,255,255,0.32);
        transform: translateY(-1px);
      }

      .el-icon { margin-right: 4px; }
    }
  }
}

/* 管理员行不可操作提示 */
.admin-locked {
  font-size: 13px;
  color: #c0c4cc;
  cursor: not-allowed;
  background: #f5f7fa;
  padding: 4px 12px;
  border-radius: 6px;
}
.admin-badge { display: inline-block; }
.reset-btn {
  border: 1.5px solid #e6a23c !important;
  border-radius: 8px !important;
  padding: 8px 14px !important;
  color: #e6a23c !important;
  font-weight: 600 !important;
  background: rgba(230, 162, 60, 0.04) !important;

  &:hover {
    background: rgba(230, 162, 60, 0.12) !important;
    border-color: #c88a1f !important;
    color: #c88a1f !important;
  }
}

@keyframes cardFadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>