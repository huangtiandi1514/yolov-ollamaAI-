/** 数据大屏统计接口 */
import { request } from '@/services/request.js'

export function getDashboardStats() {
  return request({ url: '/api/stats/dashboard', method: 'GET', showLoading: false })
}
