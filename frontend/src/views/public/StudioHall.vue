<template>
  <div class="studio-hall-page">
    <!-- 毛玻璃背景遮罩 -->
    <div class="glass-overlay"></div>
    <div class="glass-overlay overlay-2"></div>
    <div class="glass-overlay overlay-3"></div>

    <!-- 顶部横幅 -->
    <section class="hero-banner">
      <div class="hero-deco">
        <div class="deco-circle c1"></div>
        <div class="deco-circle c2"></div>
        <div class="deco-circle c3"></div>
      </div>
      <div class="hero-content">
        <h1 class="hero-title">探索AI学院工作室</h1>
        <p class="hero-subtitle">发现志同道合的团队，开启你的技术之旅</p>
      </div>
      <div class="hero-stats">
        <div class="hero-stat">
          <span class="hs-value">{{ totalStudios }}</span>
          <span class="hs-label">工作室</span>
        </div>
        <div class="hero-stat">
          <span class="hs-value">{{ totalMembers }}</span>
          <span class="hs-label">成员</span>
        </div>
        <div class="hero-stat">
          <span class="hs-value">{{ totalProjects }}</span>
          <span class="hs-label">项目</span>
        </div>
      </div>
    </section>

    <!-- 搜索筛选区 -->
    <section class="filter-panel glass-card">
      <div class="search-row">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索工作室名称..."
          size="large"
          clearable
          prefix-icon="Search"
          class="search-input"
          @keyup.enter="handleSearch"
        />
        <button class="search-btn liquid-btn" @click="handleSearch">
          <el-icon><Search /></el-icon>搜索
        </button>
      </div>
      <div class="filter-tags">
        <button
          v-for="cat in categories"
          :key="cat"
          :class="['filter-tag liquid-btn', { active: selectedCategory === cat }]"
          @click="selectedCategory = cat; filterByCategory()"
        >
          {{ cat || '全部' }}
        </button>
      </div>
    </section>

    <!-- 工作室卡片列表 -->
    <section class="studios-grid">
      <div
        v-for="(studio, index) in filteredStudios"
        :key="studio.id"
        class="studio-card glass-card"
        :style="{ animationDelay: index * 0.07 + 's' }"
      >
        <div class="card-banner" :style="{ background: getBannerColor(studio.major || studio.name) }">
          <span class="card-badge">{{ studio.major || '工作室' }}</span>
        </div>
        <div class="card-icon">
          <el-icon :size="28" color="#7aa8d4"><OfficeBuilding /></el-icon>
        </div>
        <div class="card-body">
          <h3 class="studio-name">{{ studio.name }}</h3>
          <p class="studio-desc">{{ studio.description || '暂无描述' }}</p>
          <div class="studio-meta">
            <span class="meta-item" v-if="studio.teacher_name">
              <el-icon><User /></el-icon> {{ studio.teacher_name }}
            </span>
            <span class="meta-item">
              <el-icon><UserFilled /></el-icon> {{ studio.member_count || 0 }} 成员
            </span>
            <span class="meta-item" v-if="studio.project_count">
              <el-icon><Folder /></el-icon> {{ studio.project_count }} 项目
            </span>
          </div>
          <div class="card-actions">
            <button class="apply-btn liquid-btn" @click="handleApply(studio)">
              申请加入
            </button>
            <button class="detail-btn liquid-btn" @click="handleDetail(studio)">查看详情</button>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="!loading && filteredStudios.length === 0" class="empty-state glass-card">
        <el-icon :size="48" color="#a8c8e8"><OfficeBuilding /></el-icon>
        <p>{{ searchKeyword ? '未找到匹配的工作室' : '暂无工作室' }}</p>
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="empty-state glass-card">
        <el-icon :size="36" color="#a8c8e8"><Loading /></el-icon>
        <p>加载中...</p>
      </div>
    </section>

    <!-- 分页 -->
    <div class="pagination-area" v-if="total > pageSize">
      <el-pagination
        layout="total, prev, pager, next"
        :total="total"
        :page-size="pageSize"
        :current-page="currentPage"
        small
        background
        @current-change="(page) => { currentPage = page; fetchData() }"
      />
    </div>

    <!-- 详情弹窗 -->
    <el-dialog v-model="dialogVisible" title="工作室详情" width="560px" class="detail-dialog">
      <div v-if="currentStudio" class="detail-content">
        <div class="detail-banner" :style="{ background: getBannerColor(currentStudio.major || currentStudio.name) }">
          <h2>{{ currentStudio.name }}</h2>
          <span class="detail-badge">{{ currentStudio.major || '工作室' }}</span>
        </div>
        <div class="detail-body">
          <p class="detail-desc">{{ currentStudio.description || '暂无描述' }}</p>
          <div class="detail-meta">
            <div class="dm-item"><strong>负责人：</strong>{{ currentStudio.teacher_name || '-' }}</div>
            <div class="dm-item"><strong>成员数：</strong>{{ currentStudio.member_count || 0 }} 人</div>
            <div class="dm-item"><strong>所属专业：</strong>{{ currentStudio.major || '-' }}</div>
            <div class="dm-item"><strong>项目数：</strong>{{ currentStudio.project_count || 0 }}</div>
            <div class="dm-item"><strong>状态：</strong>
              <el-tag size="small" :type="currentStudio.status === 'active' ? 'success' : 'info'" effect="light">
                {{ currentStudio.status === 'active' ? '正常运营' : '已停用' }}
              </el-tag>
            </div>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button @click="dialogVisible = false">关闭</el-button>
        <el-button type="primary" v-if="currentStudio" @click="handleApply(currentStudio)">
          申请加入
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { OfficeBuilding, Search, User, UserFilled, Folder, Loading } from '@element-plus/icons-vue'
import { getPublicStudioList } from '@/api/studio'
import { applyForStudio, applyForStudioLoggedin } from '@/api/studio'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

interface Studio {
  id: number
  name: string
  description?: string
  major?: string
  teacher_id?: number
  teacher_name?: string
  member_count?: number
  project_count?: number
  status?: string
}

const searchKeyword = ref('')
const selectedCategory = ref('')
const dialogVisible = ref(false)
const currentStudio = ref<Studio | null>(null)
const loading = ref(false)
const pendingApplyStudio = ref<Studio | null>(null) // 待申请的工作室

// 分页
const currentPage = ref(1)
const pageSize = ref(8)
const total = ref(0)

// 数据源
const studios = ref<Studio[]>([])

// 固定分类标签列表 + 从数据动态补充
const allCategories = ['人工智能', '软件技术', '计算机网络', '物联网应用', '大数据技术', '软件工程', '数据科学', '云计算', '网络安全', '智能科学与技术', '电子信息工程', '计算机科学与技术']
const categories = computed(() => {
  const majors = new Set<string>(allCategories)
  studios.value.forEach(s => { if (s.major) majors.add(s.major) })
  return ['', ...Array.from(majors).slice(0, 15)]
})

// 统计数据
const totalStudios = computed(() => total.value)
const totalMembers = computed(() => studios.value.reduce((sum, s) => sum + (s.member_count || 0), 0))
const totalProjects = computed(() => studios.value.reduce((sum, s) => sum + (s.project_count || 0), 0))

// 筛选后的列表（前端筛选）
const filteredStudios = computed(() => {
  let list = studios.value
  if (selectedCategory.value) {
    list = list.filter(s => s.major === selectedCategory.value)
  }
  if (searchKeyword.value.trim()) {
    const kw = searchKeyword.value.toLowerCase()
    list = list.filter(s =>
      s.name.toLowerCase().includes(kw) ||
      (s.description && s.description.toLowerCase().includes(kw))
    )
  }
  return list
})

// 获取横幅颜色 - 根据专业/名称生成一致的颜色
function getBannerColor(majorOrName: string): string {
  const colors: Record<string, string> = {
    '人工智能': 'linear-gradient(135deg, #7aa8d4, #a8c8e8)',
    '软件工程': 'linear-gradient(135deg, #5a9ac4, #7aa8d4)',
    '嵌入式': 'linear-gradient(135deg, #6b8cce, #9ab8db)',
    '前端开发': 'linear-gradient(135deg, #a8c8e8, #c4dcf0)',
    '大数据': 'linear-gradient(135deg, #4a90c4, #7ab8e8)',
    '物联网': 'linear-gradient(135deg, #5a8fa8, #88b8cc)',
  }
  for (const [key, value] of Object.entries(colors)) {
    if (majorOrName.includes(key)) return value
  }
  // 默认颜色循环
  const hash = Array.from(majorOrName).reduce((acc, ch) => acc + ch.charCodeAt(0), 0)
  const defaultColors = [
    'linear-gradient(135deg, #7aa8d4, #a8c8e8)',
    'linear-gradient(135deg, #5a9ac4, #7aa8d4)',
    'linear-gradient(135deg, #a8c8e8, #c4dcf0)',
    'linear-gradient(135deg, #6b8cce, #9ab8db)'
  ]
  return defaultColors[hash % defaultColors.length]
}

async function fetchData() {
  loading.value = true
  try {
    const res: any = await getPublicStudioList({
      page: currentPage.value,
      size: pageSize.value,
      keyword: searchKeyword.value || undefined,
      major: selectedCategory.value || undefined
    })
    if (res && res.code === 200) {
      studios.value = res.data?.items || res.data || []
      total.value = res.data?.total || res.data?.length || 0
    } else {
      console.warn('获取工作室列表返回:', res)
      studios.value = []
      total.value = 0
    }
  } catch (error: any) {
    console.error('获取工作室列表失败', error)
    studios.value = []
    total.value = 0
    ElMessage.warning('加载工作室数据失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  currentPage.value = 1
  fetchData()
}

function filterByCategory() {
  // 分类切换只做前端筛选，不重新请求后端
}

function handleDetail(studio: Studio) {
  currentStudio.value = studio
  dialogVisible.value = true
}

async function handleApply(studio: Studio) {
  // 检查是否已登录
  if (!userStore.isLoggedIn) {
    // 保存待申请的工作室信息，跳转到登录页
    pendingApplyStudio.value = studio
    ElMessageBox.confirm(
      '申请加入工作室需要先登录，是否前往登录？',
      '提示',
      {
        confirmButtonText: '去登录',
        cancelButtonText: '取消',
        type: 'warning'
      }
    ).then(() => {
      // 跳转到登录页，携带工作室ID和申请意图
      router.push({
        name: 'Login',
        query: { redirect: `/studio-hall?apply=${studio.id}` }
      })
    }).catch(() => {})
    return
  }

  // 已登录，直接申请
  try {
    await ElMessageBox.confirm(
      `确定要申请加入「${studio.name}」吗？`,
      '申请确认',
      { confirmButtonText: '确定申请', cancelButtonText: '取消', type: 'info' }
    )

    // 调用已登录用户申请接口
    const res: any = await applyForStudioLoggedin(studio.id, {
      apply_reason: `我希望能加入${studio.name}，学习相关知识技能`
    })

    if (res && (res.code === 200 || res.code === 201)) {
      ElMessage.success('申请提交成功！请等待审核')
    } else {
      ElMessage.info('申请已收到，请等待审核')
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('申请失败:', error)
      ElMessage.error(error?.response?.data?.detail || error?.message || '申请失败，请稍后重试')
    }
  }
}

// 检查URL中是否有待申请的工作室ID
function checkPendingApply() {
  const route = router.currentRoute.value
  const applyId = route.query.apply
  if (applyId && userStore.isLoggedIn) {
    const studioId = Number(applyId)
    const studio = studios.value.find(s => s.id === studioId)
    if (studio) {
      pendingApplyStudio.value = studio
      // 延迟执行申请流程，确保页面已加载
      setTimeout(() => {
        if (pendingApplyStudio.value) {
          handleApply(pendingApplyStudio.value)
          pendingApplyStudio.value = null
        }
      }, 500)
    }
  }
}

onMounted(() => {
  fetchData()
  // 检查是否有待申请的工作室
  checkPendingApply()
})
</script>

<style scoped>
/* ===== iOS 26 Liquid Glass Variables (高对比度) ===== */
.studio-hall-page {
  --p: #7aa8d4;
  --pl: #a8c8e8;
  --pd: #5a9ac4;
  --tp: #1a2530;
  --ts: #2d3d4d;
  --tm: #4a5c6c;
  /* iOS 26 Liquid Glass Variables */
  --liquid-blur: 45px;
  --liquid-shine: linear-gradient(
    135deg,
    rgba(255, 255, 255, 0.5) 0%,
    rgba(255, 255, 255, 0.1) 30%,
    rgba(255, 255, 255, 0.3) 50%,
    rgba(255, 255, 255, 0.1) 70%,
    rgba(255, 255, 255, 0.4) 100%
  );
  --liquid-refraction: linear-gradient(
    135deg,
    rgba(168, 200, 232, 0.15) 0%,
    rgba(255, 255, 255, 0.3) 25%,
    rgba(255, 255, 255, 0.1) 50%,
    rgba(255, 255, 255, 0.25) 75%,
    rgba(168, 200, 232, 0.1) 100%
  );
  padding: 24px 28px 20px;
  position: relative;
  min-height: 100vh;
  background: linear-gradient(160deg, #f0f6fc 0%, #e8f1f8 40%, #f4f8fc 70%, #fafcfe 100%);
}

/* ===== iOS 26 液态玻璃背景遮罩 ===== */
.glass-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 0;
  backdrop-filter: blur(var(--liquid-blur)) saturate(180%);
  -webkit-backdrop-filter: blur(var(--liquid-blur)) saturate(180%);
  background: var(--liquid-refraction);
  animation: liquidPulse 12s ease-in-out infinite;
}

.glass-overlay::before {
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse 120% 80% at 10% 20%, rgba(168, 200, 232, 0.25) 0%, transparent 50%),
    radial-gradient(ellipse 80% 60% at 90% 80%, rgba(168, 200, 232, 0.2) 0%, transparent 50%),
    radial-gradient(ellipse 60% 50% at 50% 50%, rgba(196, 220, 240, 0.15) 0%, transparent 50%);
  animation: liquidShift 15s ease-in-out infinite reverse;
}

.overlay-2 {
  backdrop-filter: blur(calc(var(--liquid-blur) * 0.7)) saturate(150%);
  -webkit-backdrop-filter: blur(calc(var(--liquid-blur) * 0.7)) saturate(150%);
  opacity: 0.8;
}

.overlay-2::before {
  background:
    radial-gradient(ellipse 100% 70% at 30% 70%, rgba(122, 168, 212, 0.22) 0%, transparent 50%),
    radial-gradient(ellipse 70% 50% at 80% 30%, rgba(168, 200, 232, 0.18) 0%, transparent 50%);
  animation: liquidShift 18s ease-in-out infinite;
}

.overlay-3 {
  backdrop-filter: blur(calc(var(--liquid-blur) * 1.5)) saturate(200%);
  -webkit-backdrop-filter: blur(calc(var(--liquid-blur) * 1.5)) saturate(200%);
  opacity: 0.6;
}

.overlay-3::before {
  background:
    radial-gradient(ellipse 90% 60% at 60% 20%, rgba(200, 220, 240, 0.22) 0%, transparent 45%),
    radial-gradient(ellipse 80% 80% at 20% 80%, rgba(122, 168, 212, 0.18) 0%, transparent 50%);
  animation: liquidShift 20s ease-in-out infinite reverse;
}

@keyframes liquidPulse {
  0%, 100% { opacity: 0.5; }
  50% { opacity: 0.7; }
}

@keyframes liquidShift {
  0%, 100% { transform: scale(1) translate(0, 0); }
  33% { transform: scale(1.02) translate(5px, -5px); }
  66% { transform: scale(0.98) translate(-5px, 5px); }
}

/* 确保内容在遮罩之上 */
.hero-banner,
.filter-panel,
.studios-grid,
.pagination-area {
  position: relative;
  z-index: 1;
}

/* ===== Hero Banner - iOS 26 Liquid Glass ===== */
.hero-banner {
  position: relative;
  background: linear-gradient(
    145deg,
    rgba(122, 168, 212, 0.92) 0%,
    rgba(168, 200, 232, 0.88) 45%,
    rgba(196, 220, 240, 0.82) 85%,
    rgba(216, 232, 244, 0.78) 100%
  );
  backdrop-filter: blur(30px) saturate(150%);
  -webkit-backdrop-filter: blur(30px) saturate(150%);
  border-radius: 24px;
  padding: 42px 44px;
  margin-bottom: 24px;
  overflow: hidden;
  box-shadow:
    0 16px 56px rgba(122, 168, 212, 0.28),
    0 8px 24px rgba(122, 168, 212, 0.15),
    inset 0 1px 0 rgba(255, 255, 255, 0.4),
    inset 0 -1px 0 rgba(122, 168, 212, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.4);
  display: flex;
  align-items: center;
  justify-content: space-between;
  animation: heroIn 0.6s ease-out;
}

.hero-banner::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(255, 255, 255, 0.8) 30%,
    rgba(255, 255, 255, 1) 50%,
    rgba(255, 255, 255, 0.8) 70%,
    transparent 100%
  );
}

.hero-deco {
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
.c1 { width: 220px; height: 220px; top: -60px; right: 10%; }
.c2 { width: 130px; height: 130px; bottom: -30px; left: 20%; }
.c3 { width: 80px; height: 80px; top: 40%; right: 35%; }

.hero-content {
  position: relative;
  z-index: 1;
  color: #fff;
}

.hero-title {
  font-size: 30px;
  font-weight: 800;
  margin: 0 0 8px;
  letter-spacing: -0.5px;
}

.hero-subtitle {
  font-size: 15px;
  opacity: 0.88;
  margin: 0;
}

.hero-stats {
  display: flex;
  gap: 42px;
  position: relative;
  z-index: 1;
}

.hero-stat {
  text-align: center;
  color: #fff;
}

.hs-value {
  display: block;
  font-size: 38px;
  font-weight: 800;
  line-height: 1.1;
}
.hs-label {
  font-size: 12.5px;
  opacity: 0.8;
  margin-top: 4px;
  display: block;
}

@keyframes heroIn {
  from { opacity: 0; transform: translateY(-16px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ===== Filter Panel - iOS 26 Liquid Glass ===== */
.filter-panel {
  padding: 22px 28px;
  margin-bottom: 28px;
  animation: fadeUp 0.5s ease-out 0.1s both;
  background: rgba(255, 255, 255, 0.65);
  backdrop-filter: blur(var(--liquid-blur)) saturate(180%);
  -webkit-backdrop-filter: blur(var(--liquid-blur)) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: 18px;
  box-shadow:
    0 8px 32px rgba(122, 168, 212, 0.15),
    0 2px 8px rgba(122, 168, 212, 0.08),
    inset 0 1px 1px rgba(255, 255, 255, 0.6);
  position: relative;
  overflow: hidden;
}

.filter-panel::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(255, 255, 255, 0.8) 50%,
    transparent 100%
  );
}

.glass-card {
  background: rgba(255, 255, 255, 0.65);
  backdrop-filter: blur(var(--liquid-blur)) saturate(180%);
  -webkit-backdrop-filter: blur(var(--liquid-blur)) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: 18px;
  box-shadow:
    0 8px 32px rgba(122, 168, 212, 0.12),
    0 2px 8px rgba(122, 168, 212, 0.06),
    inset 0 1px 1px rgba(255, 255, 255, 0.5);
  position: relative;
  overflow: hidden;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.glass-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(255, 255, 255, 0.8) 50%,
    transparent 100%
  );
}

.search-row {
  display: flex;
  gap: 14px;
  margin-bottom: 18px;
}

.search-input {
  flex: 1;
}
.search-input :deep(.el-input__wrapper) {
  border-radius: 13px !important;
  height: 48px;
  background: rgba(255, 255, 255, 0.6) !important;
  backdrop-filter: blur(12px) saturate(150%);
  -webkit-backdrop-filter: blur(12px) saturate(150%);
  border: 1px solid rgba(168, 200, 232, 0.25) !important;
  box-shadow:
    0 2px 8px rgba(122, 168, 212, 0.08),
    inset 0 1px 1px rgba(255, 255, 255, 0.5) !important;
  transition: all 0.3s ease !important;
}
.search-input :deep(.el-input__wrapper:hover) {
  background: rgba(255, 255, 255, 0.7) !important;
  border-color: rgba(168, 200, 232, 0.35) !important;
}
.search-input :deep(.el-input__wrapper.is-focus) {
  background: rgba(255, 255, 255, 0.8) !important;
  border-color: rgba(122, 168, 212, 0.5) !important;
  box-shadow:
    0 0 0 3px rgba(168, 200, 232, 0.18),
    0 4px 16px rgba(122, 168, 212, 0.14),
    inset 0 1px 2px rgba(255, 255, 255, 0.6) !important;
}

.search-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 0 28px;
  height: 48px;
  border: 1px solid rgba(255, 255, 255, 0.4);
  border-radius: 13px;
  background: linear-gradient(
    135deg,
    rgba(168, 200, 232, 0.95) 0%,
    rgba(122, 168, 212, 0.95) 100%
  );
  backdrop-filter: blur(12px) saturate(150%);
  -webkit-backdrop-filter: blur(12px) saturate(150%);
  color: #fff;
  font-size: 14.5px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow:
    0 4px 16px rgba(122, 168, 212, 0.3),
    0 2px 8px rgba(122, 168, 212, 0.2),
    inset 0 1px 1px rgba(255, 255, 255, 0.4);
  white-space: nowrap;
  min-width: 90px;
}
.search-btn:hover {
  transform: translateY(-1.5px);
  background: linear-gradient(
    135deg,
    rgba(168, 200, 232, 1) 0%,
    rgba(122, 168, 212, 1) 100%
  );
  box-shadow:
    0 8px 24px rgba(122, 168, 212, 0.4),
    0 4px 12px rgba(122, 168, 212, 0.25),
    inset 0 1px 2px rgba(255, 255, 255, 0.5);
}
.search-btn:active {
  transform: translateY(0);
}

.filter-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.filter-tag {
  padding: 8px 20px;
  border: 1px solid rgba(168, 200, 232, 0.3);
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.5);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  color: var(--ts);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.25s;
  box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.5);
}
.filter-tag:hover {
  border-color: var(--pl);
  color: var(--pd);
  background: rgba(255, 255, 255, 0.7);
}
.filter-tag.active {
  background: linear-gradient(
    135deg,
    rgba(168, 200, 232, 0.95) 0%,
    rgba(122, 168, 212, 0.95) 100%
  );
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  color: #fff;
  border-color: transparent;
  box-shadow:
    0 3px 12px rgba(122, 168, 212, 0.3),
    inset 0 1px 1px rgba(255, 255, 255, 0.4);
}

/* ===== Studios Grid - 一行四个，右端对齐 ===== */
.studios-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 28px;
  width: 100%;
}

.studio-card {
  overflow: hidden;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  animation: cardIn 0.5s ease-out both;
  position: relative;
}
.studio-card:hover {
  transform: translateY(-4px);
  box-shadow:
    0 16px 48px rgba(122, 168, 212, 0.22),
    0 6px 20px rgba(122, 168, 212, 0.12),
    inset 0 2px 2px rgba(255, 255, 255, 0.6);
  border-color: rgba(168, 200, 232, 0.5);
}

.card-banner {
  height: 90px;
  position: relative;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  padding: 14px 16px;
}

.card-badge {
  padding: 5px 12px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(12px) saturate(150%);
  -webkit-backdrop-filter: blur(12px) saturate(150%);
  font-size: 11px;
  font-weight: 600;
  color: var(--pd);
  border: 1px solid rgba(255, 255, 255, 0.5);
  box-shadow: 0 2px 8px rgba(122, 168, 212, 0.15);
}

.card-icon {
  position: absolute;
  top: 12px;
  right: 16px;
  width: 52px;
  height: 52px;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(12px) saturate(150%);
  -webkit-backdrop-filter: blur(12px) saturate(150%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(255, 255, 255, 0.6);
  box-shadow: 0 4px 12px rgba(122, 168, 212, 0.2);
  transition: all 0.3s ease;
  z-index: 10;
}

.studio-card:hover .card-icon {
  transform: scale(1.05);
  box-shadow: 0 6px 20px rgba(122, 168, 212, 0.3);
}

.card-body {
  padding: 16px 18px 18px;
}

.studio-name {
  font-size: 16px;
  font-weight: 700;
  color: var(--tp);
  margin: 0 0 6px;
}

.studio-desc {
  font-size: 12.5px;
  color: var(--ts);
  line-height: 1.6;
  margin: 0 0 12px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 40px;
}

.studio-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 14px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: var(--tm);
}

.card-actions {
  display: flex;
  gap: 10px;
}

.apply-btn {
  flex: 1;
  padding: 9px 0;
  border: 1px solid rgba(255, 255, 255, 0.4);
  border-radius: 10px;
  background: linear-gradient(
    135deg,
    rgba(168, 200, 232, 0.95) 0%,
    rgba(122, 168, 212, 0.95) 100%
  );
  backdrop-filter: blur(12px) saturate(150%);
  -webkit-backdrop-filter: blur(12px) saturate(150%);
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow:
    0 3px 10px rgba(122, 168, 212, 0.28),
    0 2px 6px rgba(122, 168, 212, 0.15),
    inset 0 1px 1px rgba(255, 255, 255, 0.4);
}
.apply-btn:hover {
  transform: translateY(-1px);
  background: linear-gradient(
    135deg,
    rgba(168, 200, 232, 1) 0%,
    rgba(122, 168, 212, 1) 100%
  );
  box-shadow:
    0 5px 16px rgba(122, 168, 212, 0.4),
    0 3px 10px rgba(122, 168, 212, 0.2),
    inset 0 1px 2px rgba(255, 255, 255, 0.5);
}
.apply-btn:active {
  transform: translateY(0);
}

.detail-btn {
  padding: 9px 16px;
  border: 1px solid rgba(168, 200, 232, 0.35);
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.5);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  color: var(--ts);
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.25s;
  box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.5);
}
.detail-btn:hover {
  border-color: var(--p);
  color: var(--pd);
  background: rgba(255, 255, 255, 0.7);
}

/* Empty State */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
  padding: 52px;
  grid-column: 1 / -1;
  color: var(--tm);
  font-size: 14px;
  animation: cardFadeIn 0.4s ease-out both;
}

/* Pagination */
.pagination-area {
  display: flex;
  justify-content: center;
  padding: 16px 0 24px;
}

/* Dialog Detail */
.detail-banner {
  border-radius: 16px;
  padding: 30px;
  margin-bottom: 22px;
  color: #fff;
  position: relative;
}
.detail-banner h2 {
  margin: 0 0 8px;
  font-size: 23px;
}
.detail-badge {
  display: inline-block;
  padding: 5px 14px;
  border-radius: 8px;
  background: rgba(255,255,255,0.2);
  font-size: 12px;
  font-weight: 600;
}

/* Glass Dialog - iOS 26 Liquid Glass */
.studio-hall-page :deep(.el-dialog) {
  border-radius: 22px;
  backdrop-filter: blur(40px) saturate(180%);
  -webkit-backdrop-filter: blur(40px) saturate(180%);
  background: rgba(255, 255, 255, 0.88);
  border: 1px solid rgba(255, 255, 255, 0.6);
  box-shadow:
    0 16px 56px rgba(122, 168, 212, 0.2),
    0 8px 24px rgba(122, 168, 212, 0.1),
    inset 0 1px 1px rgba(255, 255, 255, 0.8);
  position: relative;
  overflow: hidden;
}

.studio-hall-page :deep(.el-dialog)::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(255, 255, 255, 0.8) 30%,
    rgba(255, 255, 255, 1) 50%,
    rgba(255, 255, 255, 0.8) 70%,
    transparent 100%
  );
}

.studio-hall-page :deep(.el-dialog__header) {
  border-bottom: 1px solid rgba(168, 200, 232, 0.15);
  padding: 20px 24px;

  .el-dialog__title {
    color: var(--tp);
    font-weight: 700;
    font-size: 18px;
  }
}

.studio-hall-page :deep(.el-dialog__body) {
  padding: 22px 26px;
}

.studio-hall-page :deep(.el-dialog__footer .el-button--primary) {
  background: linear-gradient(
    135deg,
    rgba(168, 200, 232, 0.95) 0%,
    rgba(122, 168, 212, 0.95) 100%
  ) !important;
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.4) !important;
  border-radius: 13px !important;
  box-shadow:
    0 4px 14px rgba(122, 168, 212, 0.35),
    inset 0 1px 1px rgba(255, 255, 255, 0.4) !important;

  &:hover {
    transform: translateY(-2px);
    box-shadow:
      0 8px 24px rgba(122, 168, 212, 0.45),
      inset 0 1px 2px rgba(255, 255, 255, 0.5) !important;
  }
}

.detail-desc {
  font-size: 14px;
  color: var(--ts);
  line-height: 1.75;
  margin-bottom: 20px;
}

.detail-meta {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px 24px;
}
.dm-item {
  font-size: 13.5px;
  color: var(--tp);
  padding: 6px 0;
  border-bottom: 1px dashed rgba(168, 200, 232, 0.15);
}
.dm-item:last-child { border-bottom: none; }
.dm-item strong {
  color: var(--pd);
  font-weight: 600;
}

/* ===== Animations ===== */
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(14px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes cardIn {
  from { opacity: 0; transform: translateY(18px) scale(0.97); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes cardFadeIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ===== Responsive ===== */
@media (max-width: 900px) {
  .hero-banner {
    flex-direction: column;
    text-align: center;
    padding: 34px 24px;
  }
  .hero-stats { margin-top: 22px; gap: 28px; }
  .studios-grid { 
    grid-template-columns: 1fr;
    max-width: 100%;
  }
  .search-row { flex-direction: column; }
  .search-btn { width: 100%; justify-content: center; }
  .studio-meta { gap: 12px; }
  .card-actions { flex-direction: column; }
  .detail-btn { width: 100%; text-align: center; }
  .detail-meta { grid-template-columns: 1fr; }
}

@media (max-width: 480px) {
  .hero-stats { gap: 18px; flex-wrap: wrap; justify-content: center; }
  .filter-tags { justify-content: flex-start; }
}

/* ===== iOS 26 Liquid Glass Button Refraction Effect ===== */
.liquid-btn {
  position: relative;
  overflow: hidden;
}

.liquid-btn::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  border-radius: 50%;
  background: radial-gradient(
    circle,
    rgba(255, 255, 255, 0.9) 0%,
    rgba(168, 200, 232, 0.7) 20%,
    rgba(122, 168, 212, 0.4) 40%,
    transparent 70%
  );
  transform: translate(-50%, -50%);
  opacity: 0;
  pointer-events: none;
}

.liquid-btn:active::before {
  animation: liquidRippleEffect 0.7s cubic-bezier(0.4, 0, 0.2, 1) forwards;
}

@keyframes liquidRippleEffect {
  0% {
    width: 0;
    height: 0;
    opacity: 0.9;
  }
  30% {
    opacity: 0.7;
  }
  100% {
    width: 400px;
    height: 400px;
    opacity: 0;
  }
}
</style>
