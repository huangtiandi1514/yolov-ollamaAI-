/**
 * 轻提示 / 加载态工具（统一转发自 @/services/request.js 的自包含实现）
 */
import { toast, showLoading, hideLoading } from '@/services/request.js'

export { toast, showLoading, hideLoading }

export function showSuccess(title) {
  toast(title, 'success')
}

export function showModal(options) {
  return new Promise((resolve) => {
    uni.showModal({
      title: options.title || '提示',
      content: options.content || '',
      confirmText: options.confirmText || '确定',
      cancelText: options.cancelText || '取消',
      success: (res) => resolve(res.confirm),
      fail: () => resolve(false),
    })
  })
}
