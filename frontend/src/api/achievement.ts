import request from './request'

// 获取成果列表
export function getAchievementList(params?: {
  studio_id?: number
  category?: string
  keyword?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/achievements',
    method: 'GET',
    params
  })
}

// 获取成果详情
export function getAchievement(id: number) {
  return request<any, any>({
    url: `/v1/achievements/${id}`,
    method: 'GET'
  })
}

// 创建成果
export function createAchievement(data: any) {
  return request<any, any>({
    url: '/v1/achievements',
    method: 'POST',
    data
  })
}

// 更新成果
export function updateAchievement(id: number, data: any) {
  return request<any, any>({
    url: `/v1/achievements/${id}`,
    method: 'PUT',
    data
  })
}

// 删除成果
export function deleteAchievement(id: number) {
  return request<any, any>({
    url: `/v1/achievements/${id}`,
    method: 'DELETE'
  })
}