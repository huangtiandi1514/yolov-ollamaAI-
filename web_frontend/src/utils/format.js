import { getActiveBaseUrl } from './config'

// 把后端返回的相对路径图片地址补全为完整地址
export function resolveUrl(url) {
  if (!url) return ''
  if (/^https?:\/\//.test(url)) return url
  if (url.startsWith('/')) return getActiveBaseUrl() + url
  return url
}

// 'YYYY-MM-DD HH:MM:SS' -> 'MM-DD HH:mm'
export function formatTime(str) {
  if (!str) return ''
  const d = new Date(str.replace(/-/g, '/'))
  if (isNaN(d.getTime())) return str
  const pad = (n) => (n < 10 ? '0' + n : '' + n)
  return `${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

// 相对时间
export function relativeTime(str) {
  if (!str) return ''
  const d = new Date(str.replace(/-/g, '/'))
  if (isNaN(d.getTime())) return str
  const diff = Date.now() - d.getTime()
  const minute = 60 * 1000
  const hour = 60 * minute
  const day = 24 * hour
  if (diff < minute) return '刚刚'
  if (diff < hour) return Math.floor(diff / minute) + ' 分钟前'
  if (diff < day) return Math.floor(diff / hour) + ' 小时前'
  if (diff < 7 * day) return Math.floor(diff / day) + ' 天前'
  return formatTime(str)
}

// 阅读量格式化
export function formatCount(n) {
  if (!n) return '0'
  if (n >= 10000) return (n / 10000).toFixed(1) + '万'
  return String(n)
}
