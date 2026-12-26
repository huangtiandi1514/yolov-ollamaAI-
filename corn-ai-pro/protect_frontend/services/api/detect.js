/**
 * 病害检测接口
 */
import { request, uploadFile, showLoading, hideLoading } from '@/services/request.js'
import config from '@/config/index.js'

/** 单图检测 + AI 诊断（可附带实时位置 lng/lat） */
export function detectDisease(filePath, conf = 0.25, location = null) {
  const formData = { conf }
  if (location && location.lng && location.lat) {
    formData.lng = location.lng
    formData.lat = location.lat
  }
  return uploadFile({
    url: '/api/detect',
    filePath,
    name: 'image',
    formData,
    loadingText: 'AI 检测中...',
  })
}

/** 获取检测标注图（返回 JPEG） */
export function getDetectImage(filePath, conf = 0.25) {
  return uploadFile({
    url: '/api/detect/image',
    filePath,
    name: 'image',
    formData: { conf },
    loadingText: '生成标注图...',
  })
}

/**
 * 批量检测（走服务端批量接口，串行上传 + 进度提示）
 * @param {string[]} filePaths
 * @param {number} conf
 * @param {(done:number,total:number)=>void} [onProgress]
 */
export async function batchDetect(filePaths, conf = 0.25, onProgress) {
  const total = filePaths.length
  const results = []
  showLoading('正在准备上传...')

  // 并发控制：保持少量并发，避免打爆本地服务
  const queue = filePaths.map((filePath, idx) => ({ filePath, idx }))
  const workers = Array.from({ length: Math.min(config.BATCH_CONCURRENCY, total) }, async () => {
    while (queue.length) {
      const { filePath, idx } = queue.shift()
      try {
        const data = await uploadFile({
          url: '/api/detect',
          filePath,
          name: 'image',
          formData: { conf },
          showLoading: false,
        })
        results[idx] = { id: idx, imagePath: filePath, success: true, ...data }
      } catch (err) {
        results[idx] = {
          id: idx,
          imagePath: filePath,
          success: false,
          error: (err && err.msg) || '检测失败',
        }
      }
      const done = results.filter(Boolean).length
      showLoading(`批量检测中 ${done}/${total}`)
      if (onProgress) onProgress(done, total)
    }
  })

  await Promise.all(workers)
  hideLoading()
  return results.filter(Boolean).sort((a, b) => a.id - b.id)
}
