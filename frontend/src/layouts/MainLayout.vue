<template>
  <div class="main-layout" :class="{ 'is-collapse': isCollapse }">
    <!-- 全局光晕 -->
    <div class="cursor-glow" :style="{ left: mouseX + 'px', top: mouseY + 'px' }"></div>

    <!-- 浅色侧边栏 -->
    <el-aside class="sidebar" :style="{ width: isCollapse ? '72px' : '260px' }">
      <!-- Logo 区域 -->
      <div class="sidebar-logo">
        <div class="logo-icon" v-if="isCollapse">
          <svg viewBox="0 0 40 40" fill="none" width="32" height="32">
            <circle cx="20" cy="20" r="18" stroke="currentColor" stroke-width="2"/>
            <path d="M20 6V34M6 20H34" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <circle cx="20" cy="20" r="6" fill="currentColor"/>
          </svg>
        </div>
        <div class="logo-full" v-else>
          <span class="logo-text">AI 工作室</span>
          <span class="logo-sub">管理系统</span>
        </div>
        <el-button
          class="collapse-btn"
          :icon="isCollapse ? Expand : Fold"
          @click="toggleCollapse"
          text
        />
      </div>

      <!-- 菜单区域 -->
      <el-scrollbar class="menu-scrollbar">
        <el-menu
          :default-active="currentRoute"
          :collapse="isCollapse"
          :collapse-transition="false"
          router
          class="sidebar-menu"
          background-color="transparent"
          text-color="#5a7a8c"
          active-text-color="#3d5a6c"
        >
          <template v-for="group in menuGroups" :key="group.title">
            <!-- 消息中心（带未读气泡） -->
            <el-menu-item
              v-if="group.title === '消息中心'"
              :index="group.items?.[0]?.path"
              v-show="checkRole(group.items?.[0]?.roles)"
              @click="router.push(group.items?.[0]?.path)"
            >
              <el-badge :value="unreadCount" :hidden="unreadCount === 0" :max="99" type="danger">
                <el-icon><component :is="group.items?.[0]?.icon" /></el-icon>
              </el-badge>
              <template #title>{{ group.items?.[0]?.title }}</template>
            </el-menu-item>

            <!-- 单个菜单项 -->
            <el-menu-item
              v-else-if="group.items && group.items.length === 1 && !group.hasChildren"
              :index="group.items[0].path"
              v-show="checkRole(group.items[0].roles)"
              @click="router.push(group.items[0].path)"
            >
              <el-icon><component :is="group.items[0].icon" /></el-icon>
              <template #title>{{ group.items[0].title }}</template>
            </el-menu-item>

            <!-- 分组菜单 -->
            <el-sub-menu
              v-else-if="group.items && group.items.length > 1 || group.hasChildren"
              :index="group.title"
              v-show="group.items?.some(item => checkRole(item.roles))"
            >
              <template #title>
                <el-icon><component :is="group.icon" /></el-icon>
                <span>{{ group.title }}</span>
              </template>
              <el-menu-item
                v-for="item in group.items"
                :key="item.path"
                :index="item.path"
                v-show="checkRole(item.roles)"
                @click="router.push(item.path)"
              >
                <el-icon><component :is="item.icon" /></el-icon>
                <template #title>{{ item.title }}</template>
              </el-menu-item>
            </el-sub-menu>
          </template>
        </el-menu>
      </el-scrollbar>
    </el-aside>

    <!-- 主内容区 -->
    <el-container class="main-container">
      <!-- 头部 -->
      <el-header class="main-header">
        <div class="header-left">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/dashboard' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item>{{ pageTitle }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <el-tooltip content="全屏" placement="bottom">
            <el-button :icon="FullScreen" circle class="header-action-btn" @click="toggleFullScreen" text />
          </el-tooltip>
          <el-dropdown @command="handleCommand" trigger="click">
            <div class="user-info-card">
              <el-avatar :size="38" class="user-avatar">
                {{ userStore.userInfo?.name?.charAt(0) }}
              </el-avatar>
              <div class="user-detail" v-if="!isCollapse">
                <span class="user-name">{{ userStore.userInfo?.name }}</span>
                <el-tag size="small" :type="getRoleTagType()" class="role-tag">{{ roleText }}</el-tag>
              </div>
              <el-icon class="arrow-icon"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="modify-password">
                  <el-icon><Lock /></el-icon>修改密码
                </el-dropdown-item>
                <el-dropdown-item command="logout" divided>
                  <el-icon><SwitchButton /></el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 内容区 -->
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="page-fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, markRaw, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessageBox } from 'element-plus'
import { getUnreadCount } from '@/api/announcement'
import {
  HomeFilled,
  OfficeBuilding,
  School,
  Folder,
  Edit,
  List,
  User,
  SwitchButton,
  Management,
  Setting,
  Plus,
  Trophy,
  Monitor,
  Bell,
  Clock,
  Collection,
  Message,
  ChatDotRound,
  Key,
  Expand,
  Fold,
  FullScreen,
  ArrowDown,
  Lock,
  Document,
  TrendCharts
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const isCollapse = ref(false)
const unreadCount = ref(0)

// 鼠标跟踪光晕
const mouseX = ref(0)
const mouseY = ref(0)
let targetX = 0
let targetY = 0
let currentX = 0
let currentY = 0
let animFrame: number

function handleMouseMove(e: MouseEvent) {
  targetX = e.clientX
  targetY = e.clientY
}

function animateGlow() {
  currentX += (targetX - currentX) * 0.08
  currentY += (targetY - currentY) * 0.08
  mouseX.value = Math.round(currentX)
  mouseY.value = Math.round(currentY)
  animFrame = requestAnimationFrame(animateGlow)
}

onMounted(() => {
  window.addEventListener('mousemove', handleMouseMove)
  animateGlow()
  fetchUnreadCount()
})

// 获取未读消息数量
async function fetchUnreadCount() {
  try {
    const res = await getUnreadCount()
    if (res?.code === 200 && res.data) {
      unreadCount.value = res.data.count || 0
    }
  } catch (error) {
    console.error('获取未读消息数量失败:', error)
  }
}

onUnmounted(() => {
  window.removeEventListener('mousemove', handleMouseMove)
  cancelAnimationFrame(animFrame)
})

// 当前角色
const currentRole = computed(() => userStore.userInfo?.role)
const currentRoute = computed(() => route.path)
const pageTitle = computed(() => (route.meta.title as string) || '工作台')

const roleText = computed(() => {
  const roleMap: Record<string, string> = {
    admin: '管理员',
    teacher: '教师',
    student: '学生'
  }
  return roleMap[userStore.userInfo?.role || ''] || ''
})

function getRoleTagType() {
  const map: Record<string, string> = {
    admin: 'danger',
    teacher: 'warning',
    student: ''
  }
  return map[currentRole.value || ''] || 'info'
}

interface MenuItem {
  title: string
  path: string
  icon: any
  roles: string[]
}
interface MenuGroup {
  title: string
  icon: any
  items?: MenuItem[]
  hasChildren?: boolean
}

const menuGroups = computed<MenuGroup[]>(() => [
  {
    title: '首页',
    icon: markRaw(HomeFilled),
    items: [
      { title: '工作台', path: '/dashboard', icon: markRaw(HomeFilled), roles: ['admin', 'teacher', 'student'] },
      { title: '工作室大厅', path: '/studio-hall', icon: markRaw(OfficeBuilding), roles: ['admin', 'teacher', 'student'] }
    ]
  },
  {
    title: '我的工作室',
    icon: markRaw(School),
    items: [
      { title: '我的工作室', path: '/my-studios', icon: markRaw(School), roles: ['admin', 'teacher', 'student'] },
      { title: '我的任务', path: '/my-tasks', icon: markRaw(List), roles: ['student'] }
    ]
  },
  {
    title: '项目管理',
    icon: markRaw(Folder),
    items: [
      { title: '项目列表', path: '/projects', icon: markRaw(Folder), roles: ['student', 'teacher', 'admin'] }
    ]
  },
  {
    title: '审核管理',
    icon: markRaw(Edit),
    items: [
      { title: '申请审核', path: '/reviews', icon: markRaw(Edit), roles: ['admin', 'teacher'] }
    ]
  },
  {
    title: '工作室管理',
    icon: markRaw(Management),
    items: [
      { title: '工作室管理', path: '/studio-management', icon: markRaw(Management), roles: ['admin', 'teacher'] }
    ]
  },
  {
    title: '用户管理',
    icon: markRaw(User),
    items: [
      { title: '用户管理', path: '/users', icon: markRaw(User), roles: ['admin'] }
    ]
  },
  {
    title: '功能模块',
    icon: markRaw(Setting),
    items: [
      { title: '招新管理', path: '/recruitment-management', icon: markRaw(Plus), roles: ['admin', 'teacher'] },
      { title: '竞赛管理', path: '/competitions', icon: markRaw(Trophy), roles: ['admin', 'teacher'] },
      { title: '设备管理', path: '/equipment', icon: markRaw(Monitor), roles: ['admin', 'teacher'] },
      { title: '公告管理', path: '/announcements', icon: markRaw(Bell), roles: ['admin', 'teacher'] },
      { title: '数据看板', path: '/dashboard-data', icon: markRaw(TrendCharts), roles: ['admin', 'teacher', 'student'] }
    ]
  },
  {
    title: '考勤管理',
    icon: markRaw(Clock),
    items: [
      { title: '考勤管理', path: '/attendance', icon: markRaw(Clock), roles: ['admin', 'teacher', 'student'] }
    ]
  },
  {
    title: '成果与竞赛',
    icon: markRaw(Collection),
    items: [
      { title: '成果展示', path: '/achievements', icon: markRaw(Collection), roles: ['admin', 'teacher', 'student'] }
    ]
  },
  {
    title: '消息中心',
    icon: markRaw(Message),
    items: [
      { title: '消息中心', path: '/messages', icon: markRaw(Message), roles: ['admin', 'teacher', 'student'] },
      { title: '意见反馈', path: '/feedback', icon: markRaw(ChatDotRound), roles: ['admin', 'teacher', 'student'] }
    ]
  },
  {
    title: '系统管理',
    icon: markRaw(Key),
    items: [
      { title: '申请处理', path: '/admin/reviews', icon: markRaw(Key), roles: ['admin'] }
    ]
  }
])

function checkRole(roles?: string[]) {
  if (!roles || roles.length === 0) return true
  return roles.includes(currentRole.value || '')
}

function toggleCollapse() {
  isCollapse.value = !isCollapse.value
}

function toggleFullScreen() {
  if (!document.fullscreenElement) {
    document.documentElement.requestFullscreen()
  } else {
    document.exitFullscreen()
  }
}

function handleCommand(command: string) {
  if (command === 'logout') {
    ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(() => {
      userStore.logout()
      router.push({ name: 'Login' })
    }).catch(() => {})
  } else if (command === 'modify-password') {
    router.push({ name: 'ModifyPassword' })
  }
}
</script>

<style scoped lang="scss">
/* ===== Design Tokens - 与Login页统一 ===== */
$primary: #7aa8d4;
$primary-light: #a8c8e8;
$primary-lighter: #c4dcf0;
$primary-dark: #5a9ac4;
$accent-warm: #f0c8a8;
$text-primary: #3d5a6c;
$text-secondary: #6b8a9a;
$text-muted: #94b4c4;
$glass-bg: rgba(255, 255, 255, 0.65);
$glass-border: rgba(168, 200, 232, 0.35);
$sidebar-bg-start: rgba(248, 252, 256, 0.95);
$sidebar-bg-end: rgba(240, 248, 252, 0.92);

.main-layout {
  display: flex;
  height: 100vh;
  overflow: hidden;

  &.is-collapse .sidebar-logo .logo-full { display: none; }
  &.is-collapse .sidebar-logo .logo-icon { display: flex; }
}

/* ===== 光晕效果 ===== */
.cursor-glow {
  position: fixed;
  width: 550px;
  height: 550px;
  border-radius: 50%;
  background: radial-gradient(
    circle at center,
    rgba(168, 200, 232, 0.28) 0%,
    rgba(168, 200, 232, 0.15) 22%,
    rgba(196, 220, 240, 0.06) 45%,
    transparent 60%
  );
  transform: translate(-50%, -50%);
  pointer-events: none;
  z-index: 0;
  transition: left 0.12s ease-out, top 0.12s ease-out;
}

/* ===== 浅色侧边栏 ===== */
.sidebar {
  background: linear-gradient(180deg, $sidebar-bg-start 0%, $sidebar-bg-end 100%);
  backdrop-filter: blur(30px);
  -webkit-backdrop-filter: blur(30px);
  display: flex;
  flex-direction: column;
  transition: width 0.35s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow:
    2px 0 24px rgba(122, 168, 212, 0.12),
    -1px 0 0 $glass-border;
  z-index: 100;
  overflow: hidden;
  position: relative;

  &::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 12px;
    right: 12px;
    height: 80px;
    background: linear-gradient(to top, rgba(168, 200, 232, 0.04), transparent);
    pointer-events: none;
    border-radius: 16px 16px 0 0;
  }

  /* Logo区域 */
  .sidebar-logo {
    height: 68px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 18px;
    border-bottom: 1px solid rgba(168, 200, 232, 0.18);
    position: relative;
    flex-shrink: 0;

    .logo-icon {
      width: 40px;
      height: 40px;
      background: linear-gradient(135deg, $primary-light 0%, $primary 100%);
      border-radius: 12px;
      display: none; /* collapse时显示 */
      align-items: center;
      justify-content: center;
      color: #fff;
      box-shadow: 0 4px 14px rgba(122, 168, 212, 0.3);
    }

    .logo-full {
      display: flex;
      flex-direction: column;
      gap: 1px;

      .logo-text {
        font-size: 17px;
        font-weight: 700;
        color: $text-primary;
        letter-spacing: -0.3px;
      }

      .logo-sub {
        font-size: 11px;
        color: $text-muted;
        letter-spacing: 0.5px;
        text-transform: uppercase;
      }
    }

    .collapse-btn {
      color: $text-muted;
      font-size: 17px;
      padding: 7px;
      border-radius: 10px;
      transition: all 0.3s;
      flex-shrink: 0;

      &:hover {
        background: rgba($primary, 0.1);
        color: $primary-dark;
      }
    }
  }

  /* 菜单滚动条 */
  .menu-scrollbar {
    flex: 1;
    overflow-y: auto;
    overflow-x: hidden;
    padding-bottom: 20px;

    &::-webkit-scrollbar { width: 3px; }
    &::-webkit-scrollbar-thumb {
      background: rgba($primary, 0.2);
      border-radius: 3px;
    }
    &::-webkit-scrollbar-track { background: transparent; }
  }

  /* ===== 菜单样式 - 浅色系 ===== */
  .sidebar-menu {
    border-right: none;
    background: transparent;
    padding: 10px 10px 0;

    /* 菜单项 / 子菜单标题统一样式 */
    :deep(.el-menu-item),
    :deep(.el-sub-menu__title) {
      height: 48px;
      line-height: 48px;
      margin: 3px 6px;
      border-radius: 12px;
      color: $text-secondary;
      transition: all 0.28s cubic-bezier(0.4, 0, 0.2, 1);
      position: relative;
      font-weight: 500;
      font-size: 13.5px;

      &:hover {
        background: rgba($primary, 0.08);
        color: $text-primary;
      }

      .el-icon {
        font-size: 17px;
        margin-right: 10px;
        color: inherit;
        transition: transform 0.2s;
      }
    }

    /* 消息中心徽章样式 */
    :deep(.el-badge) {
      display: flex;
      align-items: center;
    }

    :deep(.el-badge__content) {
      border: none;
    }

    /* 激活状态 */
    :deep(.el-menu-item.is-active) {
      background: linear-gradient(135deg, rgba($primary, 0.14) 0%, rgba($primary-light, 0.09) 100%);
      color: $primary-dark;
      font-weight: 600;
      box-shadow:
        inset 0 0 0 1px rgba($primary, 0.15),
        0 2px 8px rgba($primary, 0.1);

      &::after {
        content: '';
        position: absolute;
        left: 8px;
        top: 50%;
        transform: translateY(-50%);
        width: 5px;
        height: 5px;
        background: $primary;
        border-radius: 50%;
        box-shadow: 0 0 6px rgba($primary, 0.5);
      }

      .el-icon {
        color: $primary;
      }
    }

    /* 子菜单 */
    :deep(.el-sub-menu) {
      .el-sub-menu__title:hover {
        background: rgba($primary, 0.08);
      }

      .el-menu {
        background: transparent;

        .el-menu-item {
          height: 42px;
          line-height: 42px;
          margin: 2px 6px 2px 6px;
          padding-left: 44px !important;
          border-radius: 10px;
          font-size: 13px;
        }
      }
    }

    /* ===== 折叠状态 - 图标居中对齐 ===== */
    &.el-menu--collapse {
      padding: 10px 6px 0;

      :deep(.el-sub-menu) {
        width: auto;

        .el-sub-menu__title {
          padding: 0 !important;
          display: flex !important;
          justify-content: center !important;
          align-items: center !important;
          width: 56px;
          height: 48px;
          margin: 3px auto;

          .el-icon {
            margin: 0 !important;
            font-size: 19px;
          }

          .el-sub-menu__icon-arrow {
            display: none !important;
          }

          span { display: none !important; }
        }
      }

      :deep(.el-menu-item) {
        padding: 0 !important;
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 56px;
        height: 48px;
        margin: 3px auto;

        .el-icon {
          margin: 0 !important;
          font-size: 19px;
        }

        span { display: none !important; }

        &.is-active {
          &::after {
            left: 50%;
            transform: translateX(-50%) translateY(-50%);
          }
        }
      }
    }
  }
}

/* ===== 主容器背景 ===== */
.main-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background:
    linear-gradient(155deg, #f5f8fc 0%, #eff5f9 35%, #f2f7fa 70%, #fafcfE 100%);
  position: relative;

  &::before {
    content: '';
    position: absolute;
    inset: 0;
    background-image: radial-gradient(circle at 1px 1px, rgba(168, 200, 232, 0.05) 1px, transparent 0);
    background-size: 42px 42px;
    pointer-events: none;
  }
}

/* ===== 头部 - 毛玻璃效果 ===== */
.main-header {
  height: 64px !important;
  background: rgba(255, 255, 255, 0.78);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px;
  box-shadow:
    0 1px 0 $glass-border,
    0 4px 20px rgba(122, 168, 212, 0.07);
  z-index: 99;
  position: relative;
  flex-shrink: 0;

  .header-left {
    :deep(.el-breadcrumb) {
      .el-breadcrumb__inner {
        color: $text-secondary;
        font-weight: 500;
        &.is-link:hover { color: $primary; }
      }
      .el-breadcrumb__separator { color: $text-muted; }
    }
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 10px;

    .header-action-btn {
      color: $text-secondary;
      width: 38px;
      height: 38px;
      border-radius: 10px;
      transition: all 0.25s;

      &:hover {
        color: $primary;
        background: rgba($primary, 0.1);
      }
    }

    .user-info-card {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 5px 14px 5px 6px;
      border-radius: 14px;
      cursor: pointer;
      transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
      background: $glass-bg;
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border: 1px solid $glass-border;
      box-shadow: 0 2px 12px rgba(122, 168, 212, 0.08);

      &:hover {
        background: rgba(255, 255, 255, 0.88);
        box-shadow: 0 4px 20px rgba(122, 168, 212, 0.14);
        transform: translateY(-1px);
      }

      .user-avatar {
        background: linear-gradient(145deg, $primary-light 0%, $primary 100%);
        color: #fff;
        font-size: 14px;
        font-weight: 600;
        box-shadow:
          0 3px 12px rgba(122, 168, 212, 0.32),
          0 0 0 2px rgba(255, 255, 255, 0.6);
        flex-shrink: 0;
      }

      .user-detail {
        display: flex;
        align-items: center;
        gap: 8px;

        .user-name {
          font-size: 13.5px;
          color: $text-primary;
          font-weight: 600;
        }

        .role-tag {
          font-size: 11px;
          border-radius: 6px;
        }
      }

      .arrow-icon {
        color: $text-muted;
        font-size: 13px;
        transition: transform 0.3s;
      }

      &:hover .arrow-icon {
        transform: rotate(180deg);
      }
    }
  }
}

/* ===== 内容区 ===== */
.main-content {
  flex: 1;
  padding: 26px;
  overflow-y: auto;
  overflow-x: hidden;
  position: relative;
  z-index: 1;

  &::-webkit-scrollbar { width: 5px; }
  &::-webkit-scrollbar-thumb {
    background: rgba($primary, 0.2);
    border-radius: 5px;
  }
  &::-webkit-scrollbar-track { background: transparent; }
}

/* ===== 页面切换动画 ===== */
.page-fade-enter-active,
.page-fade-leave-active {
  transition: opacity 0.22s ease, transform 0.22s ease;
}
.page-fade-enter-from {
  opacity: 0;
  transform: translateY(8px);
}
.page-fade-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}
</style>
