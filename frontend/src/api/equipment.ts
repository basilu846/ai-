import request from './request'

// 获取设备列表
export function getEquipmentList(params?: {
  studio_id?: number
  category?: string
  status?: string
  keyword?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/equipment',
    method: 'GET',
    params
  })
}

// 获取设备详情
export function getEquipment(id: number) {
  return request<any, any>({
    url: `/v1/equipment/${id}`,
    method: 'GET'
  })
}

// 创建设备
export function createEquipment(data: any) {
  return request<any, any>({
    url: '/v1/equipment',
    method: 'POST',
    data
  })
}

// 更新设备
export function updateEquipment(id: number, data: any) {
  return request<any, any>({
    url: `/v1/equipment/${id}`,
    method: 'PUT',
    data
  })
}

// 删除设备
export function deleteEquipment(id: number) {
  return request<any, any>({
    url: `/v1/equipment/${id}`,
    method: 'DELETE'
  })
}

// 获取预约列表
export function getReservationList(params?: {
  equipment_id?: number
  status?: string
  page?: number
  size?: number
}) {
  return request<any, any>({
    url: '/v1/equipment/reservations',
    method: 'GET',
    params
  })
}

// 创建预约
export function createReservation(data: {
  equipment_id: number
  start_time: string
  end_time: string
  purpose?: string
}) {
  return request<any, any>({
    url: '/v1/equipment/reservations',
    method: 'POST',
    data
  })
}

// 更新预约
export function updateReservation(id: number, data: any) {
  return request<any, any>({
    url: `/v1/equipment/reservations/${id}`,
    method: 'PUT',
    data
  })
}

// 取消预约
export function cancelReservation(id: number) {
  return request<any, any>({
    url: `/v1/equipment/reservations/${id}`,
    method: 'DELETE'
  })
}