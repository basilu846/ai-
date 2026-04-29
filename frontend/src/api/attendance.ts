import request from './request'

// 获取考勤记录列表
export function getAttendanceList(params?: {
  user_id?: number
  studio_id?: number
  start_date?: string
  end_date?: string
  status?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/attendance/records',
    method: 'GET',
    params
  })
}

// 创建考勤记录
export function createAttendance(data: any) {
  return request<any, any>({
    url: '/v1/attendance/records',
    method: 'POST',
    data
  })
}

// 更新考勤记录
export function updateAttendance(id: number, data: any) {
  return request<any, any>({
    url: `/v1/attendance/records/${id}`,
    method: 'PUT',
    data
  })
}

// 签到
export function checkIn() {
  return request<any, any>({
    url: '/v1/attendance/check-in',
    method: 'POST'
  })
}

// 签退
export function checkOut() {
  return request<any, any>({
    url: '/v1/attendance/check-out',
    method: 'POST'
  })
}

// 获取排班列表
export function getScheduleList(params?: {
  studio_id?: number
  user_id?: number
  start_date?: string
  end_date?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/attendance/schedules',
    method: 'GET',
    params
  })
}

// 创建排班
export function createSchedule(data: any) {
  return request<any, any>({
    url: '/v1/attendance/schedules',
    method: 'POST',
    data
  })
}

// 更新排班
export function updateSchedule(id: number, data: any) {
  return request<any, any>({
    url: `/v1/attendance/schedules/${id}`,
    method: 'PUT',
    data
  })
}

// 删除排班
export function deleteSchedule(id: number) {
  return request<any, any>({
    url: `/v1/attendance/schedules/${id}`,
    method: 'DELETE'
  })
}

// 获取考勤统计
export function getStatistics(params?: {
  user_id?: number
  studio_id?: number
  year?: number
  month?: number
}) {
  return request<any, any>({
    url: '/v1/attendance/statistics',
    method: 'GET',
    params
  })
}

// 获取考勤统计汇总
export function getStatisticsSummary(studio_id?: number) {
  return request<any, any>({
    url: '/v1/attendance/statistics/summary',
    method: 'GET',
    params: { studio_id }
  })
}