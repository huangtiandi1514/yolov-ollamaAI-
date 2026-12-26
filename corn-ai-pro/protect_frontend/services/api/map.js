/** 地图接口 */
import { request } from '@/services/request.js'

/** 搜索附近农业站点 */
export function getNearbyHospitals(lng, lat) {
  return request({
    url: '/api/nearby-hospital',
    method: 'GET',
    data: { lng, lat },
    showLoading: false,
  })
}

/** 关键词搜索地点（手动定位） */
export function searchPlace(keyword, lng, lat) {
  return request({ url: '/api/poi-search', method: 'GET', data: { keyword, lng, lat }, showLoading: false })
}

/** AI 智能导航 */
export function aiNavigate(data) {
  return request({
    url: '/api/ai/navigate',
    method: 'POST',
    data,
    showLoading: false,
  })
}
