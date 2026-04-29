import request from './request'

// 获取公共工作室列表（无需登录）
export function getPublicStudioList(params?: {
  page?: number
  size?: number
  keyword?: string
  major?: string
}) {
  return request<any, any>({
    url: '/v1/public/studios',
    method: 'GET',
    params
  })
}

// 申请加入工作室（无需登录）
export function applyForStudio(studioId: number, data: {
  student_id: string
  name: string
  apply_reason?: string
}) {
  return request<any, any>({
    url: `/v1/public/studios/${studioId}/apply`,
    method: 'POST',
    data
  })
}

// 已登录用户申请加入工作室
export function applyForStudioLoggedin(studioId: number, data?: {
  apply_reason?: string
}) {
  return request<any, any>({
    url: `/v1/studios/${studioId}/apply`,
    method: 'POST',
    data: data || {}
  })
}

// 获取工作室列表（需登录）
export function getStudioList(params?: {
  page?: number
  size?: number
  keyword?: string
  major?: string
}) {
  return request<any, any>({
    url: '/v1/public/studios',
    method: 'GET',
    params
  })
}

// 获取工作室详情
export function getStudioDetail(studioId: number) {
  return request<any, any>({
    url: `/v1/public/studios/${studioId}`,
    method: 'GET'
  })
}

// 游客申请加入工作室
export function applyStudio(studioId: number, data: {
  student_id: string
  name: string
  apply_reason?: string
}) {
  return request<any, any>({
    url: `/v1/public/studios/${studioId}/apply`,
    method: 'POST',
    data
  })
}

// 获取我的工作室列表
export function getMyStudios() {
  return request<any, any>({
    url: '/v1/studios/my',
    method: 'GET'
  })
}

// 获取教师/管理员负责的工作室列表（包含所有状态）
export function getTeacherStudios() {
  return request<any, any>({
    url: '/v1/studios/teacher/my-studios',
    method: 'GET'
  })
}

// 获取申请列表（教师/管理员审核页面）
export function getApplications(params?: {
  status?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/studios/admin/applications',
    method: 'GET',
    params
  })
}

// 审核申请
export function reviewApplication(memberId: number, data: {
  action: 'approve' | 'reject'
  reject_reason?: string
}) {
  return request<any, any>({
    url: `/v1/studio-members/${memberId}/review`,
    method: 'PATCH',
    data
  })
}

// 获取工作室成员列表
export function getStudioMembers(studioId: number, params?: {
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: `/v1/studios/${studioId}/members`,
    method: 'GET',
    params
  })
}

// 创建工作室（教师/管理员）
export function createStudio(data: {
  name: string
  major: string
  description?: string
}) {
  return request<any, any>({
    url: '/v1/studios',
    method: 'POST',
    data
  })
}

// 更新工作室（教师/管理员）
export function updateStudio(studioId: number, data: {
  name?: string
  major?: string
  description?: string
  status?: string
}) {
  return request<any, any>({
    url: `/v1/studios/${studioId}`,
    method: 'PUT',
    data
  })
}
