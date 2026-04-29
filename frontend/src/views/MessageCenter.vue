<template>
  <div class="message-center">
    <div class="page-header">
      <h2>消息中心</h2>
      <el-button type="primary" @click="showSendDialog = true">
        <el-icon><Message /></el-icon>发送消息
      </el-button>
    </div>

    <!-- 未读提示 -->
    <el-alert v-if="unreadCount > 0" :title="`您有 ${unreadCount} 条未读消息`" type="info" show-icon :closable="false" />

    <!-- 标签页 -->
    <el-tabs v-model="activeTab" @tab-change="loadData">
      <el-tab-pane label="全部消息" name="all" />
      <el-tab-pane label="未读消息" name="unread" />
      <el-tab-pane label="已读消息" name="read" />
    </el-tabs>

    <!-- 消息列表 -->
    <el-table :data="tableData" stripe v-loading="loading" @row-click="viewMessage">
      <el-table-column prop="title" label="标题">
        <template #default="{ row }">
          <span v-if="!row.is_read" style="font-weight: bold">{{ row.title }}</span>
          <span v-else>{{ row.title }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="sender_name" label="发件人" width="120" />
      <el-table-column prop="type" label="类型" width="100">
        <template #default="{ row }">
          <el-tag size="small">{{ getTypeText(row.type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="时间" width="180">
        <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <div class="action-buttons">
            <el-button type="primary" size="small" @click.stop="viewMessage(row)">查看</el-button>
            <el-button type="danger" size="small" @click.stop="deleteMessage(row)">删除</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination class="pagination" background layout="total, prev, pager, next"
      :total="total" v-model:current-page="filterParams.page" :page-size="filterParams.size" @current-change="loadData" />

    <!-- 发送消息对话框 -->
    <el-dialog v-model="showSendDialog" title="发送消息" width="600px">
      <!-- 发送模式切换 -->
      <div class="send-mode-tabs" v-if="isAdminOrTeacher">
        <el-radio-group v-model="sendMode">
          <el-radio-button value="single">发送给个人</el-radio-button>
          <el-radio-button value="group">群发消息</el-radio-button>
        </el-radio-group>
      </div>

      <!-- 单发模式 -->
      <el-form v-if="sendMode === 'single'" :model="sendForm" label-width="80px">
        <el-form-item label="收件人" required>
          <el-select v-model="sendForm.receiver_id" placeholder="请选择收件人" filterable style="width: 100%">
            <el-option v-for="u in userList" :key="u.id" :label="`${u.name} (${u.student_id})`" :value="u.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="消息标题" required>
          <el-input v-model="sendForm.title" placeholder="请输入标题" />
        </el-form-item>
        <el-form-item label="消息内容" required>
          <el-input v-model="sendForm.content" type="textarea" :rows="5" placeholder="请输入内容" />
        </el-form-item>
        <el-form-item label="消息类型">
          <el-select v-model="sendForm.type">
            <el-option label="个人消息" value="personal" />
            <el-option label="系统通知" value="system" />
            <el-option label="任务通知" value="task" />
          </el-select>
        </el-form-item>
      </el-form>

      <!-- 群发模式（管理员/教师） -->
      <el-form v-if="sendMode === 'group' && isAdminOrTeacher" :model="groupForm" label-width="90px">
        <el-form-item label="发送范围" required>
          <el-radio-group v-model="groupForm.target_type">
            <el-radio value="all_users">系统所有用户</el-radio>
            <el-radio value="all_teachers">所有教师</el-radio>
            <el-radio value="all_students">所有学生</el-radio>
            <el-radio value="custom">指定用户</el-radio>
          </el-radio-group>
        </el-form-item>

        <!-- 指定用户多选 -->
        <el-form-item v-if="groupForm.target_type === 'custom'" label="选择用户" required>
          <el-select
            v-model="selectedUsers"
            multiple
            placeholder="请选择要发送的用户"
            filterable
            style="width: 100%"
          >
            <el-option
              v-for="u in userList"
              :key="u.id"
              :label="`${u.name} (${u.student_id})`"
              :value="u.id"
            />
          </el-select>
          <div class="selected-hint" v-if="selectedUsers.length > 0">
            已选择 {{ selectedUsers.length }} 位用户
          </div>
        </el-form-item>

        <el-form-item label="消息标题" required>
          <el-input v-model="groupForm.title" placeholder="请输入标题" />
        </el-form-item>
        <el-form-item label="消息内容" required>
          <el-input v-model="groupForm.content" type="textarea" :rows="5" placeholder="请输入内容" />
        </el-form-item>
        <el-form-item label="消息类型">
          <el-select v-model="groupForm.type">
            <el-option label="系统通知" value="notice" />
            <el-option label="任务通知" value="task" />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="showSendDialog = false">取消</el-button>
        <el-button type="primary" @click="submitMessage">发送</el-button>
      </template>
    </el-dialog>

    <!-- 消息详情对话框 -->
    <el-dialog v-model="showDetailDialog" title="消息详情" width="500px">
      <div class="message-detail" v-if="currentMessage">
        <div class="detail-header">
          <h3>{{ currentMessage.title }}</h3>
          <el-tag size="small">{{ getTypeText(currentMessage.type) }}</el-tag>
        </div>
        <div class="detail-meta">
          <span>发件人: {{ currentMessage.sender_name }}</span>
          <span>时间: {{ formatTime(currentMessage.created_at) }}</span>
        </div>
        <div class="detail-body">
          {{ currentMessage.content }}
        </div>
      </div>
      <template #footer>
        <el-button @click="showDetailDialog = false">关闭</el-button>
        <el-button type="primary" @click="replyMessage" v-if="currentMessage?.type === 'personal'">回复</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getMessageList, sendMessage, markMessageRead, deleteMessage as deleteMessageApi, getUnreadCount, sendGroupMessage } from '@/api/announcement'
import { searchUsers } from '@/api/user'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const isAdminOrTeacher = computed(() => userStore.isAdmin || userStore.isTeacher)

const loading = ref(false)
const tableData = ref<any[]>([])
const total = ref(0)
const unreadCount = ref(0)
const activeTab = ref('all')
const userList = ref<any[]>([])

const filterParams = ref({
  is_read: undefined as boolean | undefined,
  type: undefined as string | undefined,
  page: 1,
  size: 10
})

const showSendDialog = ref(false)
const sendMode = ref<'single' | 'group'>('single') // 发送模式：单发/群发
const sendForm = ref({
  receiver_id: undefined as number | undefined,
  title: '',
  content: '',
  type: 'personal'
})
const groupForm = ref({
  target_type: 'custom' as 'custom' | 'all_users' | 'all_teachers' | 'all_students',
  target_user_ids: [] as number[],
  title: '',
  content: '',
  type: 'notice'
})
const selectedUsers = ref<number[]>([])

const showDetailDialog = ref(false)
const currentMessage = ref<any>(null)

onMounted(() => {
  loadUnreadCount()
  loadUsers()
  loadData()
})

async function loadUnreadCount() {
  try {
    const res = await getUnreadCount()
    unreadCount.value = res.data?.count || 0
  } catch (e) { console.error(e) }
}

async function loadUsers() {
  try {
    const res = await searchUsers({ size: 100 })
    userList.value = res.data?.items || []
  } catch (e) { console.error(e) }
}

async function loadData() {
  loading.value = true
  if (activeTab.value === 'unread') {
    filterParams.value.is_read = false
  } else if (activeTab.value === 'read') {
    filterParams.value.is_read = true
  } else {
    filterParams.value.is_read = undefined
  }
  try {
    const res = await getMessageList(filterParams.value)
    tableData.value = res.data?.items || []
    total.value = res.data?.total || 0
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

function getTypeText(type: string) {
  const map: Record<string, string> = { personal: '个人', system: '系统', notice: '通知', task: '任务', recruitment: '招新' }
  return map[type] || type
}

function formatTime(time: string) {
  return time ? new Date(time).toLocaleString() : '-'
}

async function viewMessage(row: any) {
  currentMessage.value = row
  showDetailDialog.value = true
  if (!row.is_read) {
    try {
      await markMessageRead(row.id)
      row.is_read = true
      loadUnreadCount()
    } catch (e) { console.error(e) }
  }
}

function replyMessage() {
  if (!currentMessage.value) return
  showDetailDialog.value = false
  sendForm.value = {
    receiver_id: currentMessage.value.sender_id,
    title: `回复: ${currentMessage.value.title}`,
    content: '',
    type: 'personal'
  }
  showSendDialog.value = true
}

async function submitMessage() {
  if (sendMode.value === 'single') {
    if (!sendForm.value.receiver_id || !sendForm.value.title || !sendForm.value.content) {
      ElMessage.warning('请填写完整信息')
      return
    }
    try {
      await sendMessage(sendForm.value)
      ElMessage.success('发送成功')
      showSendDialog.value = false
      loadData()
    } catch (e) { console.error(e) }
  } else {
    // 群发模式
    if (!groupForm.value.title || !groupForm.value.content) {
      ElMessage.warning('请填写标题和内容')
      return
    }
    if (groupForm.value.target_type === 'custom' && selectedUsers.value.length === 0) {
      ElMessage.warning('请选择要发送的用户')
      return
    }
    try {
      const data: any = {
        title: groupForm.value.title,
        content: groupForm.value.content,
        type: groupForm.value.target_type,
      }
      if (groupForm.value.target_type === 'custom') {
        data.target_user_ids = selectedUsers.value
      }
      const res = await sendGroupMessage(data)
      if (res.code === 200) {
        ElMessage.success(res.message || '发送成功')
        showSendDialog.value = false
        loadData()
        // 重置表单
        groupForm.value.title = ''
        groupForm.value.content = ''
        groupForm.value.target_type = 'custom'
        selectedUsers.value = []
      }
    } catch (e) { console.error(e) }
  }
}

async function deleteMessage(row: any) {
  try {
    await ElMessageBox.confirm('确定删除该消息吗？', '提示', { type: 'warning' })
    await deleteMessageApi(row.id)
    ElMessage.success('删除成功')
    loadData()
    loadUnreadCount()
  } catch (e) { if (e !== 'cancel') console.error(e) }
}
</script>

<style scoped lang="scss">
.message-center {
  padding: 28px;
  background: linear-gradient(180deg, #e8f0f8 0%, #f5f8fc 50%, #fafcfe 100%);
  min-height: calc(100vh - 60px);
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

  :deep(.el-button--primary) {
    background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
    border: none !important;
    border-radius: 11px !important;
    box-shadow: 0 4px 14px rgba(122, 168, 212, 0.35);
    color: #fff !important;

    &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(122, 168, 212, 0.48); }
  }
}

.send-mode-tabs {
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(122, 168, 212, 0.12);

  :deep(.el-radio-button__inner) {
    border-radius: 10px !important;
  }
}

.selected-hint {
  margin-top: 8px;
  font-size: 13px;
  color: #67c23a;
}

:deep(.el-alert) {
  margin-bottom: 20px;
  border-radius: 12px !important;
  background: rgba(255, 255, 255, 0.72) !important;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(122, 168, 212, 0.18) !important;
}

:deep(.el-tabs) {
  --el-tabs-header-height: 42px;
  border-radius: 16px;
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.60);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(122, 168, 212, 0.15);

  .el-tabs__item {
    font-weight: 500;
    color: #7a8b9a;
    transition: all 0.3s ease;

    &.is-active {
      color: #5a9ac4;
      font-weight: 600;
    }

    &:hover { color: #7aa8d4; }
  }

  .el-tabs__active-bar {
    height: 3px;
    border-radius: 2px;
    background: linear-gradient(90deg, #7aa8d4, #a8c8e8);
  }
}

:deep(.el-table) {
  border-radius: 18px;
  overflow: hidden;
  border: 1px solid rgba(122, 168, 212, 0.22) !important;
  background: rgba(255, 255, 255, 0.72) !important;
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122, 168, 212, 0.08), 0 1px 3px rgba(0, 0, 0, 0.04);

  th.el-table__cell {
    background: linear-gradient(135deg, #e8f0f8, #f0f6fc) !important;
    color: #4a6080;
    font-weight: 600;
    border-bottom-color: rgba(122, 168, 212, 0.12);
  }

  td.el-table__cell {
    border-bottom-color: rgba(122, 168, 212, 0.08);
  }

  tr:hover > td.el-table__cell {
    background: rgba(122, 168, 212, 0.06) !important;
  }

  .el-tag { border-radius: 8px !important; }

  .action-buttons {
    display: flex;
    gap: 8px;
    flex-shrink: 0;

    .el-button {
      border-radius: 10px !important;
    }
  }
}

.pagination {
  margin-top: 24px;
  display: flex;
  justify-content: flex-end;

  :deep(.el-pagination) {
    .el-pager li {
      border-radius: 8px;
      background: rgba(255, 255, 255, 0.70);

      &.is-active {
        background: linear-gradient(135deg, #7aa8d4, #5a9ac4);
      }
    }
  }
}

.message-detail {
  animation: cardFadeIn 0.35s ease-out both;

  .detail-header {
    display: flex;
    align-items: center;
    gap: 10px;

    h3 {
      margin: 0;
      color: #3a5070;
      font-size: 18px;
      font-weight: 600;
    }

    .el-tag { border-radius: 8px !important; }
  }

  .detail-meta {
    display: flex;
    gap: 20px;
    color: #7a8b9a;
    font-size: 14px;
    margin: 16px 0;
    padding: 12px 14px;
    background: rgba(122, 168, 212, 0.06);
    border-radius: 10px;
  }

  .detail-body {
    line-height: 1.85;
    color: #5a6878;
    white-space: pre-wrap;
    padding: 14px 16px;
    background: rgba(255, 255, 255, 0.50);
    border-radius: 12px;
    border: 1px solid rgba(122, 168, 212, 0.10);
  }
}

:deep(.el-dialog) {
  border-radius: 20px;
  backdrop-filter: blur(30px);
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid rgba(122, 168, 212, 0.2);
  box-shadow: 0 12px 48px rgba(122, 168, 212, 0.18);

  .el-dialog__header {
    border-bottom: 1px solid rgba(122, 168, 212, 0.10);

    .el-dialog__title {
      color: #3a5070;
      font-weight: 700;
      font-size: 18px;
    }
  }

  .el-dialog__footer .el-button--primary {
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