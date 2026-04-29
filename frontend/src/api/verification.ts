import request from './request'

// 发送验证码
export function sendVerificationCode(data: {
  action: string
  email?: string
  phone?: string
}) {
  return request<any, any>({
    url: '/v1/verification/send',
    method: 'POST',
    data
  })
}

// 验证验证码
export function verifyCode(data: {
  user_id: number
  code: string
  action: string
}) {
  return request<any, any>({
    url: '/v1/verification/verify',
    method: 'POST',
    data
  })
}

// 仅验证验证码
export function verifyCodeOnly(data: {
  user_id: number
  code: string
  action: string
}) {
  return request<any, any>({
    url: '/v1/verification/verify-only',
    method: 'POST',
    data
  })
}

// 发送密码重置验证码
export function sendPasswordResetCode(email: string) {
  return request<any, any>({
    url: '/v1/verification/password-reset/send',
    method: 'POST',
    params: { email }
  })
}