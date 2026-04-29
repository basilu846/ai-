<template>
  <div class="reviews">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h2>申请审核</h2>
          <p>处理工作室成员加入申请</p>
        </div>
      </div>
      <el-tabs v-model="activeTab" @tab-change="fetchData" class="status-tabs">
        <el-tab-pane name="pending">
          <template #label>
            <span class="tab-label">
              <el-icon><Clock /></el-icon>
              待审核
              <el-badge :value="pendingCount" :hidden="pendingCount === 0" class="badge" />
            </span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="已通过" name="approved" />
        <el-tab-pane label="已拒绝" name="rejected" />
      </el-tabs>
    </div>

    <!-- 申请列表 -->
    <div class="application-list" v-loading="loading">
      <el-empty v-if="!loading && applications.length === 0" :description="activeTab === 'pending' ? '暂无待审核申请' : '暂无申请记录'" />

      <TransitionGroup name="card">
        <el-card
          v-for="(app, index) in applications"
          :key="app.id"
          class="application-card"
          :style="{ animationDelay: `${index * 0.05}s` }"
        >
          <template #header>
            <div class="card-header">
              <div class="studio-info">
                <div class="studio-avatar">
                  <el-icon><OfficeBuilding /></el-icon>
                </div>
                <div class="studio-detail">
                  <span class="studio-name">{{ app.studio_name }}</span>
                  <span class="apply-time">申请于 {{ formatDate(app.created_at) }}</span>
                </div>
              </div>
              <el-tag :type="getStatusType(app.status)" effect="dark" round>
                {{ getStatusText(app.status) }}
              </el-tag>
            </div>
          </template>

          <div class="application-content">
            <div class="applicant-info">
              <el-avatar :size="48" class="applicant-avatar">{{ app.name?.charAt(0) }}</el-avatar>
              <div class="applicant-detail">
                <span class="applicant-name">{{ app.name }}</span>
                <span class="applicant-id">学号: {{ app.student_id }}</span>
              </div>
            </div>

            <div class="apply-reason" v-if="app.apply_reason">
              <div class="reason-label">
                <el-icon><ChatLineSquare /></el-icon>
                申请理由
              </div>
              <div class="reason-content">{{ app.apply_reason }}</div>
            </div>

            <div class="review-info" v-if="app.reviewed_at || app.reject_reason">
              <div class="info-item" v-if="app.reviewed_at">
                <el-icon><Check /></el-icon>
                审核于 {{ formatDate(app.reviewed_at) }}
              </div>
              <div class="info-item reject" v-if="app.reject_reason">
                <el-icon><Close /></el-icon>
                拒绝原因: {{ app.reject_reason }}
              </div>
            </div>
          </div>

          <div class="card-footer" v-if="activeTab === 'pending'">
            <el-button type="danger" plain @click="showRejectDialog(app)" class="reject-btn">
              <el-icon><Close /></el-icon>
              拒绝
            </el-button>
            <el-button type="success" @click="handleApprove(app)" class="approve-btn">
              <el-icon><Check /></el-icon>
              通过申请
            </el-button>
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

    <!-- 拒绝原因弹窗 -->
    <el-dialog v-model="rejectDialogVisible" title="拒绝申请" width="450px" class="reject-dialog">
      <div class="reject-dialog-content">
        <div class="warning-icon">
          <el-icon><Warning /></el-icon>
        </div>
        <p>确定要拒绝 <strong>{{ currentApp?.name }}</strong> 加入 <strong>{{ currentApp?.studio_name }}</strong> 的申请吗？</p>
      </div>
      <el-form ref="rejectFormRef" :model="rejectForm" :rules="rejectRules">
        <el-form-item label="拒绝原因" prop="reason">
          <el-input
            v-model="rejectForm.reason"
            type="textarea"
            :rows="3"
            placeholder="请输入拒绝原因，以便申请人了解情况"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="rejectDialogVisible = false" plain>取消</el-button>
        <el-button type="danger" :loading="submitting" @click="submitReject">
          确认拒绝
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { getApplications, reviewApplication } from '@/api/studio'
import { ElMessage, ElMessageBox, FormInstance, FormRules } from 'element-plus'
import { Clock, Check, Close, OfficeBuilding, ChatLineSquare, Warning } from '@element-plus/icons-vue'

const loading = ref(false)
const activeTab = ref('pending')
const page = ref(1)
const size = ref(10)
const total = ref(0)
const applications = ref<any[]>([])

const pendingCount = computed(() => {
  if (activeTab.value !== 'pending') return 0
  return total.value
})

const rejectDialogVisible = ref(false)
const submitting = ref(false)
const currentApp = ref<any>(null)
const rejectFormRef = ref<FormInstance>()

const rejectForm = reactive({
  reason: ''
})

const rejectRules: FormRules = {
  reason: [{ required: true, message: '请输入拒绝原因', trigger: 'blur' }]
}

function formatDate(dateStr: string) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

function getStatusType(status: string) {
  const typeMap: Record<string, string> = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger'
  }
  return typeMap[status] || 'info'
}

function getStatusText(status: string) {
  const textMap: Record<string, string> = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已拒绝'
  }
  return textMap[status] || status
}

async function fetchData() {
  loading.value = true
  try {
    const res = await getApplications({
      status: activeTab.value,
      page: page.value,
      size: size.value
    })
    if (res.code === 200) {
      applications.value = res.data?.items || []
      total.value = res.data?.total || 0
    }
  } catch (error) {
    console.error('获取申请列表失败', error)
  } finally {
    loading.value = false
  }
}

async function handleApprove(app: any) {
  try {
    await ElMessageBox.confirm(
      `确定要通过 ${app.name} 加入 ${app.studio_name} 的申请吗？`,
      '通过申请',
      {
        confirmButtonText: '确定通过',
        cancelButtonText: '取消',
        type: 'success'
      }
    )

    const res = await reviewApplication(app.id, { action: 'approve' })
    if (res.code === 200) {
      ElMessage.success('已通过申请')
      fetchData()
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '操作失败')
    }
  }
}

function showRejectDialog(app: any) {
  currentApp.value = app
  rejectForm.reason = ''
  rejectDialogVisible.value = true
}

async function submitReject() {
  if (!rejectFormRef.value) return

  await rejectFormRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      const res = await reviewApplication(currentApp.value.id, {
        action: 'reject',
        reject_reason: rejectForm.reason
      })
      if (res.code === 200) {
        ElMessage.success('已拒绝申请')
        rejectDialogVisible.value = false
        fetchData()
      }
    } catch (error: any) {
      ElMessage.error(error.message || '操作失败')
    } finally {
      submitting.value = false
    }
  })
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped lang="scss">
.reviews {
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

  :deep(.status-tabs) {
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

  .badge {
    margin-left: 4px;
  }
}

.application-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.application-card {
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

  :deep(.el-card__header) {
    padding: 16px 20px;
    border-bottom: 1px solid rgba(122,168,212,0.12);
  }

  :deep(.el-card__body) {
    padding: 20px;
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;

    .studio-info {
      display: flex;
      align-items: center;
      gap: 12px;

      .studio-avatar {
        width: 44px;
        height: 44px;
        border-radius: 12px;
        background: linear-gradient(135deg, #7aa8d4 0%, #5a9ac4 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
        font-size: 20px;
        box-shadow: 0 3px 10px rgba(122,168,212,0.25);
      }

      .studio-detail {
        display: flex;
        flex-direction: column;

        .studio-name {
          font-size: 16px;
          font-weight: 600;
          color: #3a5570;
        }

        .apply-time {
          font-size: 12px;
          color: #7a8b9a;
          margin-top: 2px;
        }
      }
    }
  }
}

.application-content {
  .applicant-info {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 16px;

    .applicant-avatar {
      background: linear-gradient(135deg, #7aa8d4, #a8c8e8) !important;
      color: #fff;
      font-size: 18px;
      font-weight: 600;
      box-shadow: 0 3px 10px rgba(122,168,212,0.25);
    }

    .applicant-detail {
      display: flex;
      flex-direction: column;

      .applicant-name {
        font-size: 16px;
        font-weight: 500;
        color: #3a5570;
      }

      .applicant-id {
        font-size: 13px;
        color: #7a8b9a;
        margin-top: 2px;
      }
    }
  }

  .apply-reason {
    background: rgba(122,168,212,0.06);
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 14px;
    border: 1px solid rgba(122,168,212,0.10);

    .reason-label {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 13px;
      color: #5a9ac4;
      font-weight: 500;
      margin-bottom: 8px;
    }

    .reason-content {
      font-size: 14px;
      color: #4a6080;
      line-height: 1.6;
    }
  }

  .review-info {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;

    .info-item {
      display: flex;
      align-items: center;
      gap: 4px;
      font-size: 13px;
      color: #67c23a;

      &.reject {
        color: #f56c6c;
      }
    }
  }
}

.card-footer {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid rgba(122,168,212,0.12);
  display: flex;
  gap: 12px;
  justify-content: flex-end;

  .approve-btn {
    background: linear-gradient(135deg, #67c23a, #85ce61) !important;
    border: none !important;
    border-radius: 11px !important;
    box-shadow: 0 4px 14px rgba(103,194,58,0.35);
    color: #fff;
    &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(103,194,58,0.45); opacity: 1; }
  }

  .reject-btn {
    border-radius: 11px !important;
    border-color: #f56c6c;
    color: #f56c6c;
    &:hover {
      background: rgba(245, 108, 108, 0.08);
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

.reject-dialog {
  :deep(.el-dialog) {
    border-radius: 20px;
    backdrop-filter: blur(30px);
    background: rgba(255,255,255,0.95);
    border: 1px solid rgba(122,168,212,0.2);
  }

  .reject-dialog-content {
    text-align: center;
    padding: 20px 0;

    .warning-icon {
      width: 60px;
      height: 60px;
      border-radius: 50%;
      background: rgba(245, 108, 108, 0.10);
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 16px;

      .el-icon {
        font-size: 32px;
        color: #f56c6c;
      }
    }

    p {
      font-size: 15px;
      color: #4a6080;
      margin: 0;

      strong {
        color: #3a5570;
      }
    }
  }

  :deep(.el-input__wrapper) {
    border-radius: 12px;
    box-shadow: 0 2px 10px rgba(122,168,212,0.12), 0 0 0 1px rgba(122,168,212,0.15);
    &:focus-within {
      box-shadow: 0 4px 16px rgba(122,168,212,0.25), 0 0 0 2px rgba(122,168,212,0.3);
    }
  }
}

.el-tag {
  border-radius: 8px !important;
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

@keyframes cardFadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}

.card-enter-active,
.card-leave-active {
  transition: all 0.4s cubic-bezier(.4,0,.2,1);
}

.card-enter-from,
.card-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}
</style>