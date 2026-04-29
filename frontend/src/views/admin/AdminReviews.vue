<template>
  <div class="admin-reviews-page">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h2>申请处理</h2>
          <p>处理密码重置请求与用户反馈</p>
        </div>
        <div class="pending-badges">
          <el-badge :value="pendingPasswordResets" :hidden="pendingPasswordResets === 0" class="badge-item">
            <el-tag type="warning" effect="dark">密码重置</el-tag>
          </el-badge>
          <el-badge :value="pendingFeedbacks" :hidden="pendingFeedbacks === 0" class="badge-item">
            <el-tag type="danger" effect="dark">用户反馈</el-tag>
          </el-badge>
        </div>
      </div>
    </div>

    <!-- 标签页 -->
    <el-tabs v-model="activeTab" class="review-tabs" @tab-change="handleTabChange">
      <el-tab-pane name="password">
        <template #label>
          <span class="tab-label">
            <el-icon><Key /></el-icon>
            密码重置请求
            <el-badge :value="pendingPasswordResets" :hidden="pendingPasswordResets === 0" />
          </span>
        </template>
      </el-tab-pane>
      <el-tab-pane name="feedback">
        <template #label>
          <span class="tab-label">
            <el-icon><ChatDotRound /></el-icon>
            用户反馈
            <el-badge :value="pendingFeedbacks" :hidden="pendingFeedbacks === 0" />
          </span>
        </template>
      </el-tab-pane>
    </el-tabs>

    <!-- 密码重置请求列表 -->
    <div v-show="activeTab === 'password'" v-loading="loading">
      <el-empty v-if="passwordRequests.length === 0" description="暂无密码重置请求" />

      <div class="request-list">
        <el-card
          v-for="(item, index) in passwordRequests"
          :key="item.id"
          class="request-card"
          :style="{ animationDelay: `${index * 0.05}s` }"
        >
          <div class="request-header">
            <div class="user-info">
              <el-avatar :size="40" class="user-avatar">{{ item.name?.charAt(0) }}</el-avatar>
              <div class="user-detail">
                <span class="user-name">{{ item.name }}</span>
                <span class="user-id">学号: {{ item.student_id }}</span>
              </div>
            </div>
            <el-tag :type="getStatusType(item.status)" effect="dark" round>
              {{ getStatusText(item.status) }}
            </el-tag>
          </div>

          <div class="request-body" v-if="item.reason">
            <div class="reason-label">
              <el-icon><InfoFilled /></el-icon>
              重置原因
            </div>
            <div class="reason-content">{{ item.reason }}</div>
          </div>

          <div class="request-footer">
            <span class="request-time">
              <el-icon><Clock /></el-icon>
              {{ formatTime(item.created_at) }}
            </span>
            <div class="request-actions" v-if="item.status === 'pending'">
              <el-button type="success" size="small" @click="handlePasswordReset(item, 'approved')">
                <el-icon><Check /></el-icon>
                批准
              </el-button>
              <el-button type="danger" size="small" plain @click="showRejectDialog(item, 'password')">
                <el-icon><Close /></el-icon>
                驳回
              </el-button>
            </div>
          </div>

          <!-- 处理结果 -->
          <div class="process-result" v-if="item.status !== 'pending'">
            <el-divider />
            <div class="result-content">
              <span class="result-label">
                {{ item.status === 'approved' ? '已批准' : '已驳回' }}
              </span>
              <span class="result-reply" v-if="item.admin_reply">{{ item.admin_reply }}</span>
            </div>
          </div>
        </el-card>
      </div>
    </div>

    <!-- 用户反馈列表 -->
    <div v-show="activeTab === 'feedback'" v-loading="loading">
      <!-- 筛选 -->
      <el-card class="filter-card" shadow="never">
        <el-form :inline="true" :model="filterParams">
          <el-form-item label="状态">
            <el-select v-model="filterParams.status" placeholder="全部" clearable style="width: 120px" @change="fetchFeedbacks">
              <el-option label="待处理" value="pending" />
              <el-option label="处理中" value="processing" />
              <el-option label="已解决" value="resolved" />
              <el-option label="已驳回" value="rejected" />
            </el-select>
          </el-form-item>
          <el-form-item label="类型">
            <el-select v-model="filterParams.type" placeholder="全部" clearable style="width: 120px" @change="fetchFeedbacks">
              <el-option label="问题反馈" value="feedback" />
              <el-option label="功能建议" value="suggestion" />
              <el-option label="投诉" value="complaint" />
              <el-option label="其他" value="other" />
            </el-select>
          </el-form-item>
          <el-form-item label="关键词">
            <el-input v-model="filterParams.keyword" placeholder="搜索标题/内容" clearable @change="fetchFeedbacks" />
          </el-form-item>
        </el-form>
      </el-card>

      <el-empty v-if="feedbacks.length === 0" description="暂无反馈记录" />

      <div class="feedback-list">
        <el-card
          v-for="(item, index) in feedbacks"
          :key="item.id"
          class="feedback-card"
          :style="{ animationDelay: `${index * 0.05}s` }"
        >
          <div class="feedback-header">
            <div class="feedback-info">
              <el-tag size="small" :type="getFeedbackTypeTag(item.type)" effect="plain" round>
                {{ getFeedbackTypeText(item.type) }}
              </el-tag>
              <span class="feedback-title">{{ item.title }}</span>
            </div>
            <el-tag :type="getStatusType(item.status)" effect="dark" round>
              {{ getStatusText(item.status) }}
            </el-tag>
          </div>

          <div class="feedback-content">{{ item.content }}</div>

          <div class="feedback-meta">
            <span class="meta-item">
              <el-icon><User /></el-icon>
              {{ item.user_name }}
            </span>
            <span class="meta-item">
              <el-icon><Clock /></el-icon>
              {{ formatTime(item.created_at) }}
            </span>
            <span class="meta-item" v-if="item.contact">
              <el-icon><Message /></el-icon>
              {{ item.contact }}
            </span>
          </div>

          <!-- 回复区域 -->
          <div class="reply-section" v-if="item.reply">
            <div class="reply-header">
              <el-avatar :size="24" class="admin-avatar">管</el-avatar>
              <span>已回复: {{ formatTime(item.replied_at) }}</span>
            </div>
            <div class="reply-content">{{ item.reply }}</div>
          </div>

          <!-- 操作按钮 -->
          <div class="feedback-actions" v-if="item.status === 'pending' || item.status === 'processing'">
            <el-button type="primary" size="small" @click="showReplyDialog(item)">
              <el-icon><ChatDotRound /></el-icon>
              回复
            </el-button>
            <el-button
              v-if="item.status === 'pending'"
              type="success"
              size="small"
              @click="updateFeedbackStatus(item, 'processing')"
            >
              标记处理中
            </el-button>
            <el-button type="info" size="small" plain @click="updateFeedbackStatus(item, 'rejected')">
              驳回
            </el-button>
          </div>
        </el-card>
      </div>

      <div class="pagination" v-if="feedbackTotal > 0">
        <el-pagination
          v-model:current-page="feedbackPage"
          v-model:page-size="feedbackSize"
          :total="feedbackTotal"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchFeedbacks"
          @current-change="fetchFeedbacks"
        />
      </div>
    </div>

    <!-- 驳回弹窗 -->
    <el-dialog v-model="showRejectDialogVisible" title="驳回请求" width="450px" class="reject-dialog">
      <div class="reject-content">
        <p>确定要驳回 <strong>{{ currentItem?.name || currentItem?.title }}</strong> 的{{ currentItemType === 'password' ? '密码重置' : '反馈' }}吗？</p>
      </div>
      <el-form ref="rejectFormRef" :model="rejectForm">
        <el-form-item label="驳回原因" prop="reason" :rules="[{ required: true, message: '请输入驳回原因', trigger: 'blur' }]">
          <el-input v-model="rejectForm.reason" type="textarea" :rows="3" placeholder="请输入驳回原因" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="showRejectDialogVisible = false" plain>取消</el-button>
        <el-button type="danger" :loading="submitting" @click="submitReject">确认驳回</el-button>
      </template>
    </el-dialog>

    <!-- 回复弹窗 -->
    <el-dialog v-model="showReplyDialogVisible" title="回复反馈" width="500px" class="reply-dialog">
      <div class="original-feedback">
        <div class="feedback-title">{{ currentItem?.title }}</div>
        <div class="feedback-content">{{ currentItem?.content }}</div>
      </div>
      <el-form ref="replyFormRef" :model="replyForm">
        <el-form-item label="回复内容" prop="reply" :rules="[{ required: true, message: '请输入回复内容', trigger: 'blur' }]">
          <el-input v-model="replyForm.reply" type="textarea" :rows="4" placeholder="请输入回复内容" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="showReplyDialogVisible = false" plain>取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitReply">发送回复</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox, FormInstance } from 'element-plus'
import { Key, ChatDotRound, Clock, User, Message, InfoFilled, Check, Close } from '@element-plus/icons-vue'
import {
  getPasswordResetList,
  processPasswordReset,
  getFeedbackList,
  replyFeedback,
  updateFeedbackStatus as apiUpdateFeedbackStatus,
  getPendingCount
} from '@/api/feedback'

const activeTab = ref('password')
const loading = ref(false)
const submitting = ref(false)

// 密码重置请求
const passwordRequests = ref<any[]>([])
const passwordPage = ref(1)
const passwordSize = ref(10)
const passwordTotal = ref(0)

// 用户反馈
const feedbacks = ref<any[]>([])
const feedbackPage = ref(1)
const feedbackSize = ref(10)
const feedbackTotal = ref(0)

const pendingPasswordResets = ref(0)
const pendingFeedbacks = ref(0)

const filterParams = reactive({
  status: '',
  type: '',
  keyword: ''
})

// 弹窗
const showRejectDialogVisible = ref(false)
const showReplyDialogVisible = ref(false)
const currentItem = ref<any>(null)
const currentItemType = ref('')

const rejectForm = reactive({ reason: '' })
const replyForm = reactive({ reply: '' })
const rejectFormRef = ref<FormInstance>()
const replyFormRef = ref<FormInstance>()

function getStatusType(status: string) {
  const map: Record<string, string> = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger'
  }
  return map[status] || 'info'
}

function getStatusText(status: string) {
  const map: Record<string, string> = {
    pending: '待处理',
    processing: '处理中',
    resolved: '已解决',
    approved: '已批准',
    rejected: '已驳回'
  }
  return map[status] || status
}

function getFeedbackTypeTag(type: string) {
  const map: Record<string, string> = {
    feedback: 'primary',
    suggestion: 'success',
    complaint: 'danger',
    other: 'info'
  }
  return map[type] || 'info'
}

function getFeedbackTypeText(type: string) {
  const map: Record<string, string> = {
    feedback: '问题反馈',
    suggestion: '功能建议',
    complaint: '投诉',
    other: '其他'
  }
  return map[type] || type
}

function formatTime(time: string) {
  if (!time) return ''
  return new Date(time).toLocaleDateString('zh-CN', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

async function fetchPendingCount() {
  try {
    const res: any = await getPendingCount()
    console.log('getPendingCount response:', res)
    if (res && res.code === 200) {
      pendingPasswordResets.value = res.data?.password_reset_pending || 0
      pendingFeedbacks.value = res.data?.feedback_pending || 0
    }
  } catch (e) {
    console.warn('获取待处理数量失败', e)
    pendingPasswordResets.value = 0
    pendingFeedbacks.value = 0
  }
}

async function fetchPasswordRequests() {
  loading.value = true
  try {
    const res: any = await getPasswordResetList({
      page: passwordPage.value,
      size: passwordSize.value
    })
    console.log('getPasswordResetList response:', res)
    if (res && res.code === 200) {
      passwordRequests.value = res.data?.items || []
      passwordTotal.value = res.data?.total || 0
    } else {
      console.warn('获取密码重置请求返回异常:', res)
      passwordRequests.value = []
      passwordTotal.value = 0
      if (res?.message) {
        ElMessage.warning(res.message)
      }
    }
  } catch (e: any) {
    console.error('获取密码重置请求失败', e)
    passwordRequests.value = []
    if (e?.response?.data?.detail) {
      ElMessage.error('获取列表失败: ' + e.response.data.detail)
    }
  } finally {
    loading.value = false
  }
}

async function fetchFeedbacks() {
  loading.value = true
  try {
    const res: any = await getFeedbackList({
      status: filterParams.status || undefined,
      type: filterParams.type || undefined,
      keyword: filterParams.keyword || undefined,
      page: feedbackPage.value,
      size: feedbackSize.value
    })
    if (res && res.code === 200) {
      feedbacks.value = res.data?.items || []
      feedbackTotal.value = res.data?.total || 0
    } else {
      console.warn('获取反馈列表返回异常:', res)
      feedbacks.value = []
      feedbackTotal.value = 0
    }
  } catch (e) {
    console.error('获取反馈列表失败', e)
    feedbacks.value = []
  } finally {
    loading.value = false
  }
}

async function handlePasswordReset(item: any, action: string) {
  try {
    const actionText = action === 'approved' ? '批准' : '驳回'
    await ElMessageBox.confirm(
      `确定要${actionText} ${item.name} 的密码重置请求吗？${action === 'approved' ? '密码将重置为 123456' : ''}`,
      `${actionText}确认`,
      { type: action === 'approved' ? 'success' : 'warning' }
    )

    const res: any = await processPasswordReset(item.id, { action })
    if (res && res.code === 200) {
      ElMessage.success(res.message || '操作成功')
      fetchPasswordRequests()
      fetchPendingCount()
    } else {
      ElMessage.warning(res?.message || '操作已提交')
    }
  } catch (e: any) {
    if (e !== 'cancel') {
      console.error('处理密码重置失败:', e)
      ElMessage.error(e?.response?.data?.detail || e?.message || '操作失败，请稍后重试')
    }
  }
}

function showRejectDialog(item: any, type: string) {
  currentItem.value = item
  currentItemType.value = type
  rejectForm.reason = ''
  showRejectDialogVisible.value = true
}

async function submitReject() {
  if (!rejectFormRef.value) return

  await rejectFormRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      if (currentItemType.value === 'password') {
        const res: any = await processPasswordReset(currentItem.value.id, {
          action: 'rejected',
          admin_reply: rejectForm.reason
        })
        if (res && res.code === 200) {
          ElMessage.success('已驳回请求')
          showRejectDialogVisible.value = false
          fetchPasswordRequests()
          fetchPendingCount()
        } else {
          ElMessage.warning('操作已完成')
        }
      }
    } catch (e: any) {
      console.error('驳回操作失败:', e)
      ElMessage.error(e?.response?.data?.detail || e?.message || '操作失败')
    } finally {
      submitting.value = false
    }
  })
}

function showReplyDialog(item: any) {
  currentItem.value = item
  replyForm.reply = ''
  showReplyDialogVisible.value = true
}

async function submitReply() {
  if (!replyFormRef.value) return

  await replyFormRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      const res: any = await replyFeedback(currentItem.value.id, { reply: replyForm.reply })
      if (res && res.code === 200) {
        ElMessage.success('回复已发送')
        showReplyDialogVisible.value = false
        fetchFeedbacks()
        fetchPendingCount()
      } else {
        ElMessage.info('回复已提交')
      }
    } catch (e: any) {
      console.error('回复操作失败:', e)
      ElMessage.error(e?.response?.data?.detail || e?.message || '操作失败')
    } finally {
      submitting.value = false
    }
  })
}

async function updateFeedbackStatus(item: any, status: string) {
  try {
    await ElMessageBox.confirm(
      `确定要将该反馈标记为"${getStatusText(status)}"吗？`,
      '状态更新',
      { type: 'warning' }
    )

    const res: any = await apiUpdateFeedbackStatus(item.id, { status })
    if (res && res.code === 200) {
      ElMessage.success('状态已更新')
      fetchFeedbacks()
      fetchPendingCount()
    } else {
      ElMessage.info('状态更新已提交')
    }
  } catch (e: any) {
    if (e !== 'cancel') {
      console.error('更新状态失败:', e)
      ElMessage.error(e?.response?.data?.detail || e?.message || '操作失败')
    }
  }
}

onMounted(() => {
  fetchPendingCount()
  fetchPasswordRequests()
})

function handleTabChange(tab: string) {
  if (tab === 'feedback') {
    // 重置筛选条件并加载反馈列表
    filterParams.status = ''
    filterParams.type = ''
    filterParams.keyword = ''
    fetchFeedbacks()
  } else if (tab === 'password') {
    fetchPasswordRequests()
  }
}
</script>

<style scoped lang="scss">
.admin-reviews-page {
  padding: 24px;
  min-height: calc(100vh - 120px);
  position: relative;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;

  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    width: 100%;

    .header-left {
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

    .pending-badges { display: flex; gap: 16px; .badge-item { cursor: pointer; } }
  }
}

.review-tabs {
  background: rgba(255,255,255,0.72);
  backdrop-filter: blur(20px);
  border-radius: 18px; border: 1px solid rgba(122,168,212,0.18);
  padding: 14px 24px;
  box-shadow: 0 4px 24px rgba(122,168,212,0.08), 0 1px 3px rgba(0,0,0,0.03);

  :deep(.el-tabs__header) { margin: 0; }
  :deep(.el-tabs__nav-wrap::after) { display: none; }
  :deep(.el-tabs__item) { font-size: 15px; color: #7a8b9a; &.is-active { color: #5a9ac4; font-weight: 600; } }
  :deep(.el-tabs__active-bar) { background: linear-gradient(90deg, #7aa8d4, #a8c8e8); height: 3px; border-radius: 2px; }
}

.tab-label {
  display: flex;
  align-items: center;
  gap: 6px;
}

.request-list, .feedback-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-top: 20px;
}

.request-card, .feedback-card {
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

  :deep(.el-card__body) { padding: 20px; }
}

.request-header, .feedback-header {
  display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;

  .user-info { display: flex; align-items: center; gap: 12px;
    .user-avatar { background: linear-gradient(135deg, #7aa8d4, #5a9ac4); color: #fff; font-size: 16px; border-radius: 12px; }
    .user-detail { display: flex; flex-direction: column;
      .user-name { font-size: 16px; font-weight: 600; color: #3a5070; }
      .user-id { font-size: 13px; color: #7a8b9a; }
    }
  }

  .feedback-info { display: flex; align-items: center; gap: 8px;
    .feedback-title { font-size: 15px; font-weight: 600; color: #3a5070; }
  }
}

.request-body, .feedback-content {
  background: rgba(122,168,212,0.06); border-radius: 12px; padding: 12px 16px; margin-bottom: 12px;
  .reason-label { display: flex; align-items: center; gap: 4px; font-size: 13px; color: #5a9ac4; font-weight: 500; margin-bottom: 6px; }
  .reason-content, .feedback-content { font-size: 14px; color: #5a6878; line-height: 1.6; background: transparent; padding: 0; margin: 0; }
}

.request-footer, .feedback-meta {
  display: flex; justify-content: space-between; align-items: center;
  .request-time, .meta-item { display: flex; align-items: center; gap: 4px; font-size: 12px; color: #7a8b9a; }
  .meta-item { & + .meta-item { margin-left: 16px; } }
  .request-actions { display: flex; gap: 8px;
    .el-button--primary { background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important; border: none !important; border-radius: 10px !important; box-shadow: 0 3px 10px rgba(122,168,212,0.3); color: #fff !important; }
  }
}

.process-result {
  .result-content {
    display: flex;
    flex-direction: column;
    gap: 4px;

    .result-label {
      font-size: 13px;
      color: #67c23a;
      font-weight: 500;
    }

    .result-reply {
      font-size: 13px;
      color: #5a6878;
  }
}

.reply-section {
  margin-top: 12px; padding: 12px;
  background: rgba(103,194,58,0.06); border-radius: 10px; border-left: 3px solid #67c23a;
  .reply-header { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; font-size: 13px; color: #3a5070;
    .admin-avatar { background: linear-gradient(135deg, #67c23a, #85ce61); color: #fff; font-size: 10px; border-radius: 50%; }
  }
  .reply-content { font-size: 14px; color: #5a6878; line-height: 1.6; }
}

.feedback-actions {
  margin-top: 12px; padding-top: 12px;
  border-top: 1px solid rgba(122,168,212,0.10); display: flex; gap: 8px;
}

.filter-card {
  margin-top: 20px; margin-bottom: 16px; border-radius: 18px !important;
  border: 1px solid rgba(122,168,212,0.22) !important;
  background: rgba(255,255,255,0.72) !important; backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122,168,212,0.08), 0 1px 3px rgba(0,0,0,0.03);
  :deep(.el-card__body) { padding: 16px 20px; }
  :deep(.el-input__wrapper) { border-radius: 12px; box-shadow: 0 2px 10px rgba(122,168,212,0.12), 0 0 0 1px rgba(122,168,212,0.15); &:focus-within { box-shadow: 0 4px 16px rgba(122,168,212,0.25), 0 0 0 2px rgba(122,168,212,0.3); } }
}

.pagination {
  display: flex;
  justify-content: center;
  padding: 20px 0;
}

.reject-dialog, .reply-dialog {
  .reject-content {
    text-align: center;
    padding: 16px 0;

    p {
      font-size: 15px;
      color: #4a6080;
      margin: 0;

      strong {
        color: #3a5070;
      }
    }
  }

  .original-feedback {
    background: rgba(122,168,212,0.06);
    border-radius: 10px;
    padding: 12px 16px;
    margin-bottom: 16px;

    .feedback-title {
      font-size: 14px;
      font-weight: 600;
      color: #3a5070;
      margin-bottom: 6px;
    }

    .feedback-content {
      font-size: 13px;
      color: #5a6878;
      line-height: 1.6;
    }
  }
}

:deep(.el-dialog) {
  border-radius: 16px;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
}
</style>