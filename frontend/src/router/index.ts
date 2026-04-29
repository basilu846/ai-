import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/public/Login.vue'),
    meta: { requiresAuth: false, title: '登录' }
  },
  {
    path: '/studio-hall',
    name: 'StudioHall',
    component: () => import('@/views/public/StudioHall.vue'),
    meta: { requiresAuth: false, title: '工作室大厅' }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: '/dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '工作台' }
      },
      {
        path: '/my-studios',
        name: 'MyStudios',
        component: () => import('@/views/student/MyStudios.vue'),
        meta: { title: '我的工作室', roles: ['student', 'teacher', 'admin'] }
      },
      {
        path: '/my-tasks',
        name: 'MyTasks',
        component: () => import('@/views/student/MyTasks.vue'),
        meta: { title: '我的任务', roles: ['student'] }
      },
      {
        path: '/projects',
        name: 'ProjectList',
        component: () => import('@/views/projects/ProjectList.vue'),
        meta: { title: '项目列表', roles: ['student', 'teacher', 'admin'] }
      },
      {
        path: '/projects/:id',
        name: 'ProjectDetail',
        component: () => import('@/views/projects/ProjectDetail.vue'),
        meta: { title: '项目详情', roles: ['student', 'teacher', 'admin'] }
      },
      {
        path: '/reviews',
        name: 'Reviews',
        component: () => import('@/views/teacher/Reviews.vue'),
        meta: { title: '申请审核', roles: ['teacher', 'admin'] }
      },
      {
        path: '/studio-management',
        name: 'StudioManagement',
        component: () => import('@/views/teacher/StudioManagement.vue'),
        meta: { title: '工作室管理', roles: ['teacher', 'admin'] }
      },
      {
        path: '/users',
        name: 'UserManagement',
        component: () => import('@/views/admin/UserManagement.vue'),
        meta: { title: '用户管理', roles: ['admin'] }
      },
      {
        path: '/recruitment-management',
        name: 'RecruitmentManagement',
        component: () => import('@/views/admin/RecruitmentManagement.vue'),
        meta: { title: '招新管理', roles: ['admin', 'teacher'] }
      },
      {
        path: '/achievements',
        name: 'AchievementWall',
        component: () => import('@/views/AchievementWall.vue'),
        meta: { title: '成果展示', roles: ['student', 'teacher', 'admin'] }
      },
      {
        path: '/competitions',
        name: 'CompetitionManagement',
        component: () => import('@/views/admin/CompetitionManagement.vue'),
        meta: { title: '竞赛管理', roles: ['admin', 'teacher'] }
      },
      {
        path: '/attendance',
        name: 'AttendanceManagement',
        component: () => import('@/views/admin/AttendanceManagement.vue'),
        meta: { title: '考勤管理', roles: ['student', 'teacher', 'admin'] }
      },
      {
        path: '/equipment',
        name: 'EquipmentManagement',
        component: () => import('@/views/admin/EquipmentManagement.vue'),
        meta: { title: '设备管理', roles: ['admin', 'teacher'] }
      },
      {
        path: '/announcements',
        name: 'AnnouncementManagement',
        component: () => import('@/views/admin/AnnouncementManagement.vue'),
        meta: { title: '公告管理', roles: ['admin', 'teacher'] }
      },
      {
        path: '/messages',
        name: 'MessageCenter',
        component: () => import('@/views/MessageCenter.vue'),
        meta: { title: '消息中心', roles: ['student', 'teacher', 'admin'] }
      },
      {
        path: '/dashboard-data',
        name: 'DataDashboard',
        component: () => import('@/views/DataDashboard.vue'),
        meta: { title: '数据看板', roles: ['student', 'teacher', 'admin'] }
      },
      {
        path: '/feedback',
        name: 'Feedback',
        component: () => import('@/views/Feedback.vue'),
        meta: { title: '意见反馈', roles: ['student', 'teacher', 'admin'] }
      },
      {
        path: '/admin/reviews',
        name: 'AdminReviews',
        component: () => import('@/views/admin/AdminReviews.vue'),
        meta: { title: '申请处理', roles: ['admin'] }
      }
    ]
  },
  {
    path: '/modify-password',
    name: 'ModifyPassword',
    component: () => import('@/views/public/ModifyPassword.vue'),
    meta: { requiresAuth: true, title: '修改密码' }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: { title: '404 Not Found' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 直接从 localStorage 获取 token，避免 Pinia store 初始化问题
  const token = localStorage.getItem('token')
  const userStore = useUserStore()
  const isPasswordChanged = userStore.userInfo?.is_password_changed

  // 设置页面标题
  document.title = `${to.meta.title || 'AI学院工作室管理系统'}`

  // 需要登录的页面
  if (to.meta.requiresAuth !== false) {
    if (!token) {
      next({ name: 'Login', query: { redirect: to.fullPath } })
      return
    }

    // 首次登录必须修改密码
    if (isPasswordChanged === false && to.name !== 'ModifyPassword') {
      next({ name: 'ModifyPassword' })
      return
    }

    // 角色权限检查
    if (to.meta.roles && Array.isArray(to.meta.roles)) {
      const userRole = userStore.userInfo?.role
      if (userRole && !to.meta.roles.includes(userRole)) {
        next({ name: 'Dashboard' })
        return
      }
    }
  } else {
    // 已登录访问公共页面，跳转到首页
    if (token && to.name === 'Login') {
      next({ name: 'Dashboard' })
      return
    }
  }

  next()
})

export default router
