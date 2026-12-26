/** AI 对话接口 */
import { request } from '@/services/request.js'

export function aiChat(message, history = []) {
  return request({
    url: '/api/chat',
    method: 'POST',
    data: { message, history },
    showLoading: false,
  })
}
