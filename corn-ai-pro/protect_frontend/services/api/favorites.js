/** 收藏方案接口 */
import { request } from '@/services/request.js'

export function getFavorites() {
  return request({ url: '/api/favorites', method: 'GET', showLoading: false })
}

export function addFavorite(title, content) {
  return request({
    url: '/api/favorites/add',
    method: 'POST',
    data: { title, content },
    showLoading: false,
  })
}

export function deleteFavorite(index) {
  return request({
    url: '/api/favorites/delete',
    method: 'POST',
    data: { index },
    showLoading: false,
  })
}
