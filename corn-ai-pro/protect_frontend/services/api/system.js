/** 系统接口 */
import { request } from '@/services/request.js'

/** 健康检查 */
export function getHealth() {
  return request({ url: '/api/health', method: 'GET', showLoading: false })
}

/** 模型精度评估 */
export function evaluateModel() {
  return request({ url: '/api/evaluate', method: 'GET', showLoading: false })
}
