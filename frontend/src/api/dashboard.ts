import request from './request'

// 获取仪表盘统计数据
export function getDashboardStats() {
  return request<any, any>({
    url: '/v1/dashboard/stats',
    method: 'GET'
  })
}

// 获取项目进度分布
export function getProjectProgressStats(params?: { studio_id?: number }) {
  return request<any, any>({
    url: '/v1/dashboard/project-progress',
    method: 'GET',
    params
  })
}

// 获取考勤统计数据
export function getAttendanceStats(params?: { studio_id?: number; year?: number; month?: number }) {
  return request<any, any>({
    url: '/v1/dashboard/attendance',
    method: 'GET',
    params
  })
}

// 获取招新趋势数据
export function getRecruitmentTrend(params?: { year?: number }) {
  return request<any, any>({
    url: '/v1/dashboard/recruitment-trend',
    method: 'GET',
    params
  })
}

// 获取工作室活跃度
export function getStudioActivity(params?: { studio_id?: number }) {
  return request<any, any>({
    url: '/v1/dashboard/studio-activity',
    method: 'GET',
    params
  })
}

// 获取项目甘特图数据
export function getProjectGantt(params?: { studio_id?: number }) {
  return request<any, any>({
    url: '/v1/dashboard/project-gantt',
    method: 'GET',
    params
  })
}