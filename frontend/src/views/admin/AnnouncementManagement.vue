<template>
  <div class="announcement-management">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h2>公告管理</h2>
          <p>发布和管理工作室公告通知</p>
        </div>
        <el-button type="primary" @click="showCreateDialog = true" v-if="!isStudent" class="publish-btn">
          <el-icon><Plus /></el-icon>
          发布公告
        </el-button>
      </div>
    </div>

    <!-- 横幅公告展示 -->
    <div class="banner-section" v-if="bannerList.length > 0">
      <el-carousel height="200px" trigger="click" :interval="5000">
        <el-carousel-item v-for="item in bannerList" :key="item.id">
          <div class="banner-item" :style="{ backgroundImage: `linear-gradient(135deg, rgba(102,126,234,0.9) 0%, rgba(118,75,162,0.9) 100%), url(${item.cover_image})` }">
            <div class="banner-content">
              <el-tag type="warning" effect="dark" size="small" class="banner-tag">置顶</el-tag>
              <h3>{{ item.title }}</h3>
              <p>{{ item.content }}</p>
            </div>
          </div>
        </el-carousel-item>
      </el-carousel>
    </div>

    <!-- 筛选卡片 -->
    <el-card class="filter-card" shadow="never">
      <el-form :inline="true" :model="filterParams">
        <el-form-item label="类别">
          <el-select v-model="filterParams.category" placeholder="全部类别" clearable style="width: 140px">
            <el-option label="普通" value="general" />
            <el-option label="招新" value="recruitment" />
            <el-option label="竞赛" value="competition" />
            <el-option label="活动" value="activity" />
            <el-option label="通知" value="notice" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData" class="search-btn">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 公告列表 -->
    <el-card class="table-card" shadow="never" v-loading="loading">
      <el-table :data="tableData" stripe style="width: 100%">
        <el-table-column prop="title" label="标题" min-width="200">
          <template #default="{ row }">
            <div class="title-cell">
              <span v-if="row.is_top" class="top-badge">置顶</span>
              <span class="title-text">{{ row.title }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="category" label="类别" width="100" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="getCategoryType(row.category)" effect="plain" round>
              {{ getCategoryText(row.category) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="publisher_name" label="发布人" width="100" />
        <el-table-column prop="view_count" label="浏览量" width="100" align="center">
          <template #default="{ row }">
            <span class="view-count">{{ row.view_count || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="published_at" label="发布时间" width="120">
          <template #default="{ row }">{{ formatDate(row.published_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="280" align="center">
          <template #default="{ row }">
            <span class="action-buttons">
              <el-button size="small" class="action-btn" @click="viewDetail(row)">查看</el-button>
              <el-button size="small" class="action-btn" @click="editAnnouncement(row)" v-if="!isStudent">编辑</el-button>
              <el-button size="small" class="danger-btn" @click="deleteAnnouncement(row)" v-if="!isStudent">删除</el-button>
            </span>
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

    <!-- 创建/编辑对话框 -->
    <el-dialog v-model="showCreateDialog" :title="editingAnnouncement ? '编辑公告' : '发布公告'" width="600px" class="announcement-dialog">
      <el-form :model="formData" label-width="100px" class="announcement-form">
        <el-form-item label="公告标题" required>
          <el-input v-model="formData.title" placeholder="请输入标题" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="类别">
          <el-select v-model="formData.category" style="width: 100%">
            <el-option label="普通" value="general" />
            <el-option label="招新" value="recruitment" />
            <el-option label="竞赛" value="competition" />
            <el-option label="活动" value="activity" />
            <el-option label="通知" value="notice" />
          </el-select>
        </el-form-item>
        <el-form-item label="公告内容" required>
          <el-input v-model="formData.content" type="textarea" rows="6" placeholder="请输入内容" maxlength="1000" show-word-limit />
        </el-form-item>
        <el-form-item label="封面图片">
          <el-input v-model="formData.cover_image" placeholder="请输入图片URL，可留空" />
        </el-form-item>
        <el-form-item label="置顶">
          <el-switch v-model="formData.is_top" />
        </el-form-item>
        <el-form-item label="横幅展示">
          <el-switch v-model="formData.is_banner" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false" plain>取消</el-button>
        <el-button type="primary" @click="submitForm">
          {{ editingAnnouncement ? '保存修改' : '立即发布' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="showDetailDialog" title="公告详情" width="600px" class="detail-dialog">
      <div class="detail-content" v-if="currentAnnouncement">
        <h2 class="detail-title">{{ currentAnnouncement.title }}</h2>
        <div class="detail-meta">
          <el-tag :type="getCategoryType(currentAnnouncement.category)" effect="dark" round>
            {{ getCategoryText(currentAnnouncement.category) }}
          </el-tag>
          <span class="meta-item">
            <el-icon><User /></el-icon>
            {{ currentAnnouncement.publisher_name }}
          </span>
          <span class="meta-item">
            <el-icon><View /></el-icon>
            {{ currentAnnouncement.view_count || 0 }} 次浏览
          </span>
          <span class="meta-item">
            <el-icon><Clock /></el-icon>
            {{ formatDate(currentAnnouncement.published_at) }}
          </span>
        </div>
        <div class="detail-divider"></div>
        <div class="detail-body">
          {{ currentAnnouncement.content }}
        </div>
      </div>
      <template #footer>
        <el-button @click="showDetailDialog = false" plain>关闭</el-button>
        <el-button type="primary" @click="editAnnouncement(currentAnnouncement)" v-if="!isStudent">编辑</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { getAnnouncementList, createAnnouncement, updateAnnouncement, deleteAnnouncement, getAnnouncement, sendGroupMessage } from '@/api/announcement'
import { Plus, Search, User, View, Clock } from '@element-plus/icons-vue'

const userStore = useUserStore()
const isStudent = computed(() => userStore.isStudent)

const loading = ref(false)
const tableData = ref<any[]>([])
const bannerList = ref<any[]>([])
const total = ref(0)

const filterParams = ref({
  category: undefined as string | undefined,
  page: 1,
  size: 10
})

const showCreateDialog = ref(false)
const editingAnnouncement = ref<any>(null)
const formData = ref({
  title: '',
  content: '',
  category: 'general',
  cover_image: '',
  is_top: false,
  is_banner: false
})

const showDetailDialog = ref(false)
const currentAnnouncement = ref<any>(null)

onMounted(() => {
  loadData()
})

async function loadData() {
  loading.value = true
  try {
    const res = await getAnnouncementList(filterParams.value)
    tableData.value = res.data?.items || []
    total.value = res.data?.total || 0
    const bannerRes = await getAnnouncementList({ is_banner: true, size: 5 })
    bannerList.value = bannerRes.data?.items || []
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

function getCategoryText(category: string) {
  const map: Record<string, string> = { general: '普通', recruitment: '招新', competition: '竞赛', activity: '活动', notice: '通知' }
  return map[category] || category
}

function getCategoryType(category: string) {
  const map: Record<string, string> = { general: 'info', recruitment: 'success', competition: 'warning', activity: 'danger', notice: 'primary' }
  return map[category] || 'info'
}

function formatDate(date: string) {
  return date ? new Date(date).toLocaleDateString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : '-'
}

async function viewDetail(row: any) {
  try {
    const res = await getAnnouncement(row.id)
    currentAnnouncement.value = res.data
    showDetailDialog.value = true
  } catch (e) { console.error(e) }
}

function editAnnouncement(row: any) {
  if (row) {
    editingAnnouncement.value = row
    formData.value = {
      title: row.title, content: row.content, category: row.category,
      cover_image: row.cover_image, is_top: row.is_top, is_banner: row.is_banner
    }
  } else {
    editingAnnouncement.value = null
    formData.value = { title: '', content: '', category: 'general', cover_image: '', is_top: false, is_banner: false }
  }
  showDetailDialog.value = false
  showCreateDialog.value = true
}

async function submitForm() {
  if (!formData.value.title || !formData.value.content) {
    ElMessage.warning('请填写标题和内容')
    return
  }
  try {
    if (editingAnnouncement.value) {
      await updateAnnouncement(editingAnnouncement.value.id, formData.value)
      ElMessage.success('更新成功')
    } else {
      const res = await createAnnouncement(formData.value)
      ElMessage.success('发布成功')
      // 发送通知给学生
      if (res.code === 200) {
        try {
          await sendGroupMessage({
            title: `【公告】${formData.value.title}`,
            content: formData.value.content,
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

async function deleteAnnouncement(row: any) {
  try {
    await ElMessageBox.confirm('确定删除该公告吗？删除后无法恢复。', '删除公告', { type: 'warning' })
    await deleteAnnouncement(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) { if (e !== 'cancel') console.error(e) }
}
</script>

<style scoped lang="scss">
.announcement-management {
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

    .publish-btn { padding: 12px 24px; border-radius: 11px !important; }
  }
}

.banner-section {
  margin-bottom: 24px;
  border-radius: 18px;
  overflow: hidden;
  box-shadow: 0 4px 24px rgba(122,168,212,0.12);

  :deep(.el-carousel__item) { border-radius: 16px; }

  .banner-item {
    height: 100%;
    background-size: cover;
    background-position: center;
    display: flex; align-items: center; justify-content: center; position: relative;

    .banner-content {
      background: rgba(255,255,255,0.95);
      backdrop-filter: blur(20px);
      padding: 24px 32px; border-radius: 14px;
      max-width: 70%; box-shadow: 0 8px 32px rgba(122,168,212,0.2);
      .banner-tag { margin-bottom: 8px; }
      h3 { font-size: 20px; font-weight: 600; color: #3a5070; margin: 0 0 8px; }
      p { font-size: 14px; color: #5a6a7a; margin: 0; line-height: 1.6; overflow: hidden; text-overflow: ellipsis; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }
    }
  }

  :deep(.el-carousel__indicator) {
    .el-carousel__button { width: 8px; height: 8px; border-radius: 50%; }
    &.is-active .el-carousel__button { background: #7aa8d4; }
  }
}

.el-card {
  border-radius: 18px !important;
  border: 1px solid rgba(122,168,212,0.22) !important;
  background: rgba(255,255,255,0.72) !important;
  backdrop-filter: blur(20px);
  box-shadow: 0 4px 24px rgba(122,168,212,0.10), 0 1px 3px rgba(0,0,0,0.04);
  transition: all 0.35s cubic-bezier(.4,0,.2,1);
  &:hover { transform: translateY(-3px); box-shadow: 0 12px 36px rgba(122,168,212,0.18), 0 4px 12px rgba(0,0,0,0.06); border-color: rgba(122,168,212,0.35) !important; }
}

.el-button--primary {
  background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important;
  border: none !important; border-radius: 11px !important;
  box-shadow: 0 4px 14px rgba(122,168,212,0.35);
  transition: all 0.3s ease;
  color: #fff !important;
  &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(122,168,212,0.45); }
}

.filter-card {
  margin-bottom: 20px;

  :deep(.el-card__body) { padding: 16px 20px; }
  :deep(.el-input__wrapper) { border-radius: 12px; box-shadow: 0 2px 10px rgba(122,168,212,0.12), 0 0 0 1px rgba(122,168,212,0.15); transition: all 0.3s ease; &:focus-within { box-shadow: 0 4px 16px rgba(122,168,212,0.25), 0 0 0 2px rgba(122,168,212,0.3); } }
  .search-btn { padding: 10px 20px; border-radius: 11px !important; }
}

.table-card {
  :deep(.el-card__body) { padding: 0; }

  .title-cell {
    display: flex; align-items: center; gap: 8px;

    .top-badge {
      background: linear-gradient(135deg, #f5a878, #e8886a);
      color: #fff; font-size: 12px; padding: 2px 8px; border-radius: 6px; font-weight: 500;
    }
    .title-text { color: #3a5070; font-weight: 500; }
  }
  .view-count { color: #7aa8d4; font-weight: 500; }
}

::deep(.el-table) { border-radius: 13px; overflow: hidden; th.el-table__cell { background: linear-gradient(135deg, #e8f0f8, #f0f6fc) !important; color: #4a6080; font-weight: 600; } .el-table__row:hover > td { background-color: rgba(122,168,212,0.06) !important; } .el-button--primary.is-link, .el-button--primary.el-button--link, .el-button--link.el-button--primary { color: #fff !important; background: linear-gradient(135deg, #7aa8d4, #5a9ac4) !important; padding: 6px 12px; border-radius: 6px; } }

.pagination {
  display: flex;
  justify-content: center;
  padding: 20px 0;
}

.announcement-dialog {
  .announcement-form {
    padding: 0 8px;
  }
}

.detail-dialog {
  .detail-content {
    .detail-title {
      font-size: 22px;
      font-weight: 600;
      color: #3a5070;
      margin: 0 0 16px;
    }

    .detail-meta {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
      margin-bottom: 20px;

      .meta-item {
        display: flex;
        align-items: center;
        gap: 4px;
        font-size: 13px;
        color: #909399;
      }
    }

    .detail-divider {
      height: 1px;
      background: #f0f2f5;
      margin-bottom: 20px;
    }

    .detail-body {
      line-height: 1.8;
      color: #5a6878;
      white-space: pre-wrap;
      font-size: 15px;
    }
  }
}

:deep(.el-dialog) {
  border-radius: 16px;
  overflow: hidden;

  .el-dialog__header {
    padding: 20px 24px;
    background: #f8f9fc;
    border-bottom: 1px solid #f0f2f5;
  }

  .el-dialog__body {
    padding: 24px;
  }

  .el-dialog__footer {
    padding: 16px 24px;
    border-top: 1px solid #f0f2f5;
  }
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