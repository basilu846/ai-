<template>
  <div class="dashboard-page">
    <!-- 欢迎卡片 -->
    <section class="welcome-section">
      <div class="welcome-card">
        <div class="welcome-deco">
          <div class="deco-circle dc-1"></div>
          <div class="deco-circle dc-2"></div>
          <div class="deco-ring dr-1"></div>
        </div>
        <div class="welcome-content">
          <h1 class="welcome-title">欢迎回来，{{ userStore.userInfo?.name || '用户' }}</h1>
          <p class="welcome-subtitle">今天是 {{ today }}{{ roleGreeting }}</p>
        </div>
        <div class="welcome-actions" v-if="userStore.isStudent">
          <button class="action-btn primary" @click="$router.push('/studio-hall')">
            <el-icon><OfficeBuilding /></el-icon>浏览工作室
          </button>
        </div>
      </div>
    </section>

    <!-- 统计卡片区 - 按角色展示不同内容 -->
    <section class="stats-grid">
      <div
        v-for="(stat, index) in displayStats"
        :key="stat.label"
        class="stat-card glass-card"
        :style="{ animationDelay: index * 0.08 + 's' }"
      >
        <div class="stat-icon-wrap" :style="{ background: stat.iconBg }">
          <el-icon :size="22"><component :is="stat.icon" /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ stat.value }}</span>
          <span class="stat-label">{{ stat.label }}</span>
        </div>
        <div class="stat-trend" :class="stat.trendType" v-if="stat.trend">
          <el-icon v-if="stat.trendType === 'up'"><Top /></el-icon>
          <el-icon v-else-if="stat.trendType === 'down'"><Bottom /></el-icon>
          <span>{{ stat.trend }}</span>
        </div>
      </div>
    </section>

    <!-- 主内容区 -->
    <section class="main-grid">
      <!-- 快捷操作 - 按角色 -->
      <div class="quick-panel glass-card">
        <h3 class="panel-title">快捷操作</h3>
        <div class="quick-grid">
          <button
            v-for="(item, i) in quickActions"
            :key="item.label"
            class="quick-item"
            @click="$router.push(item.path)"
            :style="{ animationDelay: i * 0.06 + 's' }"
          >
            <span class="quick-icon" :style="{ background: item.iconBg }">
              <el-icon><component :is="item.icon" /></el-icon>
            </span>
            <span class="quick-label">{{ item.label }}</span>
          </button>
        </div>
      </div>

      <!-- 最近项目 -->
      <div class="recent-panel glass-card">
        <div class="panel-header-row">
          <h3 class="panel-title">最近项目</h3>
          <button class="view-more" @click="$router.push('/projects')" v-if="!userStore.isStudent || canViewProjects">查看全部</button>
        </div>
        <div class="project-list">
          <div
            v-for="project in recentProjects"
            :key="project.id"
            class="project-item"
            @click="$router.push(`/projects/${project.id}`)"
          >
            <div class="project-info">
              <div class="project-name">{{ project.name }}</div>
              <div class="project-meta">{{ project.studio_name || project.studio }} · {{ formatDate(project.created_at || project.start_date) }}</div>
            </div>
            <el-tag :type="getProjectStatusType(project.status)" size="small" effect="light">
              {{ getProjectStatusText(project.status) }}
            </el-tag>
          </div>
          <div v-if="!recentProjects.length && !loadingData" class="empty-hint">暂无最近项目</div>
          <div v-if="loadingData" class="empty-hint">加载中...</div>
        </div>
      </div>

      <!-- 公告通知 -->
      <div class="notice-panel glass-card">
        <div class="panel-header-row">
          <h3 class="panel-title"><el-icon><Bell /></el-icon> 最新公告</h3>
          <button class="view-more" @click="$router.push('/announcements')">更多</button>
        </div>
        <div class="notice-list">
          <div v-for="notice in notices" :key="notice.id" class="notice-item" @click="viewNotice(notice)">
            <span class="notice-dot"></span>
            <div class="notice-body">
              <span class="notice-title">{{ notice.title }}</span>
              <span class="notice-date">{{ formatDate(notice.published_at || notice.created_at) }}</span>
            </div>
          </div>
          <div v-if="!notices.length && !loadingData" class="empty-hint">暂无公告</div>
        </div>
      </div>

      <!-- 待办任务 - 学生/教师可见 -->
      <div class="tasks-panel glass-card" v-if="userStore.isStudent || userStore.isTeacher">
        <div class="panel-header-row">
          <h3 class="panel-title"><el-icon><List /></el-icon> {{ userStore.isStudent ? '待办事项' : '待审核' }}</h3>
          <button class="view-more" @click="$router.push('/my-tasks')">{{ userStore.isStudent ? '全部' : '处理' }}</button>
        </div>
        <div class="task-list">
          <div v-for="task in pendingTasks" :key="task.id" class="task-item">
            <el-checkbox disabled />
            <div class="task-info">
              <span class="task-name">{{ task.title }}</span>
              <span class="task-deadline">{{ task.due_date ? formatDate(task.due_date) : '' }}</span>
            </div>
            <el-tag size="small" :type="getPriorityTag(task.priority)" effect="plain">
              {{ getPriorityText(task.priority) }}
            </el-tag>
          </div>
          <div v-if="!pendingTasks.length && !loadingData" class="empty-hint">{{ userStore.isStudent ? '暂无待办事项' : '暂无待审核项' }}</div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import {
  OfficeBuilding,
  School,
  Edit,
  List,
  Bell,
  Folder,
  Trophy,
  User,
  Monitor,
  TrendCharts,
  Top,
  Bottom,
  Setting,
  Collection,
  Document
} from '@element-plus/icons-vue'
import { getDashboardStats } from '@/api/dashboard'
import { getProjectList } from '@/api/project'
import { getAnnouncementList } from '@/api/announcement'
import { getMyTasks } from '@/api/task'
import { ElMessage } from 'element-plus'

const userStore = useUserStore()

// 今天日期
const today = ref('')
onMounted(() => {
  const d = new Date()
  const weekDays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  today.value = `${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日 ${weekDays[d.getDay()]}`
  fetchAllData()
})

// 角色问候语
const roleGreeting = computed(() => {
  if (userStore.isAdmin) return '，管理员您好'
  if (userStore.isTeacher) return '，老师好'
  return '，祝您学习愉快！'
})

// ========== 数据加载 ==========
const loadingData = ref(false)

// 统计数据原始值
const dashboardStats = ref<any>(null)
const recentProjects = ref<any[]>([])
const notices = ref<any[]>([])
const pendingTasks = ref<any[]>([])

async function fetchAllData() {
  loadingData.value = true
  try {
    // 并行获取所有数据
    const [statsRes, projectRes, announceRes] = await Promise.allSettled([
      getDashboardStats().catch(() => null),
      getProjectList({ page: 1, size: 5 }).catch(() => null),
      getAnnouncementList({ page: 1, size: 4 }).catch(() => null)
    ])

    // 处理统计数据
    if (statsRes.status === 'fulfilled' && statsRes.value?.code === 200) {
      dashboardStats.value = statsRes.value.data
    }

    // 处理项目数据
    if (projectRes.status === 'fulfilled' && projectRes.value?.code === 200) {
      recentProjects.value = projectRes.value.data?.items || []
    }

    // 处理公告数据
    if (announceRes.status === 'fulfilled' && announceRes.value?.code === 200) {
      notices.value = announceRes.value.data?.items || []
    }

    // 学生/教师：获取任务数据
    if (userStore.isStudent || userStore.isTeacher) {
      const taskRes = await getMyTasks({ page: 1, size: 5 }).catch(() => null)
      if (taskRes?.code === 200) {
        let items = taskRes.data?.items || []
        if (userStore.isTeacher) {
          items = items.filter((t: any) => t.status !== 'done')
        } else {
          items = items.filter((t: any) => t.status !== 'done')
        }
        pendingTasks.value = items
      }
    }
  } catch (e) {
    console.error('加载仪表盘数据失败', e)
  } finally {
    loadingData.value = false
  }
}

// ========== 按角色显示统计卡片 ==========
interface StatItem {
  label: string
  value: string | number
  icon: any
  iconBg: string
  trend?: string
  trendType?: string
}

const displayStats = computed<StatItem[]>(() => {
  const s = dashboardStats.value
  const base: StatItem[] = []

  if (!s) {
    // 无数据时显示默认占位
    return getPlaceholderStats()
  }

  if (userStore.isStudent) {
    base.push(
      { label: '我的工作室', value: s.my_studios ?? s.total_studios ?? '-', icon: School, iconBg: 'linear-gradient(135deg, #a8c8e8, #7aa8d4)', trend: undefined },
      { label: '参与项目', value: s.total_projects ?? '-', icon: Folder, iconBg: 'linear-gradient(135deg, #c4dcf0, #a8c8e8)' },
      { label: '待完成任务', value: (s.pending_tasks ?? pendingTasks.value.length) || '-', icon: List, iconBg: 'linear-gradient(135deg, #f0c8a8, #e8b894)' },
      { label: '成果数', value: s.total_achievements ?? '-', icon: Trophy, iconBg: 'linear-gradient(135deg, #c8e8e4, #98d4cc)' }
    )
  } else if (userStore.isTeacher) {
    base.push(
      { label: '负责工作室', value: s.total_studios ?? '-', icon: School, iconBg: 'linear-gradient(135deg, #a8c8e8, #7aa8d4)' },
      { label: '进行中项目', value: s.total_projects ?? '-', icon: Folder, iconBg: 'linear-gradient(135deg, #c4dcf0, #a8c8e8)' },
      { label: '待审核申请', value: s.pending_applications ?? '-', icon: Edit, iconBg: 'linear-gradient(135deg, #f0c8a8, #e8b894)', trendType: s.pending_applications > 0 ? 'up' : undefined, trend: s.pending_applications > 0 ? `${s.pending_applications} 条` : undefined },
      { label: '今日出勤', value: s.today_attendances ?? '-', icon: User, iconBg: 'linear-gradient(135deg, #c8e8e4, #98d4cc)' }
    )
  } else {
    base.push(
      { label: '用户总数', value: s.total_users ?? '-', icon: User, iconBg: 'linear-gradient(135deg, #c8e8e4, #98d4cc)' },
      { label: '工作室总数', value: s.total_studios ?? '-', icon: School, iconBg: 'linear-gradient(135deg, #a8c8e8, #7aa8d4)' },
      { label: '项目总数', value: s.total_projects ?? '-', icon: Folder, iconBg: 'linear-gradient(135deg, #c4dcf0, #a8c8e8)' },
      { label: '待审核申请', value: s.pending_applications ?? '-', icon: Edit, iconBg: 'linear-gradient(135deg, #f0c8a8, #e8b894)' }
    )
  }

  return base
})

function getPlaceholderStats(): StatItem[] {
  if (userStore.isStudent) {
    return [
      { label: '我的工作室', value: '-', icon: School, iconBg: 'linear-gradient(135deg, #a8c8e8, #7aa8d4)' },
      { label: '参与项目', value: '-', icon: Folder, iconBg: 'linear-gradient(135deg, #c4dcf0, #a8c8e8)' },
      { label: '待完成任务', value: '-', icon: List, iconBg: 'linear-gradient(135deg, #f0c8a8, #e8b894)' },
      { label: '成果数', value: '-', icon: Trophy, iconBg: 'linear-gradient(135deg, #c8e8e4, #98d4cc)' }
    ]
  }
  return [
    { label: '用户总数', value: '-', icon: User, iconBg: 'linear-gradient(135deg, #c8e8e4, #98d4cc)' },
    { label: '工作室', value: '-', icon: School, iconBg: 'linear-gradient(135deg, #a8c8e8, #7aa8d4)' },
    { label: '项目', value: '-', icon: Folder, iconBg: 'linear-gradient(135deg, #c4dcf0, #a8c8e8)' },
    { label: '待审核', value: '-', icon: Edit, iconBg: 'linear-gradient(135deg, #f0c8a8, #e8b894)' }
  ]
}

// ========== 快捷操作 - 按角色 ==========
const quickActions = computed(() => {
  if (userStore.isStudent) {
    return [
      { label: '我的工作室', path: '/my-studios', icon: School, iconBg: 'rgba(122,168,212,0.12)' },
      { label: '项目管理', path: '/projects', icon: Folder, iconBg: 'rgba(122,168,212,0.12)' },
      { label: '我的任务', path: '/my-tasks', icon: List, iconBg: 'rgba(122,168,212,0.12)' },
      { label: '成果展示', path: '/achievements', icon: Trophy, iconBg: 'rgba(122,168,212,0.12)' },
      { label: '考勤管理', path: '/attendance', icon: Monitor, iconBg: 'rgba(122,168,212,0.12)' },
      { label: '消息中心', path: '/messages', icon: Bell, iconBg: 'rgba(122,168,212,0.12)' }
    ]
  }
  if (userStore.isTeacher) {
    return [
      { label: '项目管理', path: '/projects', icon: Folder, iconBg: 'rgba(122,168,212,0.12)' },
      { label: '申请审核', path: '/reviews', icon: Edit, iconBg: 'rgba(122,168,212,0.12)' },
      { label: '工作室管理', path: '/studio-management', icon: Setting, iconBg: 'rgba(122,168,212,0.12)' },
      { label: '招新管理', path: '/recruitment-management', icon: Monitor, iconBg: 'rgba(122,168,212,0.12)' },
      { label: '竞赛管理', path: '/competitions', icon: Trophy, iconBg: 'rgba(122,168,212,0.12)' },
      { label: '数据看板', path: '/dashboard-data', icon: TrendCharts, iconBg: 'rgba(122,168,212,0.12)' }
    ]
  }
  // admin
  return [
    { label: '用户管理', path: '/users', icon: User, iconBg: 'rgba(122,168,212,0.12)' },
    { label: '项目管理', path: '/projects', icon: Folder, iconBg: 'rgba(122,168,212,0.12)' },
    { label: '工作室管理', path: '/studio-management', icon: Setting, iconBg: 'rgba(122,168,212,0.12)' },
    { label: '申请处理', path: '/admin/reviews', icon: Edit, iconBg: 'rgba(122,168,212,0.12)' },
    { label: '数据看板', path: '/dashboard-data', icon: TrendCharts, iconBg: 'rgba(122,168,212,0.12)' },
    { label: '设备管理', path: '/equipment', icon: Monitor, iconBg: 'rgba(122,168,212,0.12)' }
  ]
})

// 学生是否可以查看项目列表
const canViewProjects = computed(() => {
  return recentProjects.value.length > 0
})

// ========== 工具函数 ==========
function formatDate(dateStr: string | undefined): string {
  if (!dateStr) return '-'
  try {
    const d = new Date(dateStr)
    const month = String(d.getMonth() + 1).padStart(2, '0')
    const day = String(d.getDate()).padStart(2, '0')
    return `${month}-${day}`
  } catch { return '-' }
}

function getProjectStatusType(status: string) {
  const m: Record<string, string> = { not_started: 'info', ongoing: '', done: 'success', archived: 'warning' }
  return m[status] || 'info'
}
function getProjectStatusText(status: string) {
  const m: Record<string, string> = { not_started: '未开始', ongoing: '进行中', done: '已完成', archived: '已归档' }
  return m[status] || status
}
function getPriorityTag(priority: string) {
  const m: Record<string, string> = { high: 'danger', medium: 'warning', low: 'info' }
  return m[priority] || 'info'
}
function getPriorityText(priority: string) {
  const m: Record<string, string> = { high: '紧急', medium: '高', low: '普通' }
  return m[priority] || priority
}
function viewNotice(notice: any) {
  // 可以跳转到公告详情或展开
  ElMessage.info(notice.title)
}
</script>

<style scoped>
/* ===== Variables ===== */
.dashboard-page {
  --p: #7aa8d4;
  --pl: #a8c8e8;
  --pd: #5a9ac4;
  --tp: #3d5a6c;
  --ts: #6b8a9a;
  --tm: #94b4c4;
}

/* ===== Welcome Section ===== */
.welcome-section {
  margin-bottom: 24px;
}

.welcome-card {
  position: relative;
  background: linear-gradient(135deg, #7aa8d4 0%, #a8c8e8 45%, #c4dcf0 100%);
  border-radius: 22px;
  padding: 36px 44px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  overflow: hidden;
  box-shadow: 0 12px 48px rgba(122, 168, 212, 0.22), inset 0 1px 0 rgba(255,255,255,0.35);
  animation: fadeInUp 0.55s ease-out;
}

.welcome-deco {
  position: absolute;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
}

.deco-circle {
  position: absolute;
  border-radius: 50%;
  background: rgba(255,255,255,0.1);
}
.dc-1 { width: 180px; height: 180px; top: -50px; right: -30px; }
.dc-2 { width: 100px; height: 100px; bottom: -20px; left: 120px; }

.deco-ring {
  position: absolute;
  border-radius: 50%;
  border: 1px solid rgba(255,255,255,0.1);
}
.dr-1 { width: 240px; height: 240px; top: -60px; right: -60px; }

.welcome-content {
  position: relative;
  z-index: 1;
  color: #fff;
}

.welcome-title {
  font-size: 26px;
  font-weight: 700;
  margin: 0 0 6px;
  letter-spacing: -0.3px;
}

.welcome-subtitle {
  font-size: 14.5px;
  opacity: 0.88;
  margin: 0;
}

.welcome-actions {
  position: relative;
  z-index: 1;
}

.action-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 26px;
  border-radius: 13px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  border: none;
  transition: all 0.3s ease;
  letter-spacing: 0.3px;
}

.action-btn.primary {
  background: rgba(255,255,255,0.92);
  color: var(--pd);
  box-shadow: 0 4px 16px rgba(0,0,0,0.1);
}
.action-btn.primary:hover {
  background: #fff;
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.15);
}

/* ===== Stats Grid ===== */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 18px;
  margin-bottom: 24px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 22px 24px;
  animation: cardFadeIn 0.5s ease-out both;
}

.glass-card {
  background: rgba(255, 255, 255, 0.68);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(168, 200, 232, 0.3);
  border-radius: 18px;
  box-shadow: 0 4px 24px rgba(122, 168, 212, 0.09);
  transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
}
.glass-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 12px 40px rgba(122, 168, 212, 0.15);
}

.stat-icon-wrap {
  width: 52px;
  height: 52px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 26px;
  font-weight: 800;
  color: var(--tp);
  line-height: 1.1;
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.stat-label {
  font-size: 13px;
  color: var(--tm);
  font-weight: 500;
  margin-top: 2px;
}

.stat-trend {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 8px;
}
.stat-trend.up { color: #4a9c6e; background: rgba(74,156,110,0.1); }
.stat-trend.down { color: #c46a5a; background: rgba(196,106,90,0.1); }

/* ===== Main Grid ===== */
.main-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.panel-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--tp);
  margin: 0 0 18px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.panel-header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 18px;
}
.panel-header-row .panel-title {
  margin-bottom: 0;
}

.view-more {
  background: none;
  border: none;
  font-size: 13px;
  color: var(--p);
  font-weight: 600;
  cursor: pointer;
  padding: 5px 12px;
  border-radius: 8px;
  transition: all 0.25s;
}
.view-more:hover {
  background: rgba(122, 168, 212, 0.1);
}

/* Quick Panel */
.quick-panel { padding: 24px; }

.quick-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.quick-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 18px 12px;
  border-radius: 14px;
  background: transparent;
  border: none;
  cursor: pointer;
  transition: all 0.3s ease;
  animation: cardFadeIn 0.5s ease-out both;
}
.quick-item:hover {
  background: rgba(122, 168, 212, 0.07);
  transform: translateY(-2px);
}

.quick-icon {
  width: 46px;
  height: 46px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--pd);
  font-size: 21px;
}

.quick-label {
  font-size: 12.5px;
  color: var(--ts);
  font-weight: 600;
}

/* Recent Panel */
.recent-panel { padding: 24px; }

.project-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.project-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  border-radius: 12px;
  background: rgba(122, 168, 212, 0.03);
  border: 1px solid transparent;
  transition: all 0.25s;
  cursor: pointer;
}
.project-item:hover {
  background: rgba(122, 168, 212, 0.06);
  border-color: rgba(168, 200, 232, 0.25);
}

.project-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--tp);
}
.project-meta {
  font-size: 12px;
  color: var(--tm);
  margin-top: 2px;
}

/* Notice Panel */
.notice-panel { padding: 24px; }

.notice-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.notice-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px 14px;
  border-radius: 11px;
  cursor: pointer;
  transition: all 0.25s;
}
.notice-item:hover {
  background: rgba(122, 168, 212, 0.05);
}

.notice-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--p);
  margin-top: 6px;
  flex-shrink: 0;
}

.notice-body {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex: 1;
  min-width: 0;
}

.notice-title {
  font-size: 13.5px;
  color: var(--tp);
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.notice-date {
  font-size: 12px;
  color: var(--tm);
  flex-shrink: 0;
  margin-left: 12px;
}

/* Tasks Panel */
.tasks-panel { padding: 24px; }

.task-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.task-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  border-radius: 11px;
  transition: all 0.25s;
}
.task-item:hover {
  background: rgba(122, 168, 212, 0.05);
}

.task-info {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-width: 0;
}

.task-name {
  font-size: 13.5px;
  font-weight: 500;
  color: var(--tp);
}
.task-deadline {
  font-size: 11.5px;
  color: var(--tm);
  margin-top: 2px;
}

.empty-hint {
  text-align: center;
  color: var(--tm);
  font-size: 13px;
  padding: 24px;
}

/* ===== Animations ===== */
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes cardFadeIn {
  from { opacity: 0; transform: translateY(12px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ===== Responsive ===== */
@media (max-width: 1400px) {
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
  .quick-grid { grid-template-columns: repeat(3, 1fr); }
}

@media (max-width: 900px) {
  .main-grid { grid-template-columns: 1fr; }
  .welcome-card { flex-direction: column; text-align: center; padding: 28px; }
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
  .quick-grid { grid-template-columns: repeat(2, 1fr); }
}
</style>
