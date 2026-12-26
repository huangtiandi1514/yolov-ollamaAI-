// 真机调试时填写自己的服务器地址。H5 默认使用当前主机。
let BACKEND_HOSTS = ['http://127.0.0.1:5001']
// #ifdef H5
if (typeof window !== 'undefined' && window.location.hostname) {
  BACKEND_HOSTS = ['http://' + window.location.hostname + ':5001']
}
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
