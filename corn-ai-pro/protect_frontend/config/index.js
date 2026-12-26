/**
 * 全局环境配置
 *
 * BACKEND_HOSTS：后端地址候选列表（自动切换）
 *  - 请求会按顺序尝试，第一个连不上自动试下一个，成功后记住最快可用的那个
 *  - H5（浏览器调试）：自动使用当前网页主机名连接 5001 端口
 *  - App（真机 / APK）：手机访问不到 127.0.0.1，需填电脑的局域网 IP
 *
 * ⚠️ 打包 APK 前请确认 App 端 IP：
 *    1. 电脑 cmd 执行 ipconfig，找到 "WLAN" 或 "以太网" 的 IPv4 地址
 *    2. 手机连电脑热点时，电脑 IP 通常为 192.168.137.1
 *    3. 手机连同一 Wi-Fi 时，填路由器分配的 IP（如 192.168.3.18）
 *    4. 网络变化后 IP 会变，把新 IP 加入列表即可，无需删除旧的
 */
// App / APK 端候选（按优先级；Wi-Fi 地址变化时需同步更新）
let BACKEND_HOSTS = [
  'http://192.168.75.127:5001', // 当前电脑 Wi-Fi IPv4
  'http://192.168.6.127:5001',  // 旧 Wi-Fi IP
  'http://192.168.3.18:5001',   // 旧 Wi-Fi IP
  'http://192.168.137.1:5001',  // 电脑热点
]
// #ifdef H5
// 浏览器通过电脑局域网地址访问时，API 自动使用同一台电脑的后端地址。
const h5Hostname = typeof window !== 'undefined' && window.location
  ? window.location.hostname
  : ''
BACKEND_HOSTS = [
  ...(h5Hostname ? [`http://${h5Hostname}:5001`] : []),
  'http://192.168.75.127:5001', // 当前电脑 Wi-Fi IPv4
  'http://192.168.6.127:5001',  // 旧 Wi-Fi IP
  'http://192.168.3.18:5001',   // 旧 Wi-Fi IP
  'http://192.168.137.1:5001',  // 电脑热点
]
// #endif

// 兼容旧代码：BASE_URL 取第一个候选
const BASE_URL = BACKEND_HOSTS[0]

export default {
  BASE_URL,
  BACKEND_HOSTS,

  // 普通请求超时（毫秒）
  TIMEOUT: 30000,
  // 文件上传超时（毫秒）
  UPLOAD_TIMEOUT: 120000,

  // 批量检测并发上限（保护本地服务）
  BATCH_CONCURRENCY: 2,
}
