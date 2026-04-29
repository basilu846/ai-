import request from './request'

interface LoginRequest {
  account: string
  password: string
}

interface LoginResponse {
  access_token: string
  token_type: string
  is_password_changed: boolean
  user_info: {
    id: number
    student_id: string
    name: string
    role: string
    major?: string
    is_password_changed: boolean
  }
}

interface ChangePasswordRequest {
  old_password: string
  new_password: string
}

export function login(data: LoginRequest) {
  return request<any, any>({
    url: '/v1/auth/login',
    method: 'POST',
    data
  })
}

export function changePassword(data: ChangePasswordRequest) {
  return request<any, any>({
    url: '/v1/auth/password',
    method: 'PUT',
    data
  })
}

export function getCurrentUser() {
  return request<any, any>({
    url: '/v1/auth/me',
    method: 'GET'
  })
}
