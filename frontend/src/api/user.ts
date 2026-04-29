import request from './request'

// 搜索用户（所有登录用户可用，用于消息中心等场景）
export function searchUsers(params?: {
  role?: string
  keyword?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/users/search',
    method: 'GET',
    params
  })
}

// 获取用户列表（仅管理员）
export function getUserList(params?: {
  role?: string
  keyword?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/users',
    method: 'GET',
    params
  })
}

// 创建用户
export function createUser(data: {
  student_id: string
  name: string
  role: string
  major?: string
}) {
  return request<any, any>({
    url: '/v1/users',
    method: 'POST',
    data
  })
}

// 更新用户
export function updateUser(userId: number, data: any) {
  return request<any, any>({
    url: `/v1/users/${userId}`,
    method: 'PATCH',
    data
  })
}

// 删除用户
export function deleteUser(userId: number) {
  return request<any, any>({
    url: `/v1/users/${userId}`,
    method: 'DELETE'
  })
}

// 批量操作
export function batchOperation(data: {
  user_ids: number[]
  action: 'enable' | 'disable' | 'reset_password' | 'delete'
}) {
  return request<any, any>({
    url: '/v1/users/batch/operation',
    method: 'POST',
    data
  })
}

// 批量更新角色
export function batchUpdateRole(data: {
  user_ids: number[]
  role: 'admin' | 'teacher' | 'student'
}) {
  return request<any, any>({
    url: '/v1/users/batch/update-role',
    method: 'POST',
    data
  })
}
