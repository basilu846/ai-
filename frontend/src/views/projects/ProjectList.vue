<template>
  <div class="project-list">
    <div class="page-header">
      <div class="header-left">
        <h2>项目管理</h2>
        <p>查看和管理所有项目进度与详情</p>
      </div>
      <div class="header-actions">
        <el-select v-model="filterStatus" placeholder="项目状态" clearable style="width: 150px" @change="fetchData" class="status-select">
          <el-option label="全部" value="" /><el-option label="未开始" value="not_started" />
          <el-option label="进行中" value="ongoing" /><el-option label="已完成" value="done" /><el-option label="已归档" value="archived" />
        </el-select>
        <el-button type="primary" @click="showCreateDialog" v-if="!userStore.isStudent">创建项目</el-button>
      </div>
    </div>

    <div class="project-grid" v-loading="loading">
      <el-empty v-if="!loading && projects.length === 0" description="暂无项目" />
      <div v-for="project in projects" :key="project.id" class="project-card" @click="viewDetail(project)">
        <el-card shadow="hover">
        <template #header>
          <div class="card-header">
            <span class="project-name">{{ project.name }}</span>
            <el-tag size="small" :type="getTypeType(project.type)" class="type-tag">{{ getTypeText(project.type) }}</el-tag>
          </div>
        </template>
        <div class="project-info">
          <p><strong>工作室：</strong>{{ project.studio_name }}</p>
          <p><strong>负责人：</strong>{{ project.leader_name }}</p>
          <p><strong>成员：</strong>{{ project.member_count }}人 | <strong>任务：</strong>{{ project.task_count }}个</p>
        </div>
        <div class="project-progress">
          <div class="progress-header"><span>项目进度</span><span>{{ project.progress }}%</span></div>
          <el-progress :percentage="project.progress" :stroke-width="10" />
        </div>
        <div class="project-footer">
          <el-tag :type="getStatusType(project.status)" class="status-tag">{{ getStatusText(project.status) }}</el-tag>
          <span class="date">{{ project.start_date }} ~ {{ project.end_date }}</span>
        </div>
        </el-card>
      </div>
    </div>

    <div class="pagination" v-if="total > 0">
      <el-pagination v-model:current-page="page" v-model:page-size="size" :total="total" :page-sizes="[12,24,36]"
        layout="total, sizes, prev, pager, next" @size-change="fetchData" @current-change="fetchData" />
    </div>

    <el-dialog v-model="createDialogVisible" title="创建项目" width="600px" class="create-dialog">
      <el-form ref="createFormRef" :model="createForm" :rules="createRules" label-width="100px">
        <el-form-item label="项目名称" prop="name"><el-input v-model="createForm.name" placeholder="请输入项目名称" /></el-form-item>
        <el-form-item label="所属工作室" prop="studio_id">
          <el-select v-model="createForm.studio_id" placeholder="请选择工作室" style="width: 100%">
            <el-option v-for="studio in myStudios" :key="studio.id" :label="studio.name" :value="studio.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="项目类型" prop="type">
          <el-radio-group v-model="createForm.type"><el-radio label="self_research">自研项目</el-radio><el-radio label="enterprise">校企合作</el-radio></el-radio-group>
        </el-form-item>
        <el-form-item label="项目负责人" prop="leader_id">
          <el-select v-model="createForm.leader_id" placeholder="请选择负责人" style="width: 100%">
            <el-option v-for="member in studioMembers" :key="member.user_id" :label="member.name" :value="member.user_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始日期" prop="start_date"><el-date-picker v-model="createForm.start_date" type="date" placeholder="选择日期" style="width:100%" format="YYYY-MM-DD" value-format="YYYY-MM-DD" /></el-form-item>
        <el-form-item label="结束日期" prop="end_date"><el-date-picker v-model="createForm.end_date" type="date" placeholder="选择日期" style="width:100%" format="YYYY-MM-DD" value-format="YYYY-MM-DD" /></el-form-item>
        <el-form-item label="项目描述"><el-input v-model="createForm.description" type="textarea" :rows="3" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitCreate">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { getProjectList, createProject } from '@/api/project'
import { getMyStudios, getStudioMembers } from '@/api/studio'
import { ElMessage, FormInstance, FormRules } from 'element-plus'

const router = useRouter(); const route = useRoute(); const userStore = useUserStore()
const loading = ref(false); const filterStatus = ref(''); const page = ref(1); const size = ref(12); const total = ref(0); const projects = ref<any[]>([])
const createDialogVisible = ref(false); const submitting = ref(false); const createFormRef = ref<FormInstance>(); const myStudios = ref<any[]>([]); const studioMembers = ref<any[]>([])

const createForm = reactive({ name: '', studio_id: null as number | null, type: 'self_research', leader_id: null as number | null, start_date: '', end_date: '', description: '', member_ids: [] as number[] })
const createRules: FormRules = { name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }], studio_id: [{ required: true, message: '请选择工作室', trigger: 'change' }], leader_id: [{ required: true, message: '请选择负责人', trigger: 'change' }] }

async function fetchData() {
  loading.value = true
  try {
    const res = await getProjectList({ page: page.value, size: size.value, status: filterStatus.value || undefined, studio_id: route.query.studio_id as any })
    console.log('项目列表响应:', res)
    if (res.code === 200) { 
      projects.value = res.data?.items || []; 
      total.value = res.data?.total || 0
      console.log('已加载项目:', projects.value.length)
    }
  } catch (error) { console.error('获取项目列表失败', error) } finally { loading.value = false }
}
async function fetchMyStudios() { const res = await getMyStudios(); if (res.code === 200) myStudios.value = res.data || [] }
async function fetchStudioMembers(studioId: number) { const res = await getStudioMembers(studioId); if (res.code === 200) studioMembers.value = res.data?.items || [] }

function showCreateDialog() { createForm.name = ''; createForm.studio_id = null; createForm.type = 'self_research'; createForm.leader_id = null; createForm.start_date = ''; createForm.end_date = ''; createForm.description = ''; createDialogVisible.value = true }
async function submitCreate() {
  if (!createFormRef.value) return
  await createFormRef.value.validate(async (valid) => {
    if (!valid) return; submitting.value = true
    try {
      const res = await createProject({ name: createForm.name, studio_id: createForm.studio_id!, type: createForm.type as any, leader_id: createForm.leader_id!, member_ids: createForm.member_ids, start_date: createForm.start_date || undefined, end_date: createForm.end_date || undefined, description: createForm.description || undefined })
      if (res.code === 200) { ElMessage.success('项目创建成功'); createDialogVisible.value = false; fetchData() }
    } catch (error: any) { ElMessage.error(error.message || '创建失败') } finally { submitting.value = false }
  })
}
function viewDetail(project: any) { 
  console.log('点击项目:', project.id, project.name)
  router.push(`/projects/${project.id}`)
}
function getTypeType(type: string) { return type === 'enterprise' ? 'success' : '' }
function getTypeText(type: string) { return type === 'enterprise' ? '校企合作' : '自研' }
function getStatusType(status: string) { const m: Record<string,string> = { not_started:'info', ongoing:'primary', done:'success', archived:'warning' }; return m[status]||'info' }
function getStatusText(status: string) { const m: Record<string,string> = { not_started:'未开始', ongoing:'进行中', done:'已完成', archived:'已归档' }; return m[status]||status }
watch(() => createForm.studio_id, (newVal) => { if (newVal) fetchStudioMembers(newVal) })
onMounted(() => { fetchData(); if (!userStore.isStudent) fetchMyStudios() })
</script>

<style scoped lang="scss">
.project-list {
  padding: 24px; min-height: calc(100vh - 120px); position: relative;
  .page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;
    .header-left { h2 { font-size: 26px; font-weight: 700; background: linear-gradient(135deg, #5a9ac4, #7aa8d4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0 0 6px; } p { color: #7a8b9a; margin: 0; font-size: 14px; } }
    .header-actions { display: flex; gap: 10px; align-items: center; .status-select { border-radius: 10px !important; } }
  }
  .project-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(350px, 1fr)); gap: 20px; }
  .project-card {
    cursor: pointer; border-radius: 18px !important;
    background: rgba(255,255,255,0.72) !important; backdrop-filter: blur(20px);
    box-shadow: 0 4px 24px rgba(122,168,212,0.10), 0 1px 3px rgba(0,0,0,0.04);
    transition: all 0.35s cubic-bezier(.4,0,.2,1); animation: cardFadeIn 0.5s ease-out both;
    &:hover { transform: translateY(-4px); box-shadow: 0 12px 36px rgba(122,168,212,0.18); border-color: rgba(122,168,212,0.35) !important; }
    
    :deep(.el-card) {
      border-radius: 18px !important;
      border: 1px solid rgba(122,168,212,0.22) !important;
    }

    .card-header { display: flex; justify-content: space-between; align-items: center;
      .project-name { font-size: 17px; font-weight: 600; color: #3a5070; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 75%; }
      .type-tag { border-radius: 8px !important; }
    }
    .project-info { p { margin: 8px 0; color: #5a6a7a; font-size: 14px; strong { color: #4a6080; } } }
    .project-progress { margin: 14px 0;
      .progress-header { display: flex; justify-content: space-between; margin-bottom: 6px; font-size: 13px; color: #7a8b9a; }
    }
    .project-footer { display: flex; justify-content: space-between; align-items: center;
      .status-tag { border-radius: 8px !important; }
      .date { font-size: 12px; color: #94b4c4; }
    }
  }

  .pagination { display: flex; justify-content: center; padding: 28px 0;
    :deep(.el-pagination .is-active) { background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important; box-shadow: 0 3px 10px rgba(122,168,212,0.35); border-radius: 9px; }
  }
}

.el-button--primary {
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important; border: none !important;
  border-radius: 11px !important; box-shadow: 0 4px 14px rgba(122,168,212,0.35);
  color: #fff !important;
  &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(122,168,212,0.45); }
}

.create-dialog {
  :deep(.el-dialog) { border-radius: 20px; backdrop-filter: blur(30px); background: rgba(255,255,255,0.95); border: 1px solid rgba(122,168,212,0.2); }
  :deep(.el-input__wrapper), :deep(.el-select .el-input__wrapper) {
    border-radius: 12px; box-shadow: 0 2px 10px rgba(122,168,212,0.12), 0 0 0 1px rgba(122,168,212,0.15);
    &:focus-within { box-shadow: 0 4px 16px rgba(122,168,212,0.25), 0 0 0 2px rgba(122,168,212,0.3); }
  }
}

.el-tag { border-radius: 8px !important; }

@keyframes cardFadeIn { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }
</style>
