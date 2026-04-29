<template>
  <div class="recruitment-management">
    <div class="page-header">
      <h2>招新管理</h2>
      <el-button type="primary" @click="showCreateDialog = true" v-if="!isStudent">
        <el-icon><Plus /></el-icon>发布招新
      </el-button>
    </div>

    <!-- 筛选条件 -->
    <el-card class="filter-card" v-if="!isStudent">
      <el-form :inline="true" :model="filterParams">
        <el-form-item label="工作室">
          <el-select v-model="filterParams.studio_id" placeholder="请选择" clearable>
            <el-option v-for="s in myStudios" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filterParams.status" placeholder="请选择" clearable>
            <el-option label="草稿" value="draft" />
            <el-option label="开放报名" value="open" />
            <el-option label="报名截止" value="closed" />
            <el-option label="面试中" value="interviewing" />
            <el-option label="已完成" value="completed" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 招新列表 -->
    <el-table :data="tableData" stripe v-loading="loading">
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="studio_name" label="工作室" />
      <el-table-column prop="recruitment_count" label="招收人数" width="100" />
      <el-table-column prop="applicant_count" label="报名人数" width="100" />
      <el-table-column prop="start_time" label="报名开始" width="160">
        <template #default="{ row }">
          {{ formatDate(row.start_time) }}
        </template>
      </el-table-column>
      <el-table-column prop="end_time" label="报名截止" width="160">
        <template #default="{ row }">
          {{ formatDate(row.end_time) }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="280" v-if="!isStudent">
        <template #default="{ row }">
          <span class="action-buttons">
            <el-button size="small" class="action-btn" @click="viewApplicants(row)">查看报名</el-button>
            <el-button size="small" class="action-btn" @click="editRecruitment(row)">编辑</el-button>
            <el-button size="small" class="danger-btn" @click="handleDelete(row)">删除</el-button>
          </span>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="100" v-else>
        <template #default="{ row }">
          <el-button link type="primary" @click="applyToRecruitment(row)">报名</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <el-pagination
      class="pagination"
      background
      layout="total, prev, pager, next"
      :total="total"
      v-model:current-page="filterParams.page"
      :page-size="filterParams.size"
      @current-change="loadData"
    />

    <!-- 创建/编辑对话框 -->
    <el-dialog v-model="showCreateDialog" :title="editingRecruitment ? '编辑招新' : '发布招新'" width="600px">
      <el-form :model="formData" label-width="100px">
        <el-form-item label="所属工作室" required>
          <el-select v-model="formData.studio_id" placeholder="请选择工作室">
            <el-option v-for="s in myStudios" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="招新标题" required>
          <el-input v-model="formData.title" placeholder="请输入标题" />
        </el-form-item>
        <el-form-item label="招新描述">
          <el-input v-model="formData.description" type="textarea" rows="3" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="报名要求">
          <el-input v-model="formData.requirements" type="textarea" rows="3" placeholder="请输入要求" />
        </el-form-item>
        <el-form-item label="招收人数">
          <el-input-number v-model="formData.recruitment_count" :min="0" />
        </el-form-item>
        <el-form-item label="报名时间" required>
          <el-date-picker v-model="formData.start_time" type="datetime" placeholder="开始时间" style="width: 45%" />
          <span style="margin: 0 10px">至</span>
          <el-date-picker v-model="formData.end_time" type="datetime" placeholder="结束时间" style="width: 45%" />
        </el-form-item>
        <el-form-item label="面试时间">
          <el-date-picker v-model="formData.interview_time" type="datetime" placeholder="请选择" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="formData.status">
            <el-option label="草稿" value="draft" />
            <el-option label="开放报名" value="open" />
            <el-option label="报名截止" value="closed" />
            <el-option label="面试中" value="interviewing" />
            <el-option label="已完成" value="completed" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>

    <!-- 报名详情对话框 -->
    <el-dialog v-model="showApplicantDialog" title="报名详情" width="800px">
      <el-table :data="applicants" stripe>
        <el-table-column prop="name" label="姓名" />
        <el-table-column prop="student_id" label="学号" />
        <el-table-column prop="major" label="专业" />
        <el-table-column prop="phone" label="电话" />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="getApplicantStatusType(row.status)">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180">
          <template #default="{ row }">
            <el-button link type="primary" @click="showApplicantDetail(row)">详情</el-button>
            <el-button link type="success" @click="acceptApplicant(row)" v-if="row.status === 'pending'">录取</el-button>
            <el-button link type="danger" @click="rejectApplicant(row)" v-if="row.status === 'pending'">拒绝</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { getRecruitmentList, createRecruitment, updateRecruitment, deleteRecruitment, getApplicantList, updateApplicant } from '@/api/recruitment'
import { sendGroupMessage } from '@/api/announcement'
import { getMyStudios } from '@/api/studio'

const userStore = useUserStore()
const isStudent = computed(() => userStore.isStudent)

const loading = ref(false)
const tableData = ref<any[]>([])
const total = ref(0)
const myStudios = ref<any[]>([])

const filterParams = ref({
  studio_id: undefined as number | undefined,
  status: undefined as string | undefined,
  page: 1,
  size: 10
})

const showCreateDialog = ref(false)
const editingRecruitment = ref<any>(null)
const formData = ref({
  studio_id: undefined as number | undefined,
  title: '',
  description: '',
  requirements: '',
  recruitment_count: 0,
  start_time: '',
  end_time: '',
  interview_time: '',
  status: 'draft'
})

const showApplicantDialog = ref(false)
const currentRecruitmentId = ref<number>(0)
const applicants = ref<any[]>([])

onMounted(() => {
  loadMyStudios()
  loadData()
})

async function loadMyStudios() {
  try {
    const res = await getMyStudios()
    myStudios.value = res.data || []
  } catch (e) {
    console.error(e)
  }
}

async function loadData() {
  loading.value = true
  try {
    const res = await getRecruitmentList(filterParams.value)
    tableData.value = res.data?.items || []
    total.value = res.data?.total || 0
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function formatDate(date: string) {
  if (!date) return '-'
  return new Date(date).toLocaleString()
}

function getStatusType(status: string) {
  const typeMap: Record<string, string> = {
    draft: 'info',
    open: 'success',
    closed: 'warning',
    interviewing: 'primary',
    completed: ''
  }
  return typeMap[status] || 'info'
}

function getStatusText(status: string) {
  const textMap: Record<string, string> = {
    draft: '草稿',
    open: '开放报名',
    closed: '报名截止',
    interviewing: '面试中',
    completed: '已完成'
  }
  return textMap[status] || status
}

function getApplicantStatusType(status: string) {
  const typeMap: Record<string, string> = {
    pending: 'warning',
    interviewed: 'primary',
    accepted: 'success',
    rejected: 'danger'
  }
  return typeMap[status] || 'info'
}

function editRecruitment(row: any) {
  editingRecruitment.value = row
  formData.value = {
    studio_id: row.studio_id,
    title: row.title,
    description: row.description,
    requirements: row.requirements,
    recruitment_count: row.recruitment_count,
    start_time: row.start_time,
    end_time: row.end_time,
    interview_time: row.interview_time,
    status: row.status
  }
  showCreateDialog.value = true
}

async function submitForm() {
  try {
    if (editingRecruitment.value) {
      await updateRecruitment(editingRecruitment.value.id, formData.value)
      ElMessage.success('更新成功')
    } else {
      const res = await createRecruitment(formData.value)
      ElMessage.success('创建成功')
      // 发送通知给学生
      if (res.code === 200) {
        try {
          await sendGroupMessage({
            title: `【招新】${formData.value.title}`,
            content: `${formData.value.description || ''}\n\n招收人数：${formData.value.recruitment_count}人\n报名时间：${formData.value.start_time} 至 ${formData.value.end_time}`,
            type: 'notice'
          })
        } catch (e) {
          console.error('发送通知失败:', e)
        }
      }
    }
    showCreateDialog.value = false
    loadData()
  } catch (e) {
    console.error(e)
  }
}

async function handleDelete(row: any) {
  try {
    await ElMessageBox.confirm('确定要删除该招新吗？', '提示', { type: 'warning' })
    await deleteRecruitment(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

async function viewApplicants(row: any) {
  currentRecruitmentId.value = row.id
  try {
    const res = await getApplicantList(row.id)
    applicants.value = res.data?.items || []
    showApplicantDialog.value = true
  } catch (e) {
    console.error(e)
  }
}

function showApplicantDetail(row: any) {
  ElMessageBox.alert(
    `<p><strong>自我介绍：</strong>${row.self_introduction || '无'}</p>
     <p><strong>相关经历：</strong>${row.experience || '无'}</p>
     <p><strong>面试评分：</strong>${row.interview_score || '未评分'}</p>
     <p><strong>面试反馈：</strong>${row.interview_feedback || '无'}</p>`,
    '报名详情',
    { dangerouslyUseHTMLString: true }
  )
}

async function acceptApplicant(row: any) {
  try {
    await updateApplicant(row.id, { status: 'accepted' })
    ElMessage.success('已录取')
    viewApplicants({ id: currentRecruitmentId.value })
  } catch (e) {
    console.error(e)
  }
}

async function rejectApplicant(row: any) {
  try {
    await updateApplicant(row.id, { status: 'rejected' })
    ElMessage.success('已拒绝')
    viewApplicants({ id: currentRecruitmentId.value })
  } catch (e) {
    console.error(e)
  }
}

async function applyToRecruitment(row: any) {
  try {
    await ElMessageBox.confirm('确定要报名该招新吗？', '提示', { type: 'info' })
    const res = await import('@/api/recruitment').then(m => m.createApplicant({
      recruitment_id: row.id
    }))
    ElMessage.success('报名成功')
    loadData()
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}
</script>

<style scoped lang="scss">
.recruitment-management {
  padding: 24px;
  min-height: calc(100vh - 120px);
  position: relative;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;

  h2 {
    font-size: 26px;
    font-weight: 700;
    background: linear-gradient(135deg, #5a9ac4, #7aa8d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 6px;
  }

  p { color: #7a8b9a; margin: 0; font-size: 14px; }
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
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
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
  .el-dialog__footer { padding: 16px 24px; border-top: 1px solid rgba(122,168,212,0.08); }
}

.el-tag { border-radius: 8px !important; }

.action-buttons {
  display: flex;
  align-items: center;
  gap: 8px;
}

.action-btn {
  color: #fff !important;
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
  border: none !important;
  border-radius: 6px !important;
  padding: 6px 14px !important;
  font-size: 13px !important;
}

.danger-btn {
  color: #fff !important;
  background: #f56c6c !important;
  border: none !important;
  border-radius: 6px !important;
  padding: 6px 14px !important;
  font-size: 13px !important;
}

@keyframes cardFadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>