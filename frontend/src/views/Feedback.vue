<template>
  <div class="feedback-page">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h2>意见反馈</h2>
          <p>您的反馈是我们改进的动力</p>
        </div>
        <el-button v-if="!isAdmin" type="primary" @click="showCreateDialog = true" class="submit-btn">
          <el-icon><Edit /></el-icon>
          提交反馈
        </el-button>
      </div>
    </div>

    <!-- 我的反馈列表 -->
    <el-card class="feedback-card" shadow="never">
      <template #header>
        <div class="card-header">
          <span>我的反馈记录</span>
          <el-tag size="small" type="info">共 {{ total }} 条</el-tag>
        </div>
      </template>

      <div class="feedback-list" v-loading="loading">
        <el-empty v-if="!loading && feedbacks.length === 0" description="暂无反馈记录" />

        <div
          v-for="(item, index) in feedbacks"
          :key="item.id"
          class="feedback-item"
          :style="{ animationDelay: `${index * 0.05}s` }"
        >
          <div class="feedback-header">
            <div class="feedback-type">
              <el-tag size="small" :type="getTypeTagType(item.type)" effect="plain" round>
                {{ getTypeText(item.type) }}
              </el-tag>
              <span class="feedback-title">{{ item.title }}</span>
            </div>
            <el-tag size="small" :type="getStatusTagType(item.status)" effect="dark" round>
              {{ getStatusText(item.status) }}
            </el-tag>
          </div>

          <div class="feedback-content">{{ item.content }}</div>

          <div class="feedback-footer">
            <span class="feedback-time">
              <el-icon><Clock /></el-icon>
              {{ formatTime(item.created_at) }}
            </span>
            <span class="feedback-reply" v-if="item.reply">
              <el-icon><ChatDotRound /></el-icon>
              已有回复
            </span>
          </div>

          <!-- 管理员回复 -->
          <div class="feedback-reply-content" v-if="item.reply">
            <div class="reply-header">
              <el-avatar :size="24" class="admin-avatar">管</el-avatar>
              <span>管理员回复</span>
              <span class="reply-time">{{ formatTime(item.replied_at) }}</span>
            </div>
            <div class="reply-content">{{ item.reply }}</div>
          </div>
        </div>
      </div>

      <div class="pagination" v-if="total > 0">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="size"
          :total="total"
          :page-sizes="[5, 10, 20]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <!-- 提交反馈弹窗 -->
    <el-dialog v-model="showCreateDialog" title="提交反馈" width="500px" class="feedback-dialog">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="反馈类型" prop="type">
          <el-select v-model="form.type" style="width: 100%">
            <el-option label="问题反馈" value="feedback" />
            <el-option label="功能建议" value="suggestion" />
            <el-option label="投诉" value="complaint" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入反馈标题" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <el-input
            v-model="form.content"
            type="textarea"
            :rows="4"
            placeholder="请详细描述您的问题或建议"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="联系方式">
          <el-input v-model="form.contact" placeholder="请输入邮箱或手机号（选填）" />
        </el-form-item>
        <el-form-item>
          <el-checkbox v-model="form.is_anonymous">匿名提交</el-checkbox>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="showCreateDialog = false" plain>取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitForm">
          提交反馈
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Edit, Clock, ChatDotRound } from '@element-plus/icons-vue'
import { createFeedback, getMyFeedbacks } from '@/api/feedback'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const isAdmin = computed(() => userStore.isAdmin)

const loading = ref(false)
const submitting = ref(false)
const page = ref(1)
const size = ref(10)
const total = ref(0)
const feedbacks = ref<any[]>([])

const showCreateDialog = ref(false)
const formRef = ref()

const form = reactive({
  type: 'feedback',
  title: '',
  content: '',
  contact: '',
  is_anonymous: false
})

const rules = {
  type: [{ required: true, message: '请选择反馈类型', trigger: 'change' }],
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  content: [{ required: true, message: '请输入内容', trigger: 'blur' }]
}

function getTypeTagType(type: string) {
  const map: Record<string, string> = {
    feedback: 'primary',
    suggestion: 'success',
    complaint: 'danger',
    other: 'info'
  }
  return map[type] || 'info'
}

function getTypeText(type: string) {
  const map: Record<string, string> = {
    feedback: '问题反馈',
    suggestion: '功能建议',
    complaint: '投诉',
    other: '其他'
  }
  return map[type] || type
}

function getStatusTagType(status: string) {
  const map: Record<string, string> = {
    pending: 'warning',
    processing: 'primary',
    resolved: 'success',
    rejected: 'info'
  }
  return map[status] || 'info'
}

function getStatusText(status: string) {
  const map: Record<string, string> = {
    pending: '待处理',
    processing: '处理中',
    resolved: '已解决',
    rejected: '已驳回'
  }
  return map[status] || status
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

async function fetchData() {
  loading.value = true
  try {
    const res = await getMyFeedbacks({ page: page.value, size: size.value })
    if (res.code === 200) {
      feedbacks.value = res.data?.items || []
      total.value = res.data?.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function submitForm() {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      const res = await createFeedback(form)
      if (res.code === 200) {
        ElMessage.success('反馈已提交，感谢您的建议')
        showCreateDialog.value = false
        form.title = ''
        form.content = ''
        form.contact = ''
        form.type = 'feedback'
        form.is_anonymous = false
        fetchData()
      }
    } catch (e: any) {
      ElMessage.error(e.response?.data?.detail || '提交失败')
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
.feedback-page {
  padding: 28px;
  background: linear-gradient(180deg, #e8f0f8 0%, #f5f8fc 50%, #fafcfe 100%);
  min-height: calc(100vh - 60px);
}

.page-header {
  background: rgba(255, 255, 255, 0.72);
  backdrop-filter: blur(20px);
  border-radius: 18px;
  padding: 24px 28px;
  margin-bottom: 24px;
  box-shadow: 0 4px 24px rgba(122, 168, 212, 0.10), 0 1px 3px rgba(0, 0, 0, 0.04);
  border: 1px solid rgba(122, 168, 212, 0.18);
  transition: all 0.35s cubic-bezier(.4, 0, .2, 1);

  &:hover {
    box-shadow: 0 6px 30px rgba(122, 168, 212, 0.15);
  }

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
        font-size: 14px;
        color: #7a8b9a;
        margin: 0;
      }
    }

    .submit-btn {
      background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
      border: none !important;
      border-radius: 11px !important;
      box-shadow: 0 4px 14px rgba(122, 168, 212, 0.35);
      padding: 12px 24px;
      transition: all 0.3s cubic-bezier(.4, 0, .2, 1);

      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(122, 168, 212, 0.48);
      }
    }
  }
}

.feedback-card {
  border-radius: 18px !important;
  border: 1px solid rgba(122, 168, 212, 0.22) !important;
  background: rgba(255, 255, 255, 0.72) !important;
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122, 168, 212, 0.10), 0 1px 3px rgba(0, 0, 0, 0.04);
  transition: all 0.35s cubic-bezier(.4, 0, .2, 1);

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(122, 168, 212, 0.15);
  }

  :deep(.el-card__header) {
    padding: 18px 22px;
    border-bottom: 1px solid rgba(122, 168, 212, 0.12);
  }

  :deep(.el-card__body) {
    padding: 18px 22px;
  }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;

  span {
    font-size: 16px;
    font-weight: 600;
    color: #3a5070;
  }

  :deep(.el-tag) {
    border-radius: 8px !important;
  }
}

.feedback-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.feedback-item {
  background: rgba(255, 255, 255, 0.60);
  backdrop-filter: blur(10px);
  border-radius: 14px;
  padding: 18px;
  border: 1px solid rgba(122, 168, 212, 0.12);
  transition: all 0.35s cubic-bezier(.4, 0, .2, 1);
  animation: cardFadeIn 0.45s ease-out both;

  &:hover {
    background: rgba(255, 255, 255, 0.85);
    transform: translateY(-2px);
    box-shadow: 0 6px 24px rgba(122, 168, 212, 0.12);
    border-color: rgba(122, 168, 212, 0.25);
  }

  .feedback-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;

    .feedback-type {
      display: flex;
      align-items: center;
      gap: 10px;

      .el-tag { border-radius: 8px !important; }

      .feedback-title {
        font-size: 15px;
        font-weight: 600;
        color: #3a5070;
      }
    }

    .el-tag { border-radius: 8px !important; }
  }

  .feedback-content {
    font-size: 14px;
    color: #5a6878;
    line-height: 1.7;
    margin-bottom: 14px;
  }

  .feedback-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;

    .feedback-time {
      display: flex;
      align-items: center;
      gap: 4px;
      font-size: 12px;
      color: #7a8b9a;
    }

    .feedback-reply {
      display: flex;
      align-items: center;
      gap: 4px;
      font-size: 12px;
      color: #67c23a;
    }
  }

  .feedback-reply-content {
    margin-top: 14px;
    padding: 14px 16px;
    background: rgba(255, 255, 255, 0.80);
    backdrop-filter: blur(8px);
    border-radius: 10px;
    border-left: 3px solid #7aa8d4;

    .reply-header {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 10px;
      font-size: 13px;
      color: #3a5070;

      .admin-avatar {
        background: linear-gradient(135deg, #7aa8d4, #5a9ac4);
        color: #fff;
        font-size: 10px;
        border-radius: 50%;
      }

      .reply-time {
        margin-left: auto;
        font-size: 12px;
        color: #7a8b9a;
      }
    }

    .reply-content {
      font-size: 14px;
      color: #5a6878;
      line-height: 1.7;
    }
  }
}

.pagination {
  display: flex;
  justify-content: center;
  padding: 24px 0 12px;

  :deep(.el-pagination) {
    --el-pagination-button-bg-color: transparent;

    .el-pager li {
      border-radius: 8px;
      background: rgba(255, 255, 255, 0.70);

      &.is-active {
        background: linear-gradient(135deg, #7aa8d4, #5a9ac4);
      }
    }
  }
}

.feedback-dialog {
  :deep(.el-dialog) {
    border-radius: 20px;
    backdrop-filter: blur(30px);
    background: rgba(255, 255, 255, 0.95);
    border: 1px solid rgba(122, 168, 212, 0.2);
    box-shadow: 0 12px 48px rgba(122, 168, 212, 0.18);
  }

  :deep(.el-form-item__label) {
    color: #3a5070;
    font-weight: 500;
  }

  :deep(.el-input__wrapper),
  :deep(.el-textarea__inner) {
    border-radius: 12px;
    box-shadow: 0 2px 10px rgba(122, 168, 212, 0.12), 0 0 0 1px rgba(122, 168, 212, 0.15);
    transition: all 0.3s ease;
  }

  :deep(.el-input__wrapper:focus-within),
  :deep(.el-textarea__inner:focus) {
    box-shadow: 0 4px 16px rgba(122, 168, 212, 0.25), 0 0 0 2px rgba(122, 168, 212, 0.3);
  }

  :deep(.el-dialog__footer .el-button--primary) {
    background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
    border: none !important;
    border-radius: 11px !important;
    box-shadow: 0 4px 14px rgba(122, 168, 212, 0.35);

    &:hover { transform: translateY(-2px); }
  }
}

@keyframes cardFadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>