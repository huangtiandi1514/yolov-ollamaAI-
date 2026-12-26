// ============================================================
// 后端地址集中配置
// ------------------------------------------------------------
// H5 开发环境：http://127.0.0.1:5000
// 手机 / 微信开发者工具访问电脑后端时，请改成电脑的局域网 IP，例如：
//   const BASE_URL = 'http://192.168.1.100:5000'
// 小程序真机调试请在 manifest.json -> mp-weixin 中配置合法域名（或开发工具关闭校验）。
// ============================================================
// H5 自动使用当前访问网站的主机名：
// localhost:5173 -> localhost:5000，局域网访问 -> 同一台电脑的局域网 IP:5000
let baseHost = '192.168.3.18'

// #ifdef H5
if (typeof window !== 'undefined' && window.location && window.location.hostname) {
  baseHost = window.location.hostname
}
// #endif

const BASE_URL = 'http://' + baseHost + ':5000'

// 同一套代码支持多个后端入口。当前地址连接失败时会自动尝试下一个，
// 因此 localhost、当前局域网 IP、192.168.6.127 和 127.0.0.1 都可以使用。
export const API_BASE_URLS = Array.from(new Set([
  BASE_URL,
  'http://192.168.3.18:5000',
  'http://192.168.6.127:5000',
  'http://127.0.0.1:5000',
  'http://localhost:5000',
]))

let activeBaseUrl = BASE_URL

export function setActiveBaseUrl(url) {
  if (url) activeBaseUrl = url
}

export function getActiveBaseUrl() {
  return activeBaseUrl
}

export default BASE_URL


