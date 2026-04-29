<template>
  <div class="studio-management">
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h2>工作室管理</h2>
          <p>管理和查看所有工作室信息</p>
        </div>
        <el-button type="primary" @click="showCreateDialog" class="create-btn">
          <el-icon><Plus /></el-icon>创建工作室
        </el-button>
      </div>
    </div>

    <el-tabs v-model="activeTab" @tab-change="fetchData" class="studio-tabs">
      <el-tab-pane label="我的工作室" name="my" />
      <el-tab-pane label="所有工作室" name="all" />
    </el-tabs>

    <div class="studio-grid" v-loading="loading">
      <el-empty v-if="!loading && studios.length === 0" description="暂无工作室" />

      <el-card v-for="studio in studios" :key="studio.id" class="studio-card" shadow="hover">
        <div class="card-banner" :style="{ background: getGradient(studio.major) }">
          <div class="studio-icon"><el-icon><School /></el-icon></div>
          <el-tag class="status-tag" :type="studio.status === 'active' ? 'success' : 'info'">
            {{ getStudioStatusText(studio.status) }}
          </el-tag>
        </div>
        <div class="card-body">
          <h3 class="studio-name">{{ studio.name }}</h3>
          <el-tag size="small" type="info" class="major-tag">{{ studio.major }}</el-tag>
          <div class="studio-stats">
            <div class="stat-item"><el-icon><User /></el-icon><span>{{ studio.member_count || 0 }} 名成员</span></div>
            <div class="stat-item"><el-icon><Folder /></el-icon><span>{{ studio.project_count || 0 }} 个项目</span></div>
          </div>
          <p class="studio-desc" v-if="studio.description">{{ studio.description }}</p>
          <div class="card-actions">
            <el-button type="primary" plain class="member-btn" @click="viewMembers(studio)"><el-icon><User /></el-icon>成员管理</el-button>
            <el-button v-if="canEditStudio(studio)" plain @click="editStudio(studio)"><el-icon><Edit /></el-icon>编辑</el-button>
          </div>
        </div>
      </el-card>
    </div>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑工作室' : '创建工作室'" width="550px" class="studio-dialog">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
        <el-form-item label="工作室名称" prop="name"><el-input v-model="form.name" placeholder="请输入工作室名称" /></el-form-item>
        <el-form-item label="所属专业" prop="major">
          <el-select v-model="form.major" placeholder="请选择专业" style="width: 100%">
            <el-option label="人工智能" value="人工智能" /><el-option label="软件工程" value="软件工程" />
            <el-option label="数据科学" value="数据科学" /><el-option label="网络安全" value="网络安全" />
            <el-option label="云计算" value="云计算" />
          </el-select>
        </el-form-item>
        <el-form-item label="工作室描述"><el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入工作室描述" /></el-form-item>
        <el-form-item label="状态" v-if="isEdit">
          <el-radio-group v-model="form.status"><el-radio label="active">运行中</el-radio><el-radio label="inactive">已停用</el-radio></el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false" class="cancel-btn">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitForm">{{ isEdit ? '保存修改' : '创建工作室' }}</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="membersDialogVisible" title="成员管理" width="700px" class="members-dialog">
      <el-table :data="members" v-loading="membersLoading" stripe>
        <el-table-column prop="student_id" label="学号" width="150" />
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="role" label="身份" width="100">
          <template #default="{ row }"><el-tag size="small" :type="row.role === 'teacher' ? 'warning' : 'success'">{{ row.role === 'teacher' ? '教师' : '学生' }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="{ row }"><el-tag :type="getStatusType(row.status)" size="small">{{ getStatusText(row.status) }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="created_at" label="申请时间" width="180">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { getMyStudios, getTeacherStudios, createStudio, updateStudio, getStudioMembers, getStudioDetail, getPublicStudioList } from '@/api/studio'
import { ElMessage, FormInstance, FormRules } from 'element-plus'
import { Plus, User, Folder, School, Edit } from '@element-plus/icons-vue'

const userStore = useUserStore()
const loading = ref(false); const submitting = ref(false)
const activeTab = ref('my'); const studios = ref<any[]>([])
const dialogVisible = ref(false); const isEdit = ref(false); const editingStudio = ref<any>(null)
const membersDialogVisible = ref(false); const membersLoading = ref(false); const members = ref<any[]>([])
const formRef = ref<FormInstance>()
const form = reactive({ name: '', major: '', description: '', status: 'active' })
const rules: FormRules = { name: [{ required: true, message: '请输入工作室名称', trigger: 'blur' }], major: [{ required: true, message: '请输入所属专业', trigger: 'blur' }] }

const gradients: Record<string, string> = {
  '人工智能': 'linear-gradient(135deg, #7aa8d4 0%, #5a9ac4 100%)',
  '软件工程': 'linear-gradient(135deg, #67c23a 0%, #85ce61 100%)',
  '数据科学': 'linear-gradient(135deg, #e6a23c 0%, #f0c8a8 100%)',
  '网络安全': 'linear-gradient(135deg, #f56c6c 0%, #e8886a 100%)',
  '云计算': 'linear-gradient(135deg, #9c7bc8 0%, #7a8b9a 100%)',
  '默认': 'linear-gradient(135deg, #7aa8d4 0%, #5a9ac4 100%)'
}
function getGradient(major: string) { return gradients[major] || gradients['默认'] }
function formatDate(dateStr: string) { if (!dateStr) return ''; return new Date(dateStr).toLocaleDateString('zh-CN') }
function getStatusType(status: string) { return status === 'approved' ? 'success' : status === 'pending' ? 'warning' : 'danger' }
function getStatusText(status: string) { return status === 'approved' ? '已通过' : status === 'pending' ? '待审核' : '已拒绝' }
function getStudioStatusText(status: string | undefined) { 
  if (!status) return '未知'
  return status === 'active' ? '运行中' : '已停用'
}
// 检查用户是否有权限编辑工作室（管理员可编辑所有，教师只能编辑自己的）
function canEditStudio(studio: any) {
  if (userStore.isAdmin) return true
  if (userStore.isTeacher) return studio.teacher_id === userStore.userInfo?.id
  return false
}

async function fetchData() {
  loading.value = true
  try {
    if (activeTab.value === 'all') {
      // 所有工作室 - 管理员看到所有，教师只能看到自己的
      const res: any = await getTeacherStudios()
      if (res && res.code === 200) {
        studios.value = res.data || []
        for (const studio of studios.value) await fetchStudioStats(studio)
      } else {
        console.warn('获取工作室列表返回:', res)
        studios.value = []
      }
    } else {
      // 我的工作室
      const res: any = await getMyStudios()
      if (res && res.code === 200) {
        studios.value = res.data || []
        for (const studio of studios.value) await fetchStudioStats(studio)
      } else {
        console.warn('获取我的工作室返回:', res)
        studios.value = []
      }
    }
  } catch (error) {
    console.error('获取工作室列表失败', error)
    studios.value = []
  }
  finally { loading.value = false }
}
async function fetchStudioStats(studio: any) {
  try {
    const membersRes = await getStudioMembers(studio.id, { size: 1 })
    if (membersRes.code === 200) studio.member_count = membersRes.data?.total || 0
    const detailRes = await getStudioDetail(studio.id)
    if (detailRes.code === 200 && detailRes.data) studio.project_count = detailRes.data.project_count || 0
  } catch (e) { console.error(e) }
}
function showCreateDialog() { isEdit.value = false; editingStudio.value = null; form.name = ''; form.major = ''; form.description = ''; form.status = 'active'; dialogVisible.value = true }
function editStudio(studio: any) {
  isEdit.value = true; editingStudio.value = studio
  form.name = studio.name; form.major = studio.major; form.description = studio.description || ''; form.status = studio.status || 'active'; dialogVisible.value = true
}
async function submitForm() {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return; submitting.value = true
    try {
      if (isEdit.value && editingStudio.value) { const res = await updateStudio(editingStudio.value.id, form); if (res.code === 200) ElMessage.success('工作室已更新') }
      else { const res = await createStudio(form); if (res.code === 200) ElMessage.success('工作室已创建') }
      dialogVisible.value = false; fetchData()
    } catch (error: any) { ElMessage.error(error.message || '操作失败') }
    finally { submitting.value = false }
  })
}
async function viewMembers(studio: any) {
  membersDialogVisible.value = true; membersLoading.value = true; members.value = []
  try { const res = await getStudioMembers(studio.id, { size: 100 }); if (res.code === 200) members.value = res.data?.items || [] }
  catch (error) { console.error('获取成员列表失败', error) }
  finally { membersLoading.value = false }
}
onMounted(() => fetchData())
</script>

<style scoped lang="scss">
.studio-management {
  padding: 24px; min-height: calc(100vh - 120px); position: relative;
  .page-header {
    display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 24px;
    .header-content {
      display: flex;
      justify-content: space-between;
      align-items: center;
      width: 100%;
    }
    .header-left {
      h2 {
        font-size: 26px; font-weight: 700;
        background: linear-gradient(135deg, #5a9ac4, #7aa8d4);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0 0 6px;
      }
      p { color: #7a8b9a; margin: 0; font-size: 14px; }
    }
    .create-btn { 
      border-radius: 11px !important; 
      padding: 10px 24px !important;
      font-weight: 600 !important;
      box-shadow: 0 4px 14px rgba(122,168,212,0.35) !important;

      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(122,168,212,0.45) !important;
      }
    }
  }
}

.studio-tabs {
  margin-bottom: 20px;
  :deep(.el-tabs__header) { margin-bottom: 20px; }
  :deep(.el-tabs__item) { font-size: 15px; &.is-active { font-weight: 600; color: #5a9ac4; } }
  :deep(.el-tabs__active-bar) { height: 3px; border-radius: 2px; background: linear-gradient(90deg, #7aa8d4, #a8c8e8); }
}

.studio-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 20px; }

.studio-card {
  border-radius: 18px !important; border: 1px solid rgba(122,168,212,0.22) !important;
  background: rgba(255,255,255,0.72) !important; backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122,168,212,0.10), 0 1px 3px rgba(0,0,0,0.04);
  transition: all 0.35s cubic-bezier(.4,0,.2,1);
  overflow: hidden;
  &:hover { transform: translateY(-6px); box-shadow: 0 12px 36px rgba(122,168,212,0.18); border-color: rgba(122,168,212,0.35) !important; }

  .card-banner {
    height: 100px; display: flex; align-items: center; justify-content: center; position: relative;
    .studio-icon {
      width: 56px; height: 56px; background: rgba(255,255,255,0.95); border-radius: 14px;
      display: flex; align-items: center; justify-content: center;
      .el-icon { font-size: 28px; color: #7aa8d4; }
    }
    .status-tag { position: absolute; top: 12px; right: 12px; border-radius: 8px !important; }
  }

  .card-body { padding: 20px;
    .studio-name { font-size: 18px; font-weight: 600; color: #3a5570; margin: 0 0 8px; }
    .major-tag { margin-bottom: 16px; border-radius: 8px !important; }
    .studio-stats {
      display: flex; gap: 24px; margin-bottom: 12px; padding-bottom: 12px;
      border-bottom: 1px solid rgba(122,168,212,0.12);
      .stat-item { display: flex; align-items: center; gap: 6px; font-size: 13px; color: #5a6a7a; .el-icon { color: #7aa8d4; } }
    }
    .studio-desc { font-size: 13px; color: #7a8b9a; margin: 0 0 16px; line-height: 1.6; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
    .card-actions { display: flex; gap: 10px;
      .el-button { flex: 1; border-radius: 10px !important; }
      .member-btn {
        /* 确保文字颜色可见 */
        color: #5a9ac4 !important;
        border: 1.5px solid rgba(122,168,212,0.45) !important;
        font-weight: 600 !important;
        background: rgba(122,168,212,0.04) !important;

        &:hover {
          background: rgba(122,168,212,0.12) !important;
          color: #3d6a8c !important;
          border-color: #7aa8d4 !important;
        }
      }
    }
  }
}

.el-button--primary {
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important; border: none !important;
  border-radius: 11px !important; box-shadow: 0 4px 14px rgba(122,168,212,0.35);
  color: #fff !important;
  &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(122,168,212,0.45); }
}

:deep(.el-dialog) {
  border-radius: 20px; backdrop-filter: blur(30px);
  background: rgba(255,255,255,0.95); border: 1px solid rgba(122,168,212,0.2);
  .el-dialog__header { border-bottom: 1px solid rgba(122,168,212,0.1); .el-dialog__title { color: #3a5070; font-weight: 700; font-size: 18px; } }
  .el-dialog__body { padding: 24px; }
}

.cancel-btn {
  border-radius: 10px !important;
  padding: 10px 20px !important;
  border: 1.5px solid #dcdfe6 !important;
  
  &:hover {
    color: #5a9ac4 !important;
    border-color: #7aa8d4 !important;
    background: rgba(122,168,212,0.06) !important;
  }
}

:deep(.el-input__wrapper), :deep(.el-select .el-input__wrapper) {
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(122,168,212,0.12), 0 0 0 1px rgba(122,168,212,0.15);
  transition: all 0.3s ease;
  &:focus-within { box-shadow: 0 4px 16px rgba(122,168,212,0.25), 0 0 0 2px rgba(122,168,212,0.3); }
}

.el-tag { border-radius: 8px !important; }

@keyframes cardFadeIn { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }
.studio-card { animation: cardFadeIn 0.5s ease-out both; }
</style>
