import request from './request'

// 获取项目列表
export function getProjectList(params?: {
  studio_id?: number
  status?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/projects',
    method: 'GET',
    params
  })
}

// 获取项目详情
export function getProjectDetail(projectId: number) {
  return request<any, any>({
    url: `/v1/projects/${projectId}`,
    method: 'GET'
  })
}

// 创建项目
export function createProject(data: {
  studio_id: number
  name: string
  type: 'self_research' | 'enterprise'
  leader_id: number
  member_ids: number[]
  start_date?: string
  end_date?: string
  description?: string
}) {
  return request<any, any>({
    url: '/v1/projects',
    method: 'POST',
    data
  })
}

// 更新项目
export function updateProject(projectId: number, data: any) {
  return request<any, any>({
    url: `/v1/projects/${projectId}`,
    method: 'PATCH',
    data
  })
}

// 更新项目状态
export function updateProjectStatus(projectId: number, status: string) {
  return request<any, any>({
    url: `/v1/projects/${projectId}/status`,
    method: 'PATCH',
    params: { status }
  })
}

// 添加项目成员
export function addProjectMember(projectId: number, data: {
  user_id: number
  role?: string
}) {
  return request<any, any>({
    url: `/v1/projects/${projectId}/members`,
    method: 'POST',
    data
  })
}

// 移除项目成员
export function removeProjectMember(projectId: number, userId: number) {
  return request<any, any>({
    url: `/v1/projects/${projectId}/members/${userId}`,
    method: 'DELETE'
  })
}

// 修改项目成员角色
export function updateProjectMemberRole(projectId: number, userId: number, role: string) {
  return request<any, any>({
    url: `/v1/projects/${projectId}/members/${userId}`,
    method: 'PATCH',
    data: { role }
  })
}

// 删除项目
export function deleteProject(projectId: number) {
  return request<any, any>({
    url: `/v1/projects/${projectId}`,
    method: 'DELETE'
  })
}

// 获取项目任务列表
export function getProjectTasks(projectId: number, params?: {
  status?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: `/v1/projects/${projectId}/tasks`,
    method: 'GET',
    params
  })
}

// 创建任务
export function createTask(projectId: number, data: {
  title: string
  description?: string
  assignee_id?: number
  priority?: 'high' | 'medium' | 'low'
  due_date?: string
}) {
  return request<any, any>({
    url: `/v1/projects/${projectId}/tasks`,
    method: 'POST',
    data
  })
}

// ==================== 项目资料管理 ====================
// 获取项目资料列表
export function getProjectFiles(projectId: number, params?: {
  file_type?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: `/v1/projects/${projectId}/files`,
    method: 'GET',
    params
  })
}
