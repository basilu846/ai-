import request from './request'

// 获取竞赛列表
export function getCompetitionList(params?: {
  studio_id?: number
  level?: string
  status?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/competitions',
    method: 'GET',
    params
  })
}

// 获取竞赛详情
export function getCompetition(id: number) {
  return request<any, any>({
    url: `/v1/competitions/${id}`,
    method: 'GET'
  })
}

// 创建竞赛
export function createCompetition(data: any) {
  return request<any, any>({
    url: '/v1/competitions',
    method: 'POST',
    data
  })
}

// 更新竞赛
export function updateCompetition(id: number, data: any) {
  return request<any, any>({
    url: `/v1/competitions/${id}`,
    method: 'PUT',
    data
  })
}

// 删除竞赛
export function deleteCompetition(id: number) {
  return request<any, any>({
    url: `/v1/competitions/${id}`,
    method: 'DELETE'
  })
}

// 获取团队列表
export function getTeamList(competitionId: number) {
  return request<any, any>({
    url: `/v1/competitions/${competitionId}/teams`,
    method: 'GET'
  })
}

// 创建团队
export function createTeam(data: {
  competition_id: number
  name: string
  description?: string
  member_ids?: number[]
}) {
  return request<any, any>({
    url: '/v1/competitions/teams',
    method: 'POST',
    data
  })
}

// 更新团队
export function updateTeam(id: number, data: any) {
  return request<any, any>({
    url: `/v1/competitions/teams/${id}`,
    method: 'PUT',
    data
  })
}

// 删除团队
export function deleteTeam(id: number) {
  return request<any, any>({
    url: `/v1/competitions/teams/${id}`,
    method: 'DELETE'
  })
}

// 获取进度列表
export function getProgressList(teamId: number) {
  return request<any, any>({
    url: `/v1/competitions/teams/${teamId}/progress`,
    method: 'GET'
  })
}

// 提交进度
export function createProgress(data: {
  team_id: number
  title: string
  content: string
  progress?: number
  attachments?: string
}) {
  return request<any, any>({
    url: '/v1/competitions/progress',
    method: 'POST',
    data
  })
}

// 更新进度
export function updateProgress(id: number, data: any) {
  return request<any, any>({
    url: `/v1/competitions/progress/${id}`,
    method: 'PUT',
    data
  })
}