import request from './request'

// 获取招新列表
export function getRecruitmentList(params?: {
  studio_id?: number
  status?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/recruitments',
    method: 'GET',
    params
  })
}

// 获取招新详情
export function getRecruitment(id: number) {
  return request<any, any>({
    url: `/v1/recruitments/${id}`,
    method: 'GET'
  })
}

// 创建招新
export function createRecruitment(data: any) {
  return request<any, any>({
    url: '/v1/recruitments',
    method: 'POST',
    data
  })
}

// 更新招新
export function updateRecruitment(id: number, data: any) {
  return request<any, any>({
    url: `/v1/recruitments/${id}`,
    method: 'PUT',
    data
  })
}

// 删除招新
export function deleteRecruitment(id: number) {
  return request<any, any>({
    url: `/v1/recruitments/${id}`,
    method: 'DELETE'
  })
}

// 获取报名列表
export function getApplicantList(recruitmentId: number, params?: {
  status?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: `/v1/recruitments/${recruitmentId}/applicants`,
    method: 'GET',
    params
  })
}

// 提交报名
export function createApplicant(data: {
  recruitment_id: number
  self_introduction?: string
  experience?: string
}) {
  return request<any, any>({
    url: '/v1/recruitments/applicants',
    method: 'POST',
    data
  })
}

// 更新报名状态
export function updateApplicant(id: number, data: any) {
  return request<any, any>({
    url: `/v1/recruitments/applicants/${id}`,
    method: 'PUT',
    data
  })
}

// 获取我的报名记录
export function getMyApplications(params?: { page?: number; size?: number }) {
  return request<any, any>({
    url: '/v1/recruitments/my/applications',
    method: 'GET',
    params
  })
}