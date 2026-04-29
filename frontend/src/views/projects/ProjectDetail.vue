<template>
  <div class="project-detail" v-loading="loading">
    <!-- 页面头部 -->
    <div class="page-header">
      <el-button @click="goBack" class="back-btn">返回</el-button>
      <h2>{{ project.name }}</h2>
      <div class="header-actions">
        <el-tag :type="getStatusType(project.status)" size="large">{{ getStatusText(project.status) }}</el-tag>
        <div class="progress-mini" v-if="project.progress !== undefined">
          <span class="progress-label">进度</span>
          <el-progress :percentage="project.progress" :stroke-width="8" style="width:120px" :color="progressColor" />
        </div>
        <el-button type="primary" v-if="canEdit" @click="openEditDialog">
          <el-icon><Edit /></el-icon> 编辑项目
        </el-button>
      </div>
    </div>

    <!-- Tab导航 -->
    <el-tabs v-model="activeTab" class="main-tabs">
      <!-- 项目信息 -->
      <el-tab-pane label="项目信息" name="info">
        <el-card class="info-card">
          <template #header><span>基本信息</span></template>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="所属工作室">{{ project.studio_name || '-' }}</el-descriptions-item>
            <el-descriptions-item label="项目类型">{{ project.type === 'enterprise' ? '校企合作' : '自研项目' }}</el-descriptions-item>
            <el-descriptions-item label="负责人">{{ project.leader_name || '-' }}</el-descriptions-item>
            <el-descriptions-item label="创建人">{{ project.created_by_name || '-' }}</el-descriptions-item>
            <el-descriptions-item label="开始日期">{{ project.start_date || '-' }}</el-descriptions-item>
            <el-descriptions-item label="结束日期">{{ project.end_date || '-' }}</el-descriptions-item>
            <el-descriptions-item label="成员数量" :span="2">{{ project.member_count || project.members?.length || 0 }} 人</el-descriptions-item>
            <el-descriptions-item label="项目描述" :span="2">{{ project.description || '暂无描述' }}</el-descriptions-item>
          </el-descriptions>
        </el-card>

        <!-- 项目成员 -->
        <el-card class="members-card">
          <template #header>
            <span>项目成员（支持跨工作室参与）</span>
            <el-button type="primary" size="small" @click="openAddMemberDialog" v-if="canEdit">+ 添加成员</el-button>
          </template>
          <div class="member-list">
            <el-empty v-if="!project.members?.length && !loadingMembers" description="暂无成员" />
            <div
              v-for="(member, idx) in (project.members || [])"
              :key="member.user_id"
              class="member-tag"
              :style="{ animationDelay: idx * 0.05 + 's' }"
            >
              <el-avatar :size="36" :style="{ background: getAvatarColor(member.role) }">
                {{ member.name?.charAt(0) }}
              </el-avatar>
              <div class="member-info">
                <span class="member-name">{{ member.name }}</span>
                <el-tag size="small" :type="member.role === 'leader' ? '' : 'info'" effect="plain" round>
                  {{ member.role === 'leader' ? '负责人' : '成员' }}
                </el-tag>
              </div>
              <div class="member-actions" v-if="canEdit && member.user_id !== project.leader_id">
                <el-dropdown trigger="click" @command="(cmd: string) => handleMemberAction(member, cmd)">
                  <el-button type="info" size="small" plain>
                    操作<el-icon class="el-icon--right"><ArrowDown /></el-icon>
                  </el-button>
                  <template #dropdown>
                    <el-dropdown-menu>
                      <el-dropdown-item command="toggle_role">
                        {{ member.role === 'leader' ? '降为成员' : '升为负责人' }}
                      </el-dropdown-item>
                      <el-dropdown-item command="remove" divided style="color: #f56c6c">
                        移除项目
                      </el-dropdown-item>
                    </el-dropdown-menu>
                  </template>
                </el-dropdown>
              </div>
            </div>
          </div>
        </el-card>
      </el-tab-pane>

      <!-- 任务看板 -->
      <el-tab-pane label="任务管理" name="tasks">
        <div class="tasks-section-header">
          <el-tabs v-model="taskTab" size="small" class="task-status-tabs">
            <el-tab-pane label="全部" name="all" /><el-tab-pane label="待处理" name="pending" />
            <el-tab-pane label="进行中" name="in_progress" /><el-tab-pane label="已完成" name="done" />
          </el-tabs>
          <el-button type="primary" v-if="canEdit" @click="showCreateTask = true">+ 创建任务</el-button>
        </div>

        <!-- 进度统计 -->
        <div class="progress-stats" v-if="filteredTasks.length > 0">
          <div class="stat-item">
            <span class="stat-num">{{ filteredTasks.length }}</span>
            <span class="stat-lbl">总任务</span>
          </div>
          <div class="stat-item done-stat">
            <span class="stat-num">{{ doneCount }}</span>
            <span class="stat-lbl">已完成</span>
          </div>
          <div class="stat-item doing-stat">
            <span class="stat-num">{{ inProgressCount }}</span>
            <span class="stat-lbl">进行中</span>
          </div>
          <div class="stat-item pending-stat">
            <span class="stat-num">{{ pendingCount }}</span>
            <span class="stat-lbl">待处理</span>
          </div>
          <div class="progress-bar-wrap">
            <span class="progress-bar-label">整体进度</span>
            <el-progress :percentage="overallProgress" :stroke-width="12" :color="progressColor" style="width:200px" />
          </div>
        </div>

        <!-- 任务列表 -->
        <div class="task-list" v-loading="loadingTasks">
          <el-empty v-if="!loadingTasks && !filteredTasks.length" description="暂无任务" />
          <TransitionGroup name="task-list-anim">
            <div
              v-for="(task, index) in filteredTasks"
              :key="task.id"
              class="task-row glass-card"
              :style="{ animationDelay: index * 0.04 + 's' }"
            >
              <div class="task-left">
                <div class="status-dot" :class="'dot-' + task.status"></div>
                <div class="task-body">
                  <div class="task-title">{{ task.title }}</div>
                  <div class="task-meta">
                    <span class="meta-item"><el-icon><User /></el-icon> {{ task.assignee_name || '未指派' }}</span>
                    <el-tag size="small" :type="getPriorityType(task.priority)" round>{{ getPriorityText(task.priority) }}</el-tag>
                    <span class="meta-date" v-if="task.due_date"><el-icon><Calendar /></el-icon> {{ task.due_date }}</span>
                  </div>
                  <p class="task-desc" v-if="task.description">{{ task.description }}</p>
                </div>
              </div>
              <div class="task-right">
                <el-button
                  size="small"
                  :type="getTaskBtnType(task.status)"
                  :disabled="task.status === 'done'"
                  @click="handleTaskAction(task)"
                >
                  {{ getTaskBtnText(task.status) }}
                </el-button>
                <el-button size="small" type="primary" plain @click="openEditTaskDialog(task)" v-if="canEdit">
                  编辑
                </el-button>
                <el-button size="small" type="danger" plain @click="handleDeleteTask(task)" v-if="canEdit">
                  删除
                </el-button>
              </div>
            </div>
          </TransitionGroup>
        </div>
      </el-tab-pane>

      <!-- 项目资料 -->
      <el-tab-pane label="项目资料" name="files">
        <div class="files-header" v-if="canEdit">
          <el-upload
            action="#"
            :auto-upload="false"
            :show-file-list="false"
            :on-change="handleFileSelect"
            accept=".doc,.docx,.pdf,.zip,.rar,.7z,.mp4,.avi,.py,.js,.java,.c,.cpp"
          >
            <el-button type="primary"><el-icon><Upload /></el-icon>上传资料</el-button>
          </el-upload>
        </div>

        <div class="file-list" v-loading="loadingFiles">
          <el-empty v-if="!loadingFiles && files.length === 0" description="暂无资料" />
          <TransitionGroup name="file-list-anim">
            <div v-for="(file, idx) in files" :key="file.id" class="file-card glass-card" :style="{ animationDelay: idx * 0.04 + 's' }">
              <div class="file-icon" :class="'type-' + file.file_type">
                <el-icon :size="28"><component :is="getFileIcon(file.file_type)" /></el-icon>
              </div>
              <div class="file-info">
                <div class="file-name">{{ file.name }}</div>
                <div class="file-meta">
                  <el-tag size="small" :type="getFileTypeTagType(file.file_type)" round>{{ getFileTypeName(file.file_type) }}</el-tag>
                  <span class="file-uploader">{{ file.uploader_name || '未知' }}</span>
                  <span class="file-downloads"><el-icon><Download /></el-icon> {{ file.download_count }}次下载</span>
                </div>
              </div>
              <div class="file-actions">
                <el-button size="small" type="primary" plain @click="handleDownload(file)">下载</el-button>
                <el-button size="small" type="danger" plain @click="handleDeleteFile(file)" v-if="canEdit">删除</el-button>
              </div>
            </div>
          </TransitionGroup>
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 创建任务对话框 -->
    <el-dialog v-model="showCreateTask" title="创建任务" width="550px" class="task-dialog">
      <el-form ref="taskFormRef" :model="taskForm" :rules="taskRules" label-width="90px">
        <el-form-item label="任务名称" prop="title"><el-input v-model="taskForm.title" placeholder="请输入任务名称" /></el-form-item>
        <el-form-item label="负责人" prop="assignee_id">
          <el-select v-model="taskForm.assignee_id" placeholder="请选择负责人" filterable style="width:100%">
            <el-option v-for="m in allStudioMembers" :key="m.user_id" :label="`${m.name} (${m.studio_name || '未知工作室'})`" :value="m.user_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级"><el-radio-group v-model="taskForm.priority"><el-radio label="high">高</el-radio><el-radio label="medium">中</el-radio><el-radio label="low">低</el-radio></el-radio-group></el-form-item>
        <el-form-item label="截止日期"><el-date-picker v-model="taskForm.due_date" type="date" placeholder="选择日期" style="width:100%" format="YYYY-MM-DD" value-format="YYYY-MM-DD" /></el-form-item>
        <el-form-item label="任务描述"><el-input v-model="taskForm.description" type="textarea" :rows="3" placeholder="请输入任务描述" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateTask = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitTask">创建</el-button>
      </template>
    </el-dialog>

    <!-- 编辑任务对话框 -->
    <el-dialog v-model="showEditTaskDialog" title="编辑任务" width="550px" class="task-dialog">
      <el-form ref="editTaskFormRef" :model="editTaskForm" :rules="editTaskRules" label-width="90px">
        <el-form-item label="任务名称" prop="title"><el-input v-model="editTaskForm.title" placeholder="请输入任务名称" /></el-form-item>
        <el-form-item label="负责人">
          <el-select v-model="editTaskForm.assignee_id" placeholder="请选择负责人" filterable style="width:100%">
            <el-option v-for="m in allStudioMembers" :key="m.user_id" :label="`${m.name} (${m.studio_name || '未知工作室'})`" :value="m.user_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级">
          <el-radio-group v-model="editTaskForm.priority">
            <el-radio label="high">高</el-radio>
            <el-radio label="medium">中</el-radio>
            <el-radio label="low">低</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="截止日期">
          <el-date-picker v-model="editTaskForm.due_date" type="date" placeholder="选择日期" style="width:100%" format="YYYY-MM-DD" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="任务描述">
          <el-input v-model="editTaskForm.description" type="textarea" :rows="3" placeholder="请输入任务描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditTaskDialog = false">取消</el-button>
        <el-button type="primary" :loading="submittingEditTask" @click="submitEditTask">保存</el-button>
      </template>
    </el-dialog>

    <!-- 上传资料对话框 -->
    <el-dialog v-model="showUploadDialog" title="上传项目资料" width="480px" class="upload-dialog">
      <el-form :model="uploadForm" label-width="90px">
        <el-form-item label="资料名称" required><el-input v-model="uploadForm.name" placeholder="请输入资料名称" /></el-form-item>
        <el-form-item label="资料类型">
          <el-select v-model="uploadForm.file_type" style="width:100%">
            <el-option label="文档" value="document" /><el-option label="源代码" value="source_code" />
            <el-option label="PDF" value="pdf" /><el-option label="视频" value="video" />
            <el-option label="压缩包" value="compressed" /><el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述"><el-input v-model="uploadForm.description" type="textarea" :rows="2" placeholder="可选：填写描述" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showUploadDialog = false; uploadFileObj = null">取消</el-button>
        <el-button type="primary" :loading="uploading" @click="submitUpload">确认上传</el-button>
      </template>
    </el-dialog>

    <!-- 添加成员对话框 -->
    <el-dialog v-model="showAddMemberDialog" title="添加项目成员" width="500px">
      <el-form label-width="80px">
        <el-form-item label="选择学生">
          <el-select v-model="newMemberId" filterable remote :remote-method="searchStudents" placeholder="输入学号或姓名搜索" style="width:100%" :loading="loadingMembers">
            <el-option v-for="s in studentSearchResults" :key="s.id" :label="`${s.name} (${s.student_id}) - ${s.major || '未知专业'}`" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="角色">
          <el-radio-group v-model="newMemberRole">
            <el-radio value="leader">负责人</el-radio>
            <el-radio value="member">普通成员</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddMemberDialog = false">取消</el-button>
        <el-button type="primary" @click="addMemberToProject">确定</el-button>
      </template>
    </el-dialog>

    <!-- 编辑项目对话框 -->
    <el-dialog v-model="showEditDialog" title="编辑项目" width="550px" class="edit-dialog">
      <el-form ref="editFormRef" :model="editForm" :rules="editRules" label-width="100px">
        <el-form-item label="项目名称" prop="name">
          <el-input v-model="editForm.name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="项目类型">
          <el-select v-model="editForm.type" style="width:100%">
            <el-option label="自研项目" value="self_research" />
            <el-option label="校企合作" value="enterprise" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始日期">
          <el-date-picker v-model="editForm.start_date" type="date" placeholder="选择日期" style="width:100%" format="YYYY-MM-DD" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="结束日期">
          <el-date-picker v-model="editForm.end_date" type="date" placeholder="选择日期" style="width:100%" format="YYYY-MM-DD" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="项目描述">
          <el-input v-model="editForm.description" type="textarea" :rows="3" placeholder="请输入项目描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" :loading="submittingEdit" @click="submitEditProject">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { getProjectDetail, getProjectTasks, createTask, addProjectMember, getProjectFiles, updateProject, removeProjectMember, updateProjectMemberRole } from '@/api/project'
import { updateTaskStatus as apiUpdateTaskStatus, updateTask as apiUpdateTask, deleteTask as apiDeleteTask } from '@/api/task'
import { ElMessage, FormInstance, FormRules, ElMessageBox } from 'element-plus'
import {
  User, Calendar, Document, FolderOpened, VideoCamera,
  Upload, Download, Files, DataAnalysis, Film, Paperclip, Edit, ArrowDown
} from '@element-plus/icons-vue'

const router = useRouter(); const route = useRoute(); const userStore = useUserStore()
const projectId = computed(() => Number(route.params.id))

// 状态
const loading = ref(false); const loadingTasks = ref(false); const loadingFiles = ref(false); const loadingMembers = ref(false)
const activeTab = ref('info'); const taskTab = ref('all')
const project = ref<any>({}); const tasks = ref<any[]>([]); const files = ref<any[]>([])

// 对话框状态
const showCreateTask = ref(false); const showUploadDialog = ref(false); const showAddMemberDialog = ref(false)
const submitting = ref(false); const uploading = ref(false)
const taskFormRef = ref<FormInstance>()
const taskForm = reactive({ title: '', assignee_id: null as number | null, priority: 'medium', due_date: '', description: '' })
const taskRules: FormRules = { title: [{ required: true, message: '请输入任务名称', trigger: 'blur' }] }
const uploadForm = reactive({ name: '', file_type: 'document', description: '' })
let uploadFileObj: File | null = null

// 成员相关
const newMemberId = ref<number | null>(null)
const newMemberRole = ref<string>('member')
const studentSearchResults = ref<any[]>([])

// 编辑项目相关
const showEditDialog = ref(false)
const editFormRef = ref<FormInstance>()
const editForm = reactive({
  name: '',
  type: 'self_research' as 'self_research' | 'enterprise',
  description: '',
  start_date: '',
  end_date: ''
})
const editRules: FormRules = {
  name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }]
}
const submittingEdit = ref(false)

// 编辑任务相关
const showEditTaskDialog = ref(false)
const editTaskFormRef = ref<FormInstance>()
const editTaskForm = reactive({
  id: null as number | null,
  title: '',
  assignee_id: null as number | null,
  priority: 'medium' as 'high' | 'medium' | 'low',
  due_date: '',
  description: ''
})
const editTaskRules: FormRules = {
  title: [{ required: true, message: '请输入任务名称', trigger: 'blur' }]
}
const submittingEditTask = ref(false)

// 权限
const canEdit = computed(() => {
  // 管理员可以编辑任何项目
  if (userStore.isAdmin) return true
  // 项目负责人（学生）可以编辑
  if (project.value.leader_id === userStore.userInfo?.id) return true
  // 对应工作室的老师可以编辑（负责人老师或工作室成员老师）
  if (userStore.isTeacher) {
    // 如果用户是项目所属工作室的负责老师
    if (project.value.teacher_id === userStore.userInfo?.id) return true
    // 如果项目有 studio_id，老师也可以编辑（工作室老师有编辑权限）
    if (project.value.studio_id) return true
  }
  return false
})

// 过滤后的任务列表
const filteredTasks = computed(() => {
  if (taskTab.value === 'all') return tasks.value
  return tasks.value.filter((t: any) => t.status === taskTab.value)
})

// 统计
const doneCount = computed(() => tasks.value.filter((t: any) => t.status === 'done').length)
const inProgressCount = computed(() => tasks.value.filter((t: any) => t.status === 'in_progress').length)
const pendingCount = computed(() => tasks.value.filter((t: any) => t.status === 'pending').length)
const overallProgress = computed(() => {
  const total = tasks.value.length
  if (total === 0) return 0
  return Math.round((doneCount.value / total) * 100)
})
const progressColor = computed(() => {
  const p = overallProgress.value
  if (p >= 80) return '#67c23a'
  if (p >= 50) return '#e6a23c'
  return '#f56c6c'
})

// 跨工作室所有可用成员（用于任务分配）
const allStudioMembers = computed(() => {
  const members = project.value.members || []
  return members.map((m: any) => ({
    user_id: m.user_id,
    name: m.name,
    studio_name: m.studio_name || ''
  }))
})

// ========== 状态映射函数 ==========
function getStatusType(s: string) { const m: Record<string, string> = { not_started: 'info', ongoing: '', done: 'success', archived: 'warning' }; return m[s] || 'info' }
function getStatusText(s: string) { const m: Record<string, string> = { not_started: '未开始', ongoing: '进行中', done: '已完成', archived: '已归档' }; return m[s] || s }
function getPriorityType(p: string) { const m: Record<string, string> = { high: 'danger', medium: 'warning', low: 'info' }; return m[p] || 'info' }
function getPriorityText(p: string) { const m: Record<string, string> = { high: '高', medium: '中', low: '低' }; return m[p] || p }
function getFileIcon(type: string) { const m: Record<string, any> = { document: Document, pdf: Document, source_code: FolderOpened, video: VideoCamera, compressed: Files, other: Files }; return m[type] || Files }
function getFileTypeName(type: string) { const m: Record<string, string> = { document: '文档', source_code: '源码', pdf: 'PDF', video: '视频', compressed: '压缩包', other: '其他' }; return m[type] || type }
function getFileTypeTagType(type: string) { const m: Record<string, string> = { document: '', source_code: 'warning', pdf: 'danger', video: 'primary', compressed: 'success', other: 'info' }; return m[type] || 'info' }
function getAvatarColor(role: string) { return role === 'leader' ? '#e6a23c' : '#7aa8d4' }

function getTaskStatusType(s: string) { const m: Record<string, string> = { pending: 'info', in_progress: '', done: 'success' }; return m[s] || 'info' }
function getTaskStatusText(s: string) { const m: Record<string, string> = { pending: '待处理', in_progress: '进行中', done: '已完成' }; return m[s] || s }
function getTaskBtnType(status: string) { return status === 'pending' ? 'primary' : status === 'in_progress' ? 'success' : '' as any }
function getTaskBtnText(status: string) { return status === 'pending' ? '开始任务' : status === 'in_progress' ? '完成任务' : '已完成' }

// ========== 数据加载 ==========
async function fetchProject() {
  loading.value = true
  try {
    const res = await getProjectDetail(projectId.value)
    if (res.code === 200) {
      const data = res.data || {}
      if (data.id) project.value = data
      else ElMessage.warning(res.message || '无法获取项目详情')
    } else {
      ElMessage.warning(res.message || '无法获取项目详情，可能没有访问权限')
    }
  } catch (error: any) {
    console.error('获取项目详情失败', error)
    if (error?.response?.status === 404) ElMessage.warning('该项目不存在或您无权访问')
    else ElMessage.error(error.message || '获取项目详情失败')
  } finally { loading.value = false }
}

async function fetchTasks() {
  loadingTasks.value = true
  try {
    const res = await getProjectTasks(projectId.value)
    if (res.code === 200) tasks.value = res.data?.items || []
  } catch (error) { console.error('获取任务失败', error) }
  finally { loadingTasks.value = false }
}

async function fetchFiles() {
  loadingFiles.value = true
  try {
    const res = await getProjectFiles(projectId.value)
    if (res.code === 200) {
      files.value = res.data?.items || []
    }
  } catch (error) { console.error('获取资料失败', error) }
  finally { loadingFiles.value = false }
}

// ========== 任务操作 ==========
function handleTaskAction(task: any) {
  const nextMap: Record<string, string> = { pending: 'in_progress', in_progress: 'done' }
  const nextStatus = nextMap[task.status]
  if (!nextStatus) return

  const actionText = nextStatus === 'in_progress' ? '开始' : '完成'
  ElMessageBox.confirm(`确定要${actionText}该任务"${task.title}"吗？`, '提示', {
    confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning'
  }).then(async () => {
    try {
      const res = await apiUpdateTaskStatus(task.id, nextStatus)
      if (res.code === 200) {
        ElMessage.success(`任务已${actionText}`)
        fetchTasks()
        fetchProject()
      }
    } catch (e: any) { ElMessage.error(e.response?.data?.detail || '更新失败') }
  }).catch(() => {})
}

function showCreateTaskDialog() {
  taskForm.title = ''; taskForm.assignee_id = null; taskForm.priority = 'medium'; taskForm.due_date = ''; taskForm.description = ''
  showCreateTask.value = true
}

async function submitTask() {
  if (!taskFormRef.value) return
  await taskFormRef.value.validate(async (valid) => {
    if (!valid) return
    submitting.value = true
    try {
      const res = await createTask(projectId.value, { title: taskForm.title, assignee_id: taskForm.assignee_id!, priority: taskForm.priority as any, due_date: taskForm.due_date || undefined, description: taskForm.description || undefined })
      if (res.code === 200) { ElMessage.success('任务创建成功'); showCreateTask.value = false; fetchTasks() }
      else ElMessage.error(res.message || '创建失败')
    } catch (e: any) { ElMessage.error(e.message || '创建失败') }
    finally { submitting.value = false }
  })
}

// 编辑任务
function openEditTaskDialog(task: any) {
  editTaskForm.id = task.id
  editTaskForm.title = task.title
  editTaskForm.assignee_id = task.assignee_id
  editTaskForm.priority = task.priority || 'medium'
  editTaskForm.due_date = task.due_date || ''
  editTaskForm.description = task.description || ''
  showEditTaskDialog.value = true
}

async function submitEditTask() {
  if (!editTaskFormRef.value) return
  await editTaskFormRef.value.validate(async (valid) => {
    if (!valid) return
    if (!editTaskForm.id) return
    submittingEditTask.value = true
    try {
      const res = await apiUpdateTask(projectId.value, editTaskForm.id, {
        title: editTaskForm.title,
        assignee_id: editTaskForm.assignee_id,
        priority: editTaskForm.priority,
        due_date: editTaskForm.due_date || undefined,
        description: editTaskForm.description || undefined
      })
      if (res.code === 200) {
        ElMessage.success('任务已更新')
        showEditTaskDialog.value = false
        fetchTasks()
      } else {
        ElMessage.error(res.message || '更新失败')
      }
    } catch (e: any) {
      ElMessage.error(e.response?.data?.detail || '更新失败')
    } finally {
      submittingEditTask.value = false
    }
  })
}

async function handleDeleteTask(task: any) {
  ElMessageBox.confirm(`确定要删除任务"${task.title}"吗？此操作不可恢复。`, '警告', {
    confirmButtonText: '确定删除',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      const res = await apiDeleteTask(projectId.value, task.id)
      if (res.code === 200) {
        ElMessage.success('任务已删除')
        fetchTasks()
      } else {
        ElMessage.error(res.message || '删除失败')
      }
    } catch (e: any) {
      ElMessage.error(e.response?.data?.detail || '删除失败')
    }
  }).catch(() => {})
}

// 成员操作
async function handleMemberAction(member: any, command: string) {
  if (command === 'remove') {
    ElMessageBox.confirm(`确定要将"${member.name}"移出项目吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(async () => {
      try {
        const res = await removeProjectMember(projectId.value, member.user_id)
        if (res.code === 200) {
          ElMessage.success('成员已移出')
          fetchProject()
        } else {
          ElMessage.error(res.message || '操作失败')
        }
      } catch (e: any) {
        ElMessage.error(e.response?.data?.detail || '操作失败')
      }
    }).catch(() => {})
  } else if (command === 'toggle_role') {
    const newRole = member.role === 'leader' ? 'member' : 'leader'
    try {
      const res = await updateProjectMemberRole(projectId.value, member.user_id, newRole)
      if (res.code === 200) {
        ElMessage.success(member.role === 'leader' ? '已降为成员' : '已升为负责人')
        fetchProject()
      } else {
        ElMessage.error(res.message || '操作失败')
      }
    } catch (e: any) {
      ElMessage.error(e.response?.data?.detail || '操作失败')
    }
  }
}

// ========== 文件操作 ==========
function handleFileSelect(file: any) {
  uploadFileObj = file.raw
  uploadForm.name = uploadFileObj!.name.replace(/\.[^.]+$/, '') || '新资料'
  // 根据扩展名自动识别类型
  const ext = uploadFileObj!.name.split('.').pop()?.toLowerCase() || ''
  if (['pdf'].includes(ext)) uploadForm.file_type = 'pdf'
  else if (['doc','docx','txt','md','xls','xlsx','ppt','pptx'].includes(ext)) uploadForm.file_type = 'document'
  else if (['py','js','java','c','cpp','cs','go','rs','html','css','vue','tsx','jsx'].includes(ext)) uploadForm.file_type = 'source_code'
  else if (['mp4','avi','mov','mkv','wmv'].includes(ext)) uploadForm.file_type = 'video'
  else if (['zip','rar','7z','tar','gz'].includes(ext)) uploadForm.file_type = 'compressed'
  showUploadDialog.value = true
}

async function submitUpload() {
  if (!uploadForm.name.trim()) { ElMessage.warning('请输入资料名称'); return }
  uploading.value = true
  try {
    // 构造FormData
    const formData = new FormData()
    formData.append('name', uploadForm.name)
    formData.append('file_type', uploadForm.file_type)
    formData.append('description', uploadForm.description || '')
    if (uploadFileObj) formData.append('file', uploadFileObj)

    const token = localStorage.getItem('token') || ''
    const response = await fetch(`/api/v1/projects/${projectId.value}/files`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` },
      body: formData
    })
    const result = await response.json()
    if (result.code === 200) {
      ElMessage.success('资料上传成功')
      showUploadDialog.value = false
      uploadFileObj = null
      fetchFiles()
    } else {
      ElMessage.error(result.detail || result.message || '上传失败')
    }
  } catch (e: any) { ElMessage.error('上传失败: ' + e.message) }
  finally { uploading.value = false }
}

async function handleDownload(file: any) {
  try {
    const token = localStorage.getItem('token') || ''
    await fetch(`/api/v1/projects/${projectId.value}/files/${file.id}/download`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` }
    }).then(r => r.json())
    // 记录下载，实际文件通过路径访问
    if (file.file_path) {
      window.open('/api/' + file.file_path, '_blank')
    } else {
      ElMessage.info('暂无可下载的文件')
    }
  } catch (e: any) { ElMessage.error('操作失败') }
}

async function handleDeleteFile(file: any) {
  ElMessageBox.confirm(`确定删除资料 "${file.name}" 吗？`, '警告', { type: 'warning' }).then(async () => {
    const token = localStorage.getItem('token') || ''
    const response = await fetch(`/api/v1/projects/${projectId.value}/files/${file.id}`, {
      method: 'DELETE',
      headers: { Authorization: `Bearer ${token}` }
    })
    const result = await response.json()
    if (result.code === 200) { ElMessage.success('删除成功'); fetchFiles() }
    else ElMessage.error(result.detail || '删除失败')
  }).catch(() => {})
}

// ========== 成员操作 ==========
async function searchStudents(query: string) {
  loadingMembers.value = true
  try {
    // 使用通用用户搜索接口，query为空时返回所有学生
    const token = localStorage.getItem('token') || ''
    const url = query
      ? `/api/v1/users?keyword=${encodeURIComponent(query)}&role=student&page=1&size=50`
      : `/api/v1/users?role=student&page=1&size=50`
    const res = await fetch(url, {
      headers: { Authorization: `Bearer ${token}` }
    })
    const data = await res.json()
    if (data.code === 200) {
      // 过滤掉已在项目中的成员
      const existingMemberIds = (project.value.members || []).map((m: any) => m.user_id)
      const allStudents = data.data?.items || data.data || []
      studentSearchResults.value = allStudents.filter((s: any) => !existingMemberIds.includes(s.id))
    }
  } catch (e) { console.error(e) }
  finally { loadingMembers.value = false }
}

// 打开添加成员对话框
function openAddMemberDialog() {
  newMemberId.value = null
  newMemberRole.value = 'member'
  studentSearchResults.value = []
  showAddMemberDialog.value = true
  // 加载可选学生列表
  searchStudents('')
}

async function addMemberToProject() {
  if (!newMemberId.value) { ElMessage.warning('请选择学生'); return }
  try {
    const res = await addProjectMember(projectId.value, { user_id: newMemberId.value, role: newMemberRole.value })
    if (res.code === 200) {
      ElMessage.success('成员添加成功')
      showAddMemberDialog.value = false
      newMemberId.value = null
      fetchProject()
    } else ElMessage.warning(res.message || '添加失败')
  } catch (e: any) { ElMessage.error(e.response?.data?.detail || '添加失败') }
}

function goBack() { router.back() }

// 编辑项目
function openEditDialog() {
  editForm.name = project.value.name || ''
  editForm.type = project.value.type || 'self_research'
  editForm.description = project.value.description || ''
  editForm.start_date = project.value.start_date || ''
  editForm.end_date = project.value.end_date || ''
  showEditDialog.value = true
}

async function submitEditProject() {
  if (!editFormRef.value) return
  await editFormRef.value.validate(async (valid) => {
    if (!valid) return
    submittingEdit.value = true
    try {
      const res = await updateProject(projectId.value, {
        name: editForm.name,
        type: editForm.type,
        description: editForm.description,
        start_date: editForm.start_date || undefined,
        end_date: editForm.end_date || undefined
      })
      if (res.code === 200) {
        ElMessage.success('项目信息已更新')
        showEditDialog.value = false
        fetchProject()
      } else {
        ElMessage.error(res.message || '更新失败')
      }
    } catch (e: any) {
      ElMessage.error(e.response?.data?.detail || '更新失败')
    } finally {
      submittingEdit.value = false
    }
  })
}

onMounted(() => { fetchProject(); fetchTasks(); fetchFiles() })
</script>

<style scoped lang="scss">
.project-detail {
  padding: 24px;
  min-height: calc(100vh - 120px);
  position: relative;

  .page-header {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 24px;
    flex-wrap: wrap;

    h2 { flex: 1; font-size: 22px; font-weight: 700; background: linear-gradient(135deg, #5a9ac4, #7aa8d4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; min-width: 150px; }
    .back-btn { border-radius: 10px !important; flex-shrink: 0; }
    .header-actions { display: flex; gap: 10px; align-items: center; flex-shrink: 0; }
    .progress-mini { display: flex; align-items: center; gap: 8px;
      .progress-label { font-size: 13px; color: #7a8b9a; white-space: nowrap; }
    }
  }

  .main-tabs {
    :deep(.el-tabs__nav-wrap::after) { display: none; }
    :deep(.el-tabs__item) { font-size: 15px; color: #7a8b9a; &.is-active { color: #5a9ac4; font-weight: 600; } }
    :deep(.el-tabs__active-bar) { background: linear-gradient(135deg, #7aa8d4, #5a9ac4); height: 3px; border-radius: 2px; }
  }
}

.glass-card {
  background: rgba(255,255,255,0.72);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(122,168,212,0.22) !important;
  border-radius: 14px !important;
  box-shadow: 0 4px 24px rgba(122,168,212,0.08), 0 1px 3px rgba(0,0,0,0.03);
  transition: all 0.35s ease;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 28px rgba(122,168,212,0.15);
    border-color: rgba(122,168,212,0.35) !important;
  }
}

.el-card { border-radius: 18px !important; background: rgba(255,255,255,0.72) !important; backdrop-filter: blur(20px); border: 1px solid rgba(122,168,212,0.18) !important; box-shadow: 0 4px 24px rgba(122,168,212,0.08), 0 1px 3px rgba(0,0,0,0.03);
  transition: all 0.35s ease; animation: fadeInUp 0.5s ease-out both;
}
.info-card { margin-bottom: 20px; }
.members-card { margin-bottom: 0; animation-delay: 0.05s; }

.member-list { display: flex; flex-wrap: wrap; gap: 12px; }
.member-tag {
  display: flex; align-items: center; gap: 10px; padding: 10px 16px;
  background: rgba(122,168,212,0.06); border-radius: 13px; border: 1px solid rgba(122,168,212,0.18);
  animation: cardFadeIn 0.45s ease-out both; transition: all 0.3s ease;
  &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(122,168,212,0.15); border-color: rgba(122,168,212,0.35); }
  .member-info { display: flex; flex-direction: column; gap: 2px;
    .member-name { font-size: 13px; font-weight: 600; color: #3a5570; }
  }
  .member-actions { margin-left: auto; }
}

/* ===== Tasks Section ===== */
.tasks-section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;
  .task-status-tabs { --el-tabs-header-height: 34px;
    :deep(.el-tabs__nav-wrap::after) { display: none; }
    :deep(.el-tabs__item) { font-size: 13px; &.is-active { color: #5a9ac4; } }
    :deep(.el-tabs__active-bar) { height: 2px; background: #7aa8d4; }
  }
}

.progress-stats {
  display: flex; align-items: center; gap: 28px; padding: 18px 24px; margin-bottom: 18px;
  background: rgba(255,255,255,0.65); border-radius: 16px; border: 1px solid rgba(122,168,212,0.18);
  box-shadow: 0 4px 20px rgba(122,168,212,0.07); animation: cardFadeIn 0.5s ease-out both;

  .stat-item { display: flex; flex-direction: column; align-items: center;
    .stat-num { font-size: 26px; font-weight: 800; line-height: 1; background: linear-gradient(135deg, #7aa8d4, #5a9ac4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .stat-lbl { font-size: 11px; color: #94b4c4; margin-top: 4px; }
    &.done-stat .stat-num { background: linear-gradient(135deg, #67c23a, #85ce61); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    &.doing-stat .stat-num { background: linear-gradient(135deg, #e6a23c, #f0c060); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    &.pending-stat .stat-num { background: linear-gradient(135deg, #909399, #b0b3ba); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
  }
  .progress-bar-wrap { display: flex; align-items: center; gap: 10px; margin-left: auto;
    .progress-bar-label { font-size: 13px; font-weight: 600; color: #5a6878; white-space: nowrap; }
  }
}

.task-list { display: flex; flex-direction: column; gap: 10px; }

.task-row {
  display: flex; justify-content: space-between; align-items: center; padding: 16px 20px;
  animation: cardFadeIn 0.45s ease-out both;

  .task-left { display: flex; gap: 14px; flex: 1; align-items: flex-start; min-width: 0;
    .status-dot { width: 10px; height: 10px; border-radius: 50%; margin-top: 7px; flex-shrink: 0;
      &.dot-pending { background: #909399; }
      &.dot-in_progress { background: #e6a23c; box-shadow: 0 0 6px rgba(230,162,60,0.4); }
      &.dot-done { background: #67c23a; }
    }
    .task-body { flex: 1; min-width: 0;
      .task-title { font-size: 14.5px; font-weight: 600; color: #3a5070; margin-bottom: 6px; }
      .task-meta { display: flex; align-items: center; gap: 12px; flex-wrap: wrap;
        .meta-item { display: flex; align-items: center; gap: 4px; font-size: 12.5px; color: #7a8b9a;
          .el-icon { font-size: 13px; color: #7aa8d4; }
        }
        .meta-date { display: flex; align-items: center; gap: 4px; font-size: 12.5px; color: #94b4c4;
          .el-icon { font-size: 13px; }
        }
      }
      .task-desc { margin: 6px 0 0; font-size: 12.5px; color: #94b4c4; line-height: 1.5; overflow: hidden; text-overflow: ellipsis; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }
    }
  }
  .task-right { flex-shrink: 0; margin-left: 16px; }
}

/* ===== Files Section ===== */
.files-header { margin-bottom: 16px; }
.file-list { display: flex; flex-direction: column; gap: 10px; }

.file-card {
  display: flex; align-items: center; gap: 16px; padding: 14px 20px;
  animation: cardFadeIn 0.45s ease-out both;

  .file-icon {
    width: 52px; height: 52px; border-radius: 13px; display: flex; align-items: center; justify-content: center;
    flex-shrink: 0; color: #fff;
    &.type-document { background: linear-gradient(135deg, #7aa8d4, #5a9ac4); }
    &.type-source_code { background: linear-gradient(135deg, #e6a23c, #d4942e); }
    &.type-pdf { background: linear-gradient(135deg, #f56c6c, #e85a5a); }
    &.type-video { background: linear-gradient(135deg, #a66be0, #8b54cc); }
    &.type-compressed { background: linear-gradient(135deg, #67c23a, #52b029); }
    &.type-other { background: linear-gradient(135deg, #909399, #787d84); }
  }

  .file-info { flex: 1; min-width: 0;
    .file-name { font-size: 14px; font-weight: 600; color: #3a5070; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .file-meta { display: flex; align-items: center; gap: 10px; margin-top: 5px; font-size: 12px; color: #94b4c4;
      .file-uploader { max-width: 100px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .file-downloads { display: flex; align-items: center; gap: 3px; .el-icon { font-size: 12px; } }
    }
  }
  .file-actions { display: flex; gap: 8px; flex-shrink: 0; }
}

/* ===== Dialog Styles ===== */
.task-dialog, .upload-dialog {
  :deep(.el-dialog) { border-radius: 20px; backdrop-filter: blur(30px); background: rgba(255,255,255,0.96); border: 1px solid rgba(122,168,212,0.2);
    .el-dialog__header { border-bottom: 1px solid rgba(122,168,212,0.1); .el-dialog__title { color: #3a5070; font-weight: 700; } }
    .el-input__wrapper { border-radius: 12px; box-shadow: 0 2px 10px rgba(122,168,212,0.12), 0 0 0 1px rgba(122,168,212,0.15); &:focus-within { box-shadow: 0 4px 16px rgba(122,168,212,0.25), 0 0 0 2px rgba(122,168,212,0.3); } }
  }
}

.el-button--primary {
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important; border: none !important;
  border-radius: 11px !important; box-shadow: 0 4px 14px rgba(122,168,212,0.35);
  color: #fff !important;
  &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(122,168,212,0.45); opacity: 1; }
}
.el-tag { border-radius: 8px !important; }

::deep(.el-table) { border-radius: 13px; overflow: hidden;
  th.el-table__cell { background: linear-gradient(135deg, #e8f0f8, #f0f6fc) !important; color: #4a6080; font-weight: 600; }
  tr:hover > td { background-color: rgba(122,168,212,0.06) !important; }
}

@keyframes fadeInUp { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }
@keyframes cardFadeIn { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: translateY(0); } }

/* Transition Groups */
.task-list-anim-enter-active, .task-list-anim-leave-active { transition: all 0.35s cubic-bezier(.4,0,.2,1); }
.task-list-anim-enter-from, .task-list-anim-leave-to { opacity: 0; transform: translateX(-16px); }

.file-list-anim-enter-active, .file-list-anim-leave-active { transition: all 0.35s cubic-bezier(.4,0,.2,1); }
.file-list-anim-enter-from, .file-list-anim-leave-to { opacity: 0; transform: translateY(-12px); }
</style>
