/** 检测记录接口 */
import { request } from '@/services/request.js'

export function getRecords() {
  return request({ url: '/api/records', method: 'GET', showLoading: false })
}

export function deleteRecord(record) {
  return request({
    url: '/api/records/delete',
    method: 'POST',
    data: { record },
    showLoading: false,
  })
}
