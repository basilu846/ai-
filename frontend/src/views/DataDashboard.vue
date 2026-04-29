<template>
  <div class="data-dashboard">
    <!-- 页面头部 -->
    <div class="dashboard-header">
      <div class="header-content">
        <div class="header-left">
          <h2>数据看板</h2>
          <p>实时掌握工作室运营状态</p>
        </div>
        <div class="header-right">
          <el-select v-model="selectedStudio" placeholder="选择工作室" clearable style="width: 180px" @change="loadAllData" class="studio-select">
            <el-option v-for="s in studios" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
          <el-button type="primary" @click="loadAllData" class="refresh-btn">
            <el-icon><Refresh /></el-icon>
            刷新数据
          </el-button>
        </div>
      </div>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="24" class="stats-row">
      <el-col :span="6">
        <div class="stat-card" @click="handleCardClick('users')">
          <div class="stat-icon blue">
            <el-icon><User /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value" ref="usersCountRef">{{ stats.total_users || 0 }}</span>
            <span class="stat-label">总用户数</span>
          </div>
          <div class="stat-trend up">
            <el-icon><Top /></el-icon>
            <span>+12%</span>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card" @click="handleCardClick('studios')">
          <div class="stat-icon green">
            <el-icon><School /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.total_studios || 0 }}</span>
            <span class="stat-label">工作室数</span>
          </div>
          <div class="stat-trend up">
            <el-icon><Top /></el-icon>
            <span>+5%</span>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card" @click="handleCardClick('projects')">
          <div class="stat-icon orange">
            <el-icon><Folder /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.total_projects || 0 }}</span>
            <span class="stat-label">项目数</span>
          </div>
          <div class="stat-trend up">
            <el-icon><Top /></el-icon>
            <span>+8%</span>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card" @click="handleCardClick('competitions')">
          <div class="stat-icon red">
            <el-icon><Trophy /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.total_competitions || 0 }}</span>
            <span class="stat-label">竞赛数</span>
          </div>
          <div class="stat-trend down">
            <el-icon><Bottom /></el-icon>
            <span>-3%</span>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 第二行统计 -->
    <el-row :gutter="24" class="stats-row">
      <el-col :span="8">
        <div class="stat-card compact">
          <div class="stat-icon cyan">
            <el-icon><Clock /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.today_attendances || 0 }}</span>
            <span class="stat-label">今日签到</span>
          </div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="stat-card compact">
          <div class="stat-icon purple">
            <el-icon><Edit /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.pending_applications || 0 }}</span>
            <span class="stat-label">待审核申请</span>
          </div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="stat-card compact">
          <div class="stat-icon pink">
            <el-icon><UserPlus /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.recruitment_applicants || 0 }}</span>
            <span class="stat-label">招新报名</span>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="24" class="charts-row">
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>项目进度分布</span>
              <el-tag size="small" type="info" effect="plain">实时数据</el-tag>
            </div>
          </template>
          <div ref="projectChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>本周考勤统计</span>
              <el-tag size="small" type="success" effect="plain">本周</el-tag>
            </div>
          </template>
          <div ref="attendanceChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="24" class="charts-row">
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>工作室活跃度</span>
              <el-tag size="small" type="warning" effect="plain">按月统计</el-tag>
            </div>
          </template>
          <div ref="studioChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>招新趋势</span>
              <el-tag size="small" type="primary" effect="plain">年度数据</el-tag>
            </div>
          </template>
          <div ref="recruitmentChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 甘特图 -->
    <el-card shadow="hover" class="gantt-card">
      <template #header>
        <div class="card-header">
          <span>项目进度甘特图</span>
          <el-tag size="small" type="danger" effect="plain">进行中项目</el-tag>
        </div>
      </template>
      <div ref="ganttChartRef" class="gantt-container"></div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { useUserStore } from '@/stores/user'
import { getMyStudios } from '@/api/studio'
import {
  getDashboardStats,
  getProjectProgressStats,
  getAttendanceStats,
  getStudioActivity,
  getRecruitmentTrend,
  getProjectGantt
} from '@/api/dashboard'
import { Refresh, Top, Bottom, User, School, Folder, Trophy, Clock, Edit, Plus } from '@element-plus/icons-vue'

const userStore = useUserStore()
const selectedStudio = ref<number | undefined>(undefined)
const studios = ref<any[]>([])
const loading = ref(false)

const stats = reactive({
  total_users: 0,
  total_studios: 0,
  total_projects: 0,
  total_competitions: 0,
  today_attendances: 0,
  pending_applications: 0,
  recruitment_applicants: 0
})

// 图表 refs
const projectChartRef = ref<HTMLElement | null>(null)
const attendanceChartRef = ref<HTMLElement | null>(null)
const studioChartRef = ref<HTMLElement | null>(null)
const recruitmentChartRef = ref<HTMLElement | null>(null)
const ganttChartRef = ref<HTMLElement | null>(null)

let projectChart: echarts.ECharts | null = null
let attendanceChart: echarts.ECharts | null = null
let studioChart: echarts.ECharts | null = null
let recruitmentChart: echarts.ECharts | null = null
let ganttChart: echarts.ECharts | null = null

onMounted(async () => {
  await nextTick()
  loadStudios()
  initCharts()
  loadAllData()
})

onUnmounted(() => {
  projectChart?.dispose()
  attendanceChart?.dispose()
  studioChart?.dispose()
  recruitmentChart?.dispose()
  ganttChart?.dispose()
})

async function loadStudios() {
  try {
    const res: any = await getMyStudios()
    studios.value = res?.data || []
  } catch (e) { 
    console.warn('获取工作室列表失败，使用空列表', e)
    studios.value = [] 
  }
}

async function loadAllData() {
  loading.value = true
  try {
    // 使用 Promise.allSettled 确保单个API失败不影响其他数据
    const results = await Promise.allSettled([
      loadStats(),
      loadProjectProgress(),
      loadAttendance(),
      loadStudioActivity(),
      loadRecruitmentTrend(),
      loadProjectGantt()
    ])
    // 检查是否有全部失败的情况
    const failedCount = results.filter(r => r.status === 'rejected').length
    if (failedCount > 0) {
      console.warn(`数据看板: ${failedCount}/6 个数据源加载失败`)
    }
  } catch (e) {
    console.error('加载数据失败', e)
  } finally {
    loading.value = false
  }
}

function handleCardClick(type: string) {
  try {
    selectedStudio.value = undefined
    loadAllData()
  } catch (e) {
    console.error('卡片点击操作失败', e)
  }
}

async function loadStats() {
  try {
    const res: any = await getDashboardStats()
    if (res && res.code === 200 && res.data) {
      Object.assign(stats, res.data)
    } else {
      console.warn('统计数据返回异常:', res)
    }
  } catch (e) { console.warn('加载统计数据失败', e) }
}

async function loadProjectProgress() {
  try {
    const res: any = await getProjectProgressStats({ studio_id: selectedStudio.value })
    if (res && res.code === 200 && projectChart) {
      const data = res.data || []
      projectChart.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
        legend: { bottom: '5%', left: 'center' },
        series: [{
          type: 'pie',
          radius: ['40%', '70%'],
          center: ['50%', '45%'],
          avoidLabelOverlap: false,
          itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
          label: { show: true, formatter: '{b}\n{c}个' },
          data: data
        }]
      })
    }
  } catch (e) { console.warn('加载项目进度失败', e) }
}

async function loadAttendance() {
  try {
    const res: any = await getAttendanceStats({ studio_id: selectedStudio.value })
    if (res && res.code === 200 && attendanceChart && res.data) {
      const data = res.data as any[]
      const days = data.map((d: any) => d.day)
      attendanceChart.setOption({
        tooltip: { trigger: 'axis' },
        legend: { data: ['出勤', '迟到', '缺勤'] },
        xAxis: { type: 'category', data: days },
        yAxis: { type: 'value', name: '人数' },
        series: [
          { name: '出勤', type: 'bar', stack: 'total', data: data.map((d: any) => d.present),           itemStyle: { color: '#5a9ac4' } },
          { name: '迟到', type: 'bar', stack: 'total', data: data.map((d: any) => d.late), itemStyle: { color: '#f0c8a8' } },
          { name: '缺勤', type: 'bar', stack: 'total', data: data.map((d: any) => d.absent), itemStyle: { color: '#e08a80' } }
        ]
      })
    }
  } catch (e) { console.warn('加载考勤统计失败', e) }
}

async function loadStudioActivity() {
  try {
    const res: any = await getStudioActivity({ studio_id: selectedStudio.value })
    if (res && res.code === 200 && studioChart && res.data) {
      const data = res.data as any[]
      studioChart.setOption({
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: data.map((d: any) => d.studio_name) },
        yAxis: { type: 'value', name: '活跃度', max: 100 },
        series: [{
          type: 'bar',
          data: data.map((d: any) => d.activity),
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#7aa8d4' },
              { offset: 1, color: '#a8c8e8' }
            ])
          },
          barWidth: '50%'
        }]
      })
    }
  } catch (e) { console.warn('加载工作室活跃度失败', e) }
}

async function loadRecruitmentTrend() {
  try {
    const res: any = await getRecruitmentTrend()
    if (res && res.code === 200 && recruitmentChart && res.data) {
      const data = res.data as any[]
      recruitmentChart.setOption({
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: data.map((d: any) => d.month) },
        yAxis: { type: 'value', name: '人数' },
        series: [{
          type: 'line',
          smooth: true,
          areaStyle: { opacity: 0.3 },
          data: data.map((d: any) => d.count),
          lineStyle: { color: '#7aa8d4', width: 2 },
          itemStyle: { color: '#7aa8d4' }
        }]
      })
    }
  } catch (e) { console.warn('加载招新趋势失败', e) }
}

async function loadProjectGantt() {
  try {
    const res: any = await getProjectGantt({ studio_id: selectedStudio.value })
    if (res && res.code === 200 && ganttChart && res.data) {
      const data = res.data as any[]
      ganttChart.setOption({
        tooltip: {
          formatter: (params: any) => {
            const p = data[params.dataIndex]
            return `${p.project_name}<br/>工作室: ${p.studio_name}<br/>进度: ${p.progress}%`
          }
        },
        xAxis: { type: 'time', axisLabel: { formatter: '{MM}/{dd}' } },
        yAxis: { type: 'category', data: data.map((d: any) => d.project_name) },
        series: [{
          type: 'bar',
          stack: 'total',
          data: data.map((d: any) => ({
            value: [d.start_date, d.end_date],
            itemStyle: {
              color: d.status === 'ongoing' ? '#7aa8d4' : '#5a9ac4'
            }
          }))
        }]
      })
    }
  } catch (e) { console.warn('加载项目甘特图失败', e) }
}

function initCharts() {
  try {
    if (projectChartRef.value) projectChart = echarts.init(projectChartRef.value)
    if (attendanceChartRef.value) attendanceChart = echarts.init(attendanceChartRef.value)
    if (studioChartRef.value) studioChart = echarts.init(studioChartRef.value)
    if (recruitmentChartRef.value) recruitmentChart = echarts.init(recruitmentChartRef.value)
    if (ganttChartRef.value) ganttChart = echarts.init(ganttChartRef.value)
  } catch (e) {
    console.error('初始化图表失败', e)
  }
}
</script>

<style scoped lang="scss">
.data-dashboard {
  padding: 0;
  background: linear-gradient(180deg, #e8f0f8 0%, #f0f6fc 40%, #f5f8fc 100%);
  min-height: calc(100vh - 60px);
}

.dashboard-header {
  background: linear-gradient(135deg, #7aa8d4 0%, #a8c8e8 50%, #c4dcf0 100%);
  padding: 28px 32px;
  margin-bottom: 28px;
  border-radius: 0 0 28px 28px;
  box-shadow: 0 4px 24px rgba(122, 168, 212, 0.20);

  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .header-left {
    h2 {
      font-size: 26px;
      font-weight: 700;
      background: linear-gradient(135deg, #fff 0%, #e8f4fc 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      margin: 0 0 6px;
    }
    p {
      font-size: 14px;
      color: rgba(255, 255, 255, 0.88);
      margin: 0;
    }
  }

  .header-right {
    display: flex;
    gap: 12px;
    align-items: center;

    .studio-select {
      :deep(.el-input__wrapper) {
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(10px);
        box-shadow: 0 2px 10px rgba(122, 168, 212, 0.15), 0 0 0 1px rgba(122, 168, 212, 0.18);
        transition: all 0.3s ease;

        &:hover { box-shadow: 0 4px 16px rgba(122, 168, 212, 0.25); }

        &.is-focus { box-shadow: 0 4px 16px rgba(122, 168, 212, 0.30), 0 0 0 2px rgba(122, 168, 212, 0.35); }
      }
    }

    .refresh-btn {
      border-radius: 11px !important;
      background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
      border: none !important;
      color: #fff !important;
      box-shadow: 0 4px 14px rgba(122, 168, 212, 0.35);
      transition: all 0.3s cubic-bezier(.4, 0, .2, 1);

      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(122, 168, 212, 0.48);
      }
    }
  }
}

.stats-row {
  margin-bottom: 24px;
  padding: 0 24px;
}

.stat-card {
  background: rgba(255, 255, 255, 0.72);
  backdrop-filter: blur(20px);
  border-radius: 18px;
  padding: 22px;
  display: flex;
  align-items: center;
  gap: 16px;
  cursor: pointer;
  transition: all 0.35s cubic-bezier(.4, 0, .2, 1);
  box-shadow: 0 4px 24px rgba(122, 168, 212, 0.10), 0 1px 3px rgba(0, 0, 0, 0.04);
  border: 1px solid rgba(122, 168, 212, 0.18);
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 4px;
    background: linear-gradient(90deg, transparent, rgba(122, 168, 212, 0.45), transparent);
    opacity: 0;
    transition: opacity 0.35s ease;
  }

  &:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 36px rgba(122, 168, 212, 0.18);
    border-color: rgba(122, 168, 212, 0.35);

    &::before { opacity: 1; }
  }

  .stat-icon {
    width: 56px;
    height: 56px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;

    .el-icon {
      font-size: 26px;
      color: #fff;
    }

    &.blue { background: linear-gradient(135deg, #7aa8d4, #5a9ac4); }
    &.green { background: linear-gradient(135deg, #67c23a, #85ce61); }
    &.orange { background: linear-gradient(135deg, #f0c8a8, #e6a23c); }
    &.red { background: linear-gradient(135deg, #f56c6c, #e040fb); }
    &.cyan { background: linear-gradient(135deg, #7aa8d4, #67c23a); }
    &.purple { background: linear-gradient(135deg, #9c7bc8, #7a8b9a); }
    &.pink { background: linear-gradient(135deg, #f44336, #e91e63); }
  }

  .stat-info {
    display: flex;
    flex-direction: column;
    flex: 1;

    .stat-value {
      font-size: 28px;
      font-weight: 700;
      background: linear-gradient(135deg, #3a5070, #5a9ac4);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      line-height: 1.2;
      transition: all 0.35s ease;
    }

    .stat-label {
      font-size: 13px;
      color: #7a8b9a;
      margin-top: 4px;
    }
  }

  .stat-trend {
    display: flex;
    align-items: center;
    gap: 2px;
    font-size: 12px;
    padding: 4px 10px;
    border-radius: 8px;

    &.up {
      color: #67c23a;
      background: rgba(103, 194, 58, 0.10);
    }

    &.down {
      color: #f56c6c;
      background: rgba(245, 108, 108, 0.10);
    }
  }

  &.compact {
    padding: 16px 18px;

    .stat-icon {
      width: 48px;
      height: 48px;
      border-radius: 14px;

      .el-icon { font-size: 22px; }
    }

    .stat-info .stat-value {
      font-size: 24px;
    }
  }
}

.charts-row {
  margin-bottom: 24px;
  padding: 0 24px;
}

.chart-card {
  border-radius: 18px !important;
  border: 1px solid rgba(122, 168, 212, 0.22) !important;
  background: rgba(255, 255, 255, 0.72) !important;
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122, 168, 212, 0.10), 0 1px 3px rgba(0, 0, 0, 0.04);
  transition: all 0.35s cubic-bezier(.4, 0, .2, 1);

  &:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 36px rgba(122, 168, 212, 0.18);
    border-color: rgba(122, 168, 212, 0.35) !important;
  }

  :deep(.el-card__header) {
    padding: 16px 20px;
    border-bottom: 1px solid rgba(122, 168, 212, 0.12);
  }

  :deep(.el-card__body) {
    padding: 16px 20px;
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;

    span {
      font-size: 15px;
      font-weight: 600;
      color: #3a5070;
    }

    :deep(.el-tag) {
      border-radius: 8px !important;
    }
  }
}

.chart-container {
  height: 280px;
  transition: all 0.35s ease;
}

.gantt-card {
  margin: 0 24px 24px;
  border-radius: 18px !important;
  border: 1px solid rgba(122, 168, 212, 0.22) !important;
  background: rgba(255, 255, 255, 0.72) !important;
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122, 168, 212, 0.10), 0 1px 3px rgba(0, 0, 0, 0.04);
  transition: all 0.35s cubic-bezier(.4, 0, .2, 1);

  &:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 36px rgba(122, 168, 212, 0.18);
  }

  :deep(.el-card__header) {
    padding: 16px 20px;
    border-bottom: 1px solid rgba(122, 168, 212, 0.12);
  }

  :deep(.el-card__body) {
    padding: 16px 20px;
  }

  .card-header {
    span { font-size: 15px; font-weight: 600; color: #3a5070; }
    :deep(.el-tag) { border-radius: 8px !important; }
  }
}

.gantt-container {
  height: 250px;
}

.el-button--primary {
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
  border: none !important;
  border-radius: 11px !important;
  box-shadow: 0 4px 14px rgba(122,168,212,0.35);
  color: #fff !important;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(122,168,212,0.45);
  }
}

@keyframes cardFadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}

.stats-row, .charts-row, .gantt-card {
  animation: cardFadeIn 0.5s ease-out both;
}

.stats-row:nth-child(2) { animation-delay: 0.08s; }
.stats-row:nth-child(3) { animation-delay: 0.16s; }
.charts-row:nth-child(4) { animation-delay: 0.24s; }
.charts-row:nth-child(5) { animation-delay: 0.32s; }
.gantt-card { animation-delay: 0.4s; }
</style>