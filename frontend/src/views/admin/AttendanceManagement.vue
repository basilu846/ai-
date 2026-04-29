<template>
  <div class="attendance-management">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h2>考勤管理</h2>
          <p>{{ isStudent ? '记录您的每日签到情况' : '管理所有成员的考勤记录' }}</p>
        </div>
        <div class="header-actions" v-if="isStudent">
          <el-button type="primary" @click="handleCheckIn" class="check-btn check-in">
            <el-icon><Position /></el-icon>
            签到
          </el-button>
          <el-button @click="handleCheckOut" class="check-btn check-out">
            <el-icon><Top /></el-icon>
            签退
          </el-button>
        </div>
      </div>
    </div>

    <!-- 考勤操作卡片 -->
    <el-row :gutter="20" class="action-cards" v-if="isStudent">
      <el-col :span="12">
        <el-card shadow="hover" class="action-card checkin-card" @click="handleCheckIn">
          <div class="action-card-content">
            <div class="action-icon checkin">
              <el-icon><Position /></el-icon>
            </div>
            <div class="action-info">
              <h3>签到</h3>
              <p>开始今日考勤记录</p>
            </div>
            <div class="action-arrow">
              <el-icon><Right /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="action-card checkout-card" @click="handleCheckOut">
          <div class="action-card-content">
            <div class="action-icon checkout">
              <el-icon><Top /></el-icon>
            </div>
            <div class="action-info">
              <h3>签退</h3>
              <p>结束今日考勤</p>
            </div>
            <div class="action-arrow">
              <el-icon><Right /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 今日统计 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <div class="stat-card present">
          <div class="stat-icon">
            <el-icon><CircleCheck /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ todayStats.present }}</span>
            <span class="stat-label">今日出勤</span>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card late">
          <div class="stat-icon">
            <el-icon><Clock /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ todayStats.late }}</span>
            <span class="stat-label">今日迟到</span>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card absent">
          <div class="stat-icon">
            <el-icon><CircleClose /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ todayStats.absent }}</span>
            <span class="stat-label">今日缺勤</span>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card hours">
          <div class="stat-icon">
            <el-icon><Timer /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ todayStats.totalHours }}</span>
            <span class="stat-label">总时长(小时)</span>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 筛选 -->
    <el-card class="filter-card" shadow="never" v-if="!isStudent">
      <el-form :inline="true" :model="filterParams">
        <el-form-item label="日期">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            style="width: 280px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData" class="search-btn">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetFilter" class="reset-btn">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 考勤记录 -->
    <el-card class="table-card" shadow="never" v-loading="loading">
      <el-table :data="tableData" stripe style="width: 100%">
        <el-table-column prop="user_name" label="姓名" width="120">
          <template #default="{ row }">
            <div class="user-cell">
              <el-avatar :size="32" class="user-avatar">{{ row.user_name?.charAt(0) }}</el-avatar>
              <span>{{ row.user_name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="student_id" label="学号" width="120" />
        <el-table-column prop="studio_name" label="工作室" min-width="120" />
        <el-table-column prop="date" label="考勤日期" width="120">
          <template #default="{ row }">
            <span class="date-text">{{ formatDate(row.date) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="check_in_time" label="签到时间" width="100">
          <template #default="{ row }">
            <span v-if="row.check_in_time" class="time-text checkin">{{ formatTime(row.check_in_time) }}</span>
            <span v-else class="no-time">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="check_out_time" label="签退时间" width="100">
          <template #default="{ row }">
            <span v-if="row.check_out_time" class="time-text checkout">{{ formatTime(row.check_out_time) }}</span>
            <span v-else class="no-time">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="duration_hours" label="时长" width="80" align="center">
          <template #default="{ row }">
            <span class="duration">{{ row.duration_hours || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small" effect="dark" round>
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination" v-if="total > 0">
        <el-pagination
          background
          layout="total, prev, pager, next"
          :total="total"
          v-model:current-page="filterParams.page"
          :page-size="filterParams.size"
          @current-change="loadData"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { getAttendanceList, checkIn, checkOut } from '@/api/attendance'
import { Position, Top, Right, Clock, CircleCheck, CircleClose, Timer, Search } from '@element-plus/icons-vue'

const userStore = useUserStore()
const isStudent = computed(() => userStore.isStudent)

const loading = ref(false)
const tableData = ref<any[]>([])
const total = ref(0)
const dateRange = ref<[string, string] | null>(null)

const todayStats = ref({ present: 0, late: 0, absent: 0, totalHours: 0 })

const filterParams = ref({
  start_date: undefined as string | undefined,
  end_date: undefined as string | undefined,
  page: 1,
  size: 10
})

onMounted(() => {
  loadData()
})

async function loadData() {
  if (dateRange.value) {
    filterParams.value.start_date = dateRange.value[0]
    filterParams.value.end_date = dateRange.value[1]
  }
  loading.value = true
  try {
    const params = { ...filterParams.value }
    const res = await getAttendanceList(params)
    tableData.value = res.data?.items || []
    total.value = res.data?.total || 0
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

function resetFilter() {
  dateRange.value = null
  filterParams.value = { start_date: undefined, end_date: undefined, page: 1, size: 10 }
  loadData()
}

async function handleCheckIn() {
  try {
    const res = await checkIn()
    ElMessage.success(res.message || '签到成功')
    loadData()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '签到失败')
  }
}

async function handleCheckOut() {
  try {
    const res = await checkOut()
    ElMessage.success(res.message || '签退成功')
    loadData()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '签退失败')
  }
}

function formatDate(date: string) {
  return date ? new Date(date).toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' }) : '-'
}

function formatTime(time: string) {
  return time ? new Date(time).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) : '-'
}

function getStatusType(status: string) {
  const map: Record<string, string> = { present: 'success', absent: 'danger', late: 'warning', leave: 'info', early: 'warning' }
  return map[status] || 'info'
}

function getStatusText(status: string) {
  const map: Record<string, string> = { present: '出勤', absent: '缺勤', late: '迟到', leave: '请假', early: '早退' }
  return map[status] || status
}
</script>

<style scoped lang="scss">
.attendance-management {
  padding: 24px;
  min-height: calc(100vh - 120px);
  position: relative;
}

.page-header {
  background: rgba(255,255,255,0.72);
  border-radius: 18px;
  padding: 24px;
  margin-bottom: 24px;
  border: 1px solid rgba(122,168,212,0.18);
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122,168,212,0.08);

  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;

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

    .header-actions {
      display: flex;
      gap: 12px;
    }
  }
}

.check-btn {
  padding: 12px 24px;
  border-radius: 11px !important;
  font-size: 15px;
  transition: all 0.3s ease;

  &.check-in {
    background: linear-gradient(135deg, #67c23a, #85ce61) !important;
    border: none !important;
    color: #fff;

    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 6px 20px rgba(103,194,58,0.4);
    }
  }

  &.check-out {
    background: linear-gradient(135deg, #f56c6c, #e87872) !important;
    border: none !important;
    color: #fff;

    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 6px 20px rgba(245,108,108,0.4);
    }
  }
}

.action-cards { margin-bottom: 24px; }

.action-card {
  border-radius: 18px !important;
  border: 1px solid rgba(122,168,212,0.22) !important;
  background: rgba(255,255,255,0.72) !important;
  backdrop-filter: blur(20px);
  cursor: pointer;
  transition: all 0.35s cubic-bezier(.4,0,.2,1);

  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 36px rgba(122,168,212,0.2);
    border-color: rgba(122,168,212,0.35) !important;
  }

  &.checkin-card:hover {
    background: rgba(103,194,58,0.08) !important;
  }

  &.checkout-card:hover {
    background: rgba(245,108,108,0.08) !important;
  }

  .action-card-content {
    display: flex;
    align-items: center;
    gap: 16px;

    .action-icon {
      width: 56px;
      height: 56px;
      border-radius: 14px;
      display: flex;
      align-items: center;
      justify-content: center;

      .el-icon { font-size: 28px; color: #fff; }

      &.checkin {
        background: linear-gradient(135deg, #67c23a, #85ce61);
      }

      &.checkout {
        background: linear-gradient(135deg, #f56c6c, #e87872);
      }
    }

    .action-info {
      flex: 1;

      h3 {
        font-size: 18px;
        font-weight: 600;
        color: #3a5070;
        margin: 0 0 4px;
      }

      p {
        font-size: 13px;
        color: #7a8b9a;
        margin: 0;
      }
    }

    .action-arrow {
      .el-icon { font-size: 20px; color: #c0c4cc; }
    }
  }
}

.stats-row { margin-bottom: 24px; }

.stat-card {
  background: rgba(255,255,255,0.72);
  border: 1px solid rgba(122,168,212,0.18);
  border-radius: 16px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122,168,212,0.08);
  transition: all 0.35s cubic-bezier(.4,0,.2,1);
  animation: cardFadeIn 0.5s ease-out both;

  &:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 28px rgba(122,168,212,0.16);
  }

  .stat-icon {
    width: 52px;
    height: 52px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;

    .el-icon { font-size: 24px; color: #fff; }

    &.present { background: linear-gradient(135deg, #67c23a, #85ce61); }
    &.late { background: linear-gradient(135deg, #e6a23c, #f0c060); }
    &.absent { background: linear-gradient(135deg, #f56c6c, #e87872); }
    &.hours { background: linear-gradient(135deg, #7aa8d4, #5a9ac4); }
  }

  .stat-info {
    display: flex;
    flex-direction: column;

    .stat-value {
      font-size: 26px;
      font-weight: 700;
      color: #3a5070;
    }

    .stat-label {
      font-size: 13px;
      color: #7a8b9a;
      margin-top: 2px;
    }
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

  :deep(.el-card__body) { padding: 16px 20px; }

  :deep(.el-input__wrapper) {
    border-radius: 12px;
    box-shadow: 0 2px 10px rgba(122,168,212,0.12), 0 0 0 1px rgba(122,168,212,0.15);
    transition: all 0.3s ease;

    &:focus-within {
      box-shadow: 0 4px 16px rgba(122,168,212,0.25), 0 0 0 2px rgba(122,168,212,0.3);
    }
  }

  .search-btn {
    background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
    border: none !important;
    border-radius: 11px !important;
    box-shadow: 0 4px 14px rgba(122,168,212,0.35);
  }

  .reset-btn {
    border-radius: 11px !important;
    border: 1px solid rgba(122,168,212,0.3) !important;
    color: #7aa8d4 !important;
    background: rgba(255,255,255,0.8) !important;
    transition: all 0.3s ease;

    &:hover {
      color: #5a9ac4 !important;
      border-color: #7aa8d4 !important;
      background: rgba(122,168,212,0.08) !important;
      transform: translateY(-1px);
    }
  }
}

.table-card {
  :deep(.el-card__body) { padding: 0; }

  .user-cell {
    display: flex;
    align-items: center;
    gap: 10px;

    .user-avatar {
      background: linear-gradient(135deg, #7aa8d4, #5a9ac4);
      color: #fff;
      font-size: 13px;
    }
  }

  .date-text { color: #5a6878; font-size: 14px; }

  .time-text {
    font-size: 13px;
    font-weight: 500;
    padding: 3px 8px;
    border-radius: 6px;

    &.checkin {
      color: #67c23a;
      background: rgba(103,194,58,0.1);
    }

    &.checkout {
      color: #f56c6c;
      background: rgba(245,108,108,0.1);
    }
  }

  .no-time { color: #c0c4cc; }
  .duration { color: #7aa8d4; font-weight: 500; }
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
  display: flex;
  justify-content: center;
  padding: 20px 0;
}

:deep(.el-pagination) {
  .is-active {
    background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
    box-shadow: 0 3px 10px rgba(122,168,212,0.35);
  }
}

.el-tag { border-radius: 8px !important; }

@keyframes cardFadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>