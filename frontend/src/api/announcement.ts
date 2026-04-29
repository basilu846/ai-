import request from './request'

// 获取公告列表
export function getAnnouncementList(params?: {
  category?: string
  is_banner?: boolean
  keyword?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/announcements',
    method: 'GET',
    params
  })
}

// 获取公告详情
export function getAnnouncement(id: number) {
  return request<any, any>({
    url: `/v1/announcements/${id}`,
    method: 'GET'
  })
}

// 创建公告
export function createAnnouncement(data: any) {
  return request<any, any>({
    url: '/v1/announcements',
    method: 'POST',
    data
  })
}

// 更新公告
export function updateAnnouncement(id: number, data: any) {
  return request<any, any>({
    url: `/v1/announcements/${id}`,
    method: 'PUT',
    data
  })
}

// 删除公告
export function deleteAnnouncement(id: number) {
  return request<any, any>({
    url: `/v1/announcements/${id}`,
    method: 'DELETE'
  })
}

// 获取消息列表
export function getMessageList(params?: {
  is_read?: boolean
  type?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/messages',
    method: 'GET',
    params
  })
}

// 发送消息
export function sendMessage(data: {
  receiver_id: number
  title: string
  content: string
  type?: string
  related_id?: number
}) {
  return request<any, any>({
    url: '/v1/messages',
    method: 'POST',
    data
  })
}

// 标记消息已读
export function markMessageRead(id: number) {
  return request<any, any>({
    url: `/v1/messages/${id}/read`,
    method: 'PUT'
  })
}

// 删除消息
export function deleteMessage(id: number) {
  return request<any, any>({
    url: `/v1/messages/${id}`,
    method: 'DELETE'
  })
}

// 获取未读消息数量
export function getUnreadCount() {
  return request<any, any>({
    url: '/v1/messages/unread-count',
    method: 'GET'
  })
}

// 发送群发消息
export function sendGroupMessage(data: {
  title: string
  content: string
  type: string
  studio_id?: number
  target_user_ids?: number[]
}) {
  return request<any, any>({
    url: '/v1/messages/group',
    method: 'POST',
    data
  })
}