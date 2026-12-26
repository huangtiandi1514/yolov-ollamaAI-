/** 格式化工具 */

/** 距离格式化：米 -> 米/公里 */
export function formatDistance(meters) {
  if (meters === null || meters === undefined || isNaN(meters)) return '--'
  if (meters < 1000) return `${Math.round(meters)}m`
  return `${(meters / 1000).toFixed(1)}km`
}

/** 时间格式化：兼容 ISO / 时间戳 / 'YYYY-MM-DD HH:mm:ss' */
export function formatTime(time) {
  if (!time) return ''
  const str = String(time)
  // 'YYYY-MM-DD HH:mm:ss' 直接截取
  const match = str.match(/(\d{4})[-/](\d{1,2})[-/](\d{1,2})[ T](\d{1,2}):(\d{2})/)
  if (match) {
    return `${match[1]}-${match[2]}-${match[3]} ${match[4]}:${match[5]}`
  }
  return str
}

/** 病害统计 -> 文案 */
export function countsToText(counts) {
  if (!counts || Object.keys(counts).length === 0) return '未检测到玉米病害，植株状态正常。'
  return Object.entries(counts)
    .map(([name, count]) => `检测到【${name}】: ${count} 处`)
    .join('\n')
}

/** 内容安全格式化（兼容任意类型） */
export function toText(content) {
  if (content === null || content === undefined) return ''
  if (typeof content === 'string') return content.trim()
  if (typeof content === 'object') {
    try {
      return JSON.stringify(content)
    } catch (e) {
      return String(content)
    }
  }
  return String(content)
}
