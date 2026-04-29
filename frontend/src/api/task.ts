import request from './request'

// 获取我的任务
export function getMyTasks(params?: {
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/tasks/my',
    method: 'GET',
    params
  })
}

// 获取任务详情
export function getTaskDetail(taskId: number) {
  return request<any, any>({
    url: `/v1/tasks/${taskId}`,
    method: 'GET'
  })
}

// 更新任务状态
export function updateTaskStatus(taskId: number, status: string) {
  return request<any, any>({
    url: `/v1/tasks/${taskId}/status`,
    method: 'PATCH',
    data: { status }
  })
}

// 更新任务
export function updateTask(projectId: number, taskId: number, data: {
  title?: string
  description?: string
  assignee_id?: number
  priority?: 'high' | 'medium' | 'low'
  due_date?: string
}) {
  return request<any, any>({
    url: `/v1/projects/${projectId}/tasks/${taskId}`,
    method: 'PATCH',
    data
  })
}

// 删除任务
export function deleteTask(projectId: number, taskId: number) {
  return request<any, any>({
    url: `/v1/projects/${projectId}/tasks/${taskId}`,
    method: 'DELETE'
  })
}
