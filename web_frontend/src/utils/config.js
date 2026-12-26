// 真机调试时填写自己的后端主机名。
let baseHost = '127.0.0.1'
// #ifdef H5
if (typeof window !== 'undefined' && window.location && window.location.hostname) {
  baseHost = window.location.hostname
}
// #endif

const BASE_URL = 'http://' + baseHost + ':5000'

export const API_BASE_URLS = [BASE_URL]

let activeBaseUrl = BASE_URL

export function setActiveBaseUrl(url) {
  if (url) activeBaseUrl = url
}

export function getActiveBaseUrl() {
  return activeBaseUrl
}

export default BASE_URL


