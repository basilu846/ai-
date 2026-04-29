<template>
  <div class="competition-management">
    <div class="page-header">
      <h2>竞赛管理</h2>
      <el-button type="primary" @click="showCreateDialog = true" v-if="!isStudent">
        <el-icon><Plus /></el-icon>创建竞赛
      </el-button>
    </div>

    <!-- 筛选 -->
    <el-card class="filter-card">
      <el-form :inline="true" :model="filterParams">
        <el-form-item label="竞赛级别">
          <el-select v-model="filterParams.level" placeholder="请选择" clearable>
            <el-option label="校级" value="school" />
            <el-option label="市级" value="city" />
            <el-option label="省级" value="provincial" />
            <el-option label="国家级" value="national" />
            <el-option label="国际级" value="international" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filterParams.status" placeholder="请选择" clearable>
            <el-option label="草稿" value="draft" />
            <el-option label="报名中" value="registration" />
            <el-option label="进行中" value="ongoing" />
            <el-option label="已结束" value="completed" />
            <el-option label="已归档" value="archived" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 竞赛列表 -->
    <el-table :data="tableData" stripe v-loading="loading">
      <el-table-column prop="name" label="竞赛名称" />
      <el-table-column prop="studio_name" label="所属工作室" />
      <el-table-column prop="level" label="级别" width="100">
        <template #default="{ row }">
          <el-tag size="small">{{ getLevelText(row.level) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="team_count" label="队伍数" width="80" />
      <el-table-column prop="registration_deadline" label="报名截止" width="160">
        <template #default="{ row }">
          {{ formatDate(row.registration_deadline) }}
        </template>
      </el-table-column>
      <el-table-column prop="contest_time" label="竞赛时间" width="160">
        <template #default="{ row }">
          {{ formatDate(row.contest_time) }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="280">
        <template #default="{ row }">
          <span class="action-buttons">
            <el-button size="small" class="action-btn" @click="viewDetail(row)">详情</el-button>
            <el-button size="small" class="action-btn" @click="manageTeams(row)" v-if="!isStudent">队伍</el-button>
            <el-button size="small" class="action-btn" @click="joinTeam(row)" v-if="isStudent && row.status === 'registration'">加入/创建</el-button>
            <el-button size="small" class="action-btn" @click="editCompetition(row)" v-if="!isStudent">编辑</el-button>
          </span>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination class="pagination" background layout="total, prev, pager, next"
      :total="total" v-model:current-page="filterParams.page" :page-size="filterParams.size" @current-change="loadData" />

    <!-- 创建/编辑对话框 -->
    <el-dialog v-model="showCreateDialog" :title="editingCompetition ? '编辑竞赛' : '创建竞赛'" width="600px">
      <el-form :model="formData" label-width="100px">
        <el-form-item label="所属工作室" required>
          <el-select v-model="formData.studio_id" placeholder="请选择">
            <el-option v-for="s in myStudios" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="竞赛名称" required>
          <el-input v-model="formData.name" />
        </el-form-item>
        <el-form-item label="级别">
          <el-select v-model="formData.level">
            <el-option label="校级" value="school" />
            <el-option label="市级" value="city" />
            <el-option label="省级" value="provincial" />
            <el-option label="国家级" value="national" />
            <el-option label="国际级" value="international" />
          </el-select>
        </el-form-item>
        <el-form-item label="主办单位">
          <el-input v-model="formData.organizer" />
        </el-form-item>
        <el-form-item label="报名截止">
          <el-date-picker v-model="formData.registration_deadline" type="datetime" />
        </el-form-item>
        <el-form-item label="竞赛时间">
          <el-date-picker v-model="formData.contest_time" type="datetime" />
        </el-form-item>
        <el-form-item label="竞赛描述">
          <el-input v-model="formData.description" type="textarea" rows="3" />
        </el-form-item>
        <el-form-item label="参赛要求">
          <el-input v-model="formData.requirements" type="textarea" rows="2" />
        </el-form-item>
        <el-form-item label="获奖等级">
          <el-input v-model="formData.award_level" placeholder="如: 一等奖、二等奖" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="formData.status">
            <el-option label="草稿" value="draft" />
            <el-option label="报名中" value="registration" />
            <el-option label="进行中" value="ongoing" />
            <el-option label="已结束" value="completed" />
            <el-option label="已归档" value="archived" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="showDetailDialog" title="竞赛详情" width="700px">
      <div class="detail-content" v-if="currentCompetition">
        <h2>{{ currentCompetition.name }}</h2>
        <div class="detail-meta">
          <el-tag>{{ getLevelText(currentCompetition.level) }}</el-tag>
          <el-tag :type="getStatusType(currentCompetition.status)">{{ getStatusText(currentCompetition.status) }}</el-tag>
          <span>{{ currentCompetition.studio_name }}</span>
        </div>
        <div class="detail-section" v-if="currentCompetition.organizer">
          <h4>主办单位</h4>
          <p>{{ currentCompetition.organizer }}</p>
        </div>
        <div class="detail-section">
          <h4>时间安排</h4>
          <p>报名截止: {{ formatDate(currentCompetition.registration_deadline) }}</p>
          <p>竞赛时间: {{ formatDate(currentCompetition.contest_time) }}</p>
        </div>
        <div class="detail-section" v-if="currentCompetition.description">
          <h4>竞赛描述</h4>
          <p>{{ currentCompetition.description }}</p>
        </div>
        <div class="detail-section" v-if="currentCompetition.requirements">
          <h4>参赛要求</h4>
          <p>{{ currentCompetition.requirements }}</p>
        </div>
        <div class="detail-section" v-if="currentCompetition.award_level">
          <h4>获奖等级</h4>
          <p>{{ currentCompetition.award_level }}</p>
        </div>
      </div>
      <template #footer>
        <el-button @click="showDetailDialog = false">关闭</el-button>
        <el-button type="primary" @click="manageTeams(currentCompetition)" v-if="!isStudent">管理队伍</el-button>
      </template>
    </el-dialog>

    <!-- 队伍管理对话框 -->
    <el-dialog v-model="showTeamDialog" title="队伍管理" width="900px">
      <el-button type="primary" size="small" @click="showCreateTeamDialog = true" style="margin-bottom: 15px">
        创建队伍
      </el-button>
      <el-table :data="teams" stripe>
        <el-table-column prop="name" label="团队名称" />
        <el-table-column prop="leader_name" label="负责人" />
        <el-table-column prop="member_count" label="人数" width="80" />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="award_result" label="获奖结果" />
        <el-table-column prop="rank" label="排名" width="80" />
        <el-table-column label="操作" width="180">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="viewProgress(row)">进度</el-button>
            <el-button link type="success" size="small" @click="setAward(row)">设置奖项</el-button>
            <el-button link type="danger" size="small" @click="deleteTeam(row)">删除</el-button>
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
import { getCompetitionList, createCompetition, updateCompetition, deleteCompetition, getCompetition, getTeamList, createTeam, updateTeam, deleteTeam as deleteTeamApi } from '@/api/competition'
import { sendGroupMessage } from '@/api/announcement'
import { getMyStudios } from '@/api/studio'

const userStore = useUserStore()
const isStudent = computed(() => userStore.isStudent)

const loading = ref(false)
const tableData = ref<any[]>([])
const total = ref(0)
const myStudios = ref<any[]>([])

const filterParams = ref({
  level: undefined as string | undefined,
  status: undefined as string | undefined,
  page: 1,
  size: 10
})

const showCreateDialog = ref(false)
const editingCompetition = ref<any>(null)
const formData = ref({
  studio_id: undefined as number | undefined,
  name: '',
  level: 'school',
  organizer: '',
  registration_deadline: '',
  contest_time: '',
  description: '',
  requirements: '',
  award_level: '',
  status: 'draft'
})

const showDetailDialog = ref(false)
const currentCompetition = ref<any>(null)

const showTeamDialog = ref(false)
const currentCompetitionId = ref<number>(0)
const teams = ref<any[]>([])
const showCreateTeamDialog = ref(false)

onMounted(() => {
  loadMyStudios()
  loadData()
})

async function loadMyStudios() {
  try {
    const res = await getMyStudios()
    myStudios.value = res.data || []
  } catch (e) { console.error(e) }
}

async function loadData() {
  loading.value = true
  try {
    const res = await getCompetitionList(filterParams.value)
    tableData.value = res.data?.items || []
    total.value = res.data?.total || 0
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

function formatDate(date: string) {
  return date ? new Date(date).toLocaleString() : '-'
}

function getLevelText(level: string) {
  const map: Record<string, string> = { school: '校级', city: '市级', provincial: '省级', national: '国家级', international: '国际级' }
  return map[level] || level
}

function getStatusType(status: string) {
  const map: Record<string, string> = { draft: 'info', registration: 'success', ongoing: 'primary', completed: 'warning', archived: '' }
  return map[status] || 'info'
}

function getStatusText(status: string) {
  const map: Record<string, string> = { draft: '草稿', registration: '报名中', ongoing: '进行中', completed: '已结束', archived: '已归档' }
  return map[status] || status
}

async function viewDetail(row: any) {
  try {
    const res = await getCompetition(row.id)
    currentCompetition.value = res.data
    showDetailDialog.value = true
  } catch (e) { console.error(e) }
}

function editCompetition(row: any) {
  editingCompetition.value = row
  formData.value = {
    studio_id: row.studio_id, name: row.name, level: row.level, organizer: row.organizer,
    registration_deadline: row.registration_deadline, contest_time: row.contest_time,
    description: row.description, requirements: row.requirements, award_level: row.award_level, status: row.status
  }
  showDetailDialog.value = false
  showCreateDialog.value = true
}

async function submitForm() {
  try {
    if (editingCompetition.value) {
      await updateCompetition(editingCompetition.value.id, formData.value)
      ElMessage.success('更新成功')
    } else {
      const res = await createCompetition(formData.value)
      ElMessage.success('创建成功')
      // 发送通知给学生
      if (res.code === 200) {
        try {
          await sendGroupMessage({
            title: `【竞赛】${formData.value.name}`,
            content: `${formData.value.description || ''}\n\n报名时间：${formData.value.registration_deadline}\n比赛时间：${formData.value.competition_time}`,
            type: 'notice'
          })
        } catch (e) {
          console.error('发送通知失败:', e)
        }
      }
    }
    showCreateDialog.value = false
    loadData()
  } catch (e) { console.error(e) }
}

async function manageTeams(row: any) {
  currentCompetitionId.value = row.id
  showDetailDialog.value = false
  try {
    const res = await getTeamList(row.id)
    teams.value = res.data?.items || []
    showTeamDialog.value = true
  } catch (e) { console.error(e) }
}

async function joinTeam(row: any) {
  ElMessage.info('请联系团队负责人加入队伍')
}

function viewProgress(row: any) {
  ElMessage.info('进度查看功能开发中')
}

async function setAward(row: any) {
  const { value } = await ElMessageBox.prompt('请输入获奖结果', '设置奖项')
  if (value) {
    try {
      await updateTeam(row.id, { award_result: value })
      ElMessage.success('设置成功')
      manageTeams({ id: currentCompetitionId.value })
    } catch (e) { console.error(e) }
  }
}

async function deleteTeam(row: any) {
  try {
    await ElMessageBox.confirm('确定删除该队伍?', '提示', { type: 'warning' })
    await deleteTeamApi(row.id)
    ElMessage.success('删除成功')
    manageTeams({ id: currentCompetitionId.value })
  } catch (e) { if (e !== 'cancel') console.error(e) }
}
</script>

<style scoped lang="scss">
.competition-management {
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
    margin: 0;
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
    box-shadow: 0 12px 36px rgba(122,168,212,0.18);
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
  &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(122,168,212,0.45); }
}

.filter-card {
  margin-bottom: 20px;

  :deep(.el-input__wrapper),
  :deep(.el-select .el-input__wrapper) {
    border-radius: 12px;
    box-shadow: 0 2px 10px rgba(122,168,212,0.12), 0 0 0 1px rgba(122,168,212,0.15);
    transition: all 0.3s ease;
    &:focus-within { box-shadow: 0 4px 16px rgba(122,168,212,0.25), 0 0 0 2px rgba(122,168,212,0.3); }
  }
}

::deep(.el-table) {
  border-radius: 13px; overflow: hidden;
  th.el-table__cell {
    background: linear-gradient(135deg, #e8f0f8, #f0f6fc) !important;
    color: #4a6080; font-weight: 600;
  }
  .el-table__row:hover > td { background-color: rgba(122,168,212,0.06) !important; }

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
  display: flex; justify-content: flex-end;
}

::deep(.el-pagination .is-active) {
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
  box-shadow: 0 3px 10px rgba(122,168,212,0.35);
}

::deep(.el-dialog) {
  border-radius: 20px;
  border: 1px solid rgba(122,168,212,0.2);
  backdrop-filter: blur(30px);
  background: rgba(255,255,255,0.95);

  .el-dialog__header {
    border-bottom: 1px solid rgba(122,168,212,0.1);
    .el-dialog__title { color: #3a5070; font-weight: 700; font-size: 18px; }
  }
  .el-dialog__body { padding: 24px; }
}

.detail-content {
  h2 { margin: 0 0 15px; color: #3a5070; font-weight: 700; font-size: 20px; }
  .detail-meta { display: flex; align-items: center; gap: 10px; margin-bottom: 20px; color: #7a8b9a; }
  .detail-section {
    margin-bottom: 15px;
    h4 { margin: 0 0 8px; color: #4a6080; font-weight: 600; }
    p { margin: 0; color: #5a6a7a; line-height: 1.6; }
  }
}

.el-tag { border-radius: 8px !important; }

@keyframes cardFadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>

<style>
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
</style>