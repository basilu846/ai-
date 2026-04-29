/*
反馈与建议 API
*/
import request from './request'

// 创建反馈
export function createFeedback(data: {
  type: string
  title: string
  content: string
  is_anonymous?: boolean
  contact?: string
}) {
  return request({
    url: '/v1/feedback',
    method: 'POST',
    data
  })
}

// 获取我的反馈列表
export function getMyFeedbacks(params?: { page?: number; size?: number }) {
  return request({
    url: '/v1/feedback/my',
    method: 'GET',
    params
  })
}

// 获取所有反馈列表（管理员）
export function getFeedbackList(params?: {
  status?: string
  type?: string
  keyword?: string
  page?: number
  size?: number
}) {
  return request({
    url: '/v1/feedback/admin/list',
    method: 'GET',
    params
  })
}

// 回复反馈（管理员）
export function replyFeedback(feedbackId: number, data: { reply: string }) {
  return request({
    url: `/v1/feedback/${feedbackId}/reply`,
    method: 'PATCH',
    data
  })
}

// 更新反馈状态（管理员）
export function updateFeedbackStatus(feedbackId: number, data: { status: string }) {
  return request({
    url: `/v1/feedback/${feedbackId}/status`,
    method: 'PATCH',
    data
  })
}

// 获取待处理数量（管理员）
export function getPendingCount() {
  return request({
    url: '/v1/feedback/admin/pending-count',
    method: 'GET'
  })
}

// 提交密码重置请求
export function requestPasswordReset(data?: { reason?: string }) {
  return request({
    url: '/v1/feedback/password-reset',
    method: 'POST',
    data
  })
}

// 获取密码重置请求列表（管理员）
export function getPasswordResetList(params?: {
  status?: string
  page?: number
  size?: number
}) {
  return request({
    url: '/v1/feedback/password-reset/admin/list',
    method: 'GET',
    params
  })
}

// 处理密码重置请求（管理员）
export function processPasswordReset(requestId: number, data: {
  action: string
  admin_reply?: string
}) {
  return request({
    url: `/v1/feedback/password-reset/${requestId}/process`,
    method: 'PATCH',
    data
  })
}
