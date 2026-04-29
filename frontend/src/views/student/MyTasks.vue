<template>
  <div class="my-tasks">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h2>我的任务</h2>
          <p>追踪和管理您的项目任务</p>
        </div>
      </div>
      <el-tabs v-model="activeTab" @tab-change="handleTabChange" class="task-tabs">
        <el-tab-pane name="all">
          <template #label>
            <span class="tab-label">
              <el-icon><List /></el-icon>
              全部
            </span>
          </template>
        </el-tab-pane>
        <el-tab-pane name="pending">
          <template #label>
            <span class="tab-label">
              <el-icon><Clock /></el-icon>
              待处理
            </span>
          </template>
        </el-tab-pane>
        <el-tab-pane name="in_progress">
          <template #label>
            <span class="tab-label">
              <el-icon><Loading /></el-icon>
              进行中
            </span>
          </template>
        </el-tab-pane>
        <el-tab-pane name="done">
          <template #label>
            <span class="tab-label">
              <el-icon><CircleCheck /></el-icon>
              已完成
            </span>
          </template>
        </el-tab-pane>
      </el-tabs>
    </div>

    <!-- 任务列表 -->
    <div class="task-list" v-loading="loading">
      <el-empty v-if="!loading && tasks.length === 0" :description="getEmptyText()" />

      <TransitionGroup name="task">
        <el-card
          v-for="(task, index) in tasks"
          :key="task.id"
          class="task-card"
          :class="{ 'is-done': task.status === 'done' }"
          :style="{ animationDelay: `${index * 0.05}s` }"
        >
          <div class="task-content">
            <div class="task-main">
              <div class="task-checkbox" @click="updateStatus(task)" v-if="task.status !== 'done'">
                <el-icon><More /></el-icon>
              </div>
              <div class="task-checkbox done" v-else>
                <el-icon><CircleCheck /></el-icon>
              </div>

              <div class="task-info">
                <div class="task-header">
                  <span class="task-title">{{ task.title }}</span>
                  <el-tag size="small" :type="getPriorityType(task.priority)" effect="dark" round>
                    {{ getPriorityText(task.priority) }}
                  </el-tag>
                </div>

                <div class="task-meta">
                  <span class="meta-item">
                    <el-icon><Folder /></el-icon>
                    {{ task.project_name }}
                  </span>
                  <span class="meta-item">
                    <el-icon><OfficeBuilding /></el-icon>
                    {{ task.studio_name }}
                  </span>
                  <span class="meta-item due" v-if="task.due_date">
                    <el-icon><Calendar /></el-icon>
                    {{ formatDueDate(task.due_date) }}
                  </span>
                </div>
              </div>
            </div>

            <div class="task-actions">
              <el-button
                type="primary"
                size="small"
                :disabled="task.status === 'done'"
                @click="updateStatus(task)"
                :class="getActionClass(task.status)"
              >
                <el-icon v-if="task.status === 'pending'"><VideoPlay /></el-icon>
                <el-icon v-else-if="task.status === 'in_progress'"><CircleCheck /></el-icon>
                {{ getStatusButtonText(task.status) }}
              </el-button>
            </div>
          </div>
        </el-card>
      </TransitionGroup>
    </div>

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
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getMyTasks, updateTaskStatus } from '@/api/task'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Folder, OfficeBuilding, List, Clock, Loading, CircleCheck, Calendar, VideoPlay, More } from '@element-plus/icons-vue'

const loading = ref(false)
const activeTab = ref('all')
const page = ref(1)
const size = ref(10)
const total = ref(0)
const tasks = ref<any[]>([])

function getEmptyText() {
  const textMap: Record<string, string> = {
    all: '暂无任务',
    pending: '暂无待处理任务',
    in_progress: '暂无进行中任务',
    done: '暂无已完成任务'
  }
  return textMap[activeTab.value] || '暂无任务'
}

function getPriorityType(priority: string) {
  const typeMap: Record<string, string> = {
    high: 'danger',
    medium: 'warning',
    low: 'info'
  }
  return typeMap[priority] || 'info'
}

function getPriorityText(priority: string) {
  const textMap: Record<string, string> = {
    high: '高优先级',
    medium: '中优先级',
    low: '低优先级'
  }
  return textMap[priority] || priority
}

function getStatusButtonText(status: string) {
  const textMap: Record<string, string> = {
    pending: '开始任务',
    in_progress: '完成任务',
    done: '已完成'
  }
  return textMap[status] || status
}

function getActionClass(status: string) {
  return status === 'pending' ? 'start-btn' : status === 'in_progress' ? 'finish-btn' : ''
}

function formatDueDate(dateStr: string) {
  const date = new Date(dateStr)
  const now = new Date()
  const diff = date.getTime() - now.getTime()
  const days = Math.ceil(diff / (1000 * 60 * 60 * 24))

  if (days < 0) {
    return `已逾期 ${Math.abs(days)} 天`
  } else if (days === 0) {
    return '今日截止'
  } else if (days === 1) {
    return '明日截止'
  } else {
    return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })
  }
}

async function fetchData() {
  loading.value = true
  try {
    const res: any = await getMyTasks({ page: page.value, size: size.value })
    if (res && res.code === 200) {
      let items = res.data?.items || []
      if (!Array.isArray(items)) items = []
      if (activeTab.value !== 'all') {
        items = items.filter((t: any) => t.status === activeTab.value)
      }
      tasks.value = items
      total.value = res.data?.total || 0
    } else {
      console.warn('获取任务列表返回:', res)
      tasks.value = []
      total.value = 0
    }
  } catch (error: any) {
    console.error('获取任务列表失败', error)
    tasks.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

async function updateStatus(task: any) {
  const nextStatus: Record<string, string> = {
    pending: 'in_progress',
    in_progress: 'done'
  }
  const newStatus = nextStatus[task.status]
  if (!newStatus) return

  const actionText = newStatus === 'in_progress' ? '开始' : '完成'
  try {
    await ElMessageBox.confirm(`确定要${actionText}该任务吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const res: any = await updateTaskStatus(task.id, newStatus)
    if (res && res.code === 200) {
      ElMessage.success(`任务已${actionText}`)
      fetchData()
    } else {
      ElMessage.info('操作已提交')
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('更新任务状态失败:', error)
      ElMessage.error(error?.message || error?.response?.data?.detail || '更新失败，请稍后重试')
    }
  }
}

function handleTabChange() {
  page.value = 1
  fetchData()
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped lang="scss">
.my-tasks {
  padding: 24px;
  min-height: calc(100vh - 120px);
  background: linear-gradient(135deg, #eef5fb 0%, #f0f4f8 50%, #f5f8fc 100%);
}

.page-header {
  background: rgba(255,255,255,0.72) !important;
  backdrop-filter: blur(20px);
  border-radius: 18px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 4px 24px rgba(122,168,212,0.08), 0 1px 3px rgba(0,0,0,0.03);
  border: 1px solid rgba(122,168,212,0.15);

  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;

    .header-left {
      h2 {
        font-size: 26px;
        font-weight: 700;
        background: linear-gradient(135deg, #5a9ac4, #7aa8d4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 4px;
      }
      p {
        font-size: 14px;
        color: #7a8b9a;
        margin: 0;
      }
    }
  }

  :deep(.task-tabs) {
    .el-tabs__header {
      margin: 0;
    }
    .el-tabs__nav-wrap::after {
      display: none;
    }
    .el-tabs__item {
      font-size: 15px;
      color: #7a8b9a;
      &.is-active {
        color: #5a9ac4;
        font-weight: 600;
      }
    }
    .el-tabs__active-bar {
      background: linear-gradient(135deg, #7aa8d4 0%, #5a9ac4 100%);
      height: 3px;
      border-radius: 2px;
    }
  }
}

.tab-label {
  display: flex;
  align-items: center;
  gap: 6px;
}

.task-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.task-card {
  border-radius: 18px !important;
  border: 1px solid rgba(122,168,212,0.22) !important;
  background: rgba(255,255,255,0.72) !important;
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122,168,212,0.10), 0 1px 3px rgba(0,0,0,0.04);
  transition: all 0.35s cubic-bezier(.4,0,.2,1);
  animation: cardFadeIn 0.45s ease-out both;

  &:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 36px rgba(122,168,212,0.18);
    border-color: rgba(122,168,212,0.35) !important;
  }

  &.is-done {
    opacity: 0.7;
    .task-title {
      text-decoration: line-through;
      color: #909399;
    }
  }

  :deep(.el-card__body) {
    padding: 16px 20px;
  }
}

.task-content {
  display: flex;
  justify-content: space-between;
  align-items: center;

  .task-main {
    display: flex;
    align-items: center;
    gap: 14px;
    flex: 1;
  }

  .task-checkbox {
    width: 26px;
    height: 26px;
    border-radius: 50%;
    border: 2px solid rgba(122,168,212,0.35);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.3s ease;
    color: rgba(122,168,212,0.4);

    &:hover {
      border-color: #7aa8d4;
      color: #7aa8d4;
      box-shadow: 0 2px 8px rgba(122,168,212,0.25);
    }

    &.done {
      background: linear-gradient(135deg, #67c23a, #85ce61);
      border-color: #67c23a;
      color: #fff;
    }
  }

  .task-info {
    flex: 1;

    .task-header {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 8px;

      .task-title {
        font-size: 15px;
        font-weight: 600;
        color: #3a5570;
        transition: all 0.3s;
      }
    }

    .task-meta {
      display: flex;
      flex-wrap: wrap;
      gap: 16px;

      .meta-item {
        display: flex;
        align-items: center;
        gap: 5px;
        font-size: 13px;
        color: #7a8b9a;

        .el-icon {
          font-size: 14px;
          color: #7aa8d4;
        }

        &.due {
          color: #e6a23c;
        }
      }
    }
  }

  .task-actions {
    .start-btn {
      background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
      border: none !important;
      border-radius: 11px !important;
      box-shadow: 0 4px 14px rgba(122,168,212,0.35);
      color: #fff;
      &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(122,168,212,0.45); opacity: 1; }
    }

    .finish-btn {
      background: linear-gradient(135deg, #67c23a, #85ce61) !important;
      border: none !important;
      border-radius: 11px !important;
      box-shadow: 0 4px 14px rgba(103,194,58,0.35);
      color: #fff;
      &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(103,194,58,0.45); opacity: 1; }
    }

    :deep(.el-button--primary) {
      background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
      border: none !important;
      border-radius: 11px !important;
      box-shadow: 0 4px 14px rgba(122,168,212,0.35);
      transition: all 0.3s ease;
      color: #fff !important;
      &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(122,168,212,0.45); }
    }
  }
}

.pagination {
  display: flex;
  justify-content: center;
  padding: 28px 0;

  :deep(.el-pagination .is-active) {
    background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
    box-shadow: 0 3px 10px rgba(122,168,212,0.35);
  }
}

.el-tag {
  border-radius: 8px !important;
}

@keyframes cardFadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}

.task-enter-active,
.task-leave-active {
  transition: all 0.4s cubic-bezier(.4,0,.2,1);
}

.task-enter-from,
.task-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}
</style>