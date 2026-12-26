/** 病害知识库接口 */
import { request } from '@/services/request.js'

export function getKnowledge(params = {}) {
  return request({ url: '/api/knowledge', method: 'GET', data: params, showLoading: false })
}

export function getKnowledgeDetail(id) {
  return request({ url: '/api/knowledge/' + id, method: 'GET', showLoading: false })
}
