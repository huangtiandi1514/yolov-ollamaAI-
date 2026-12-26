/**
 * 统一请求层（自包含实现 + 多后端地址自动切换）
 *  - 自动拼接 BASE_URL、设置超时
 *  - 统一业务码校验（code === 200）
 *  - 多候选地址：连不上自动尝试下一个，成功后记住最快可用的地址
 *  - 统一错误信息归一化，页面只需 catch 即可拿到 { code, msg }
 *  - 全局 loading 计数，避免并发请求时 loading 提前关闭
 */
import config from '@/config/index.js'

/* ---------- 轻提示 / 加载态（本文件内实现，避免 H5 构建缓存导致的导入失效） ---------- */
let loadingCount = 0

function _toast(title, icon = 'none') {
  uni.showToast({ title, icon, duration: 2000 })
}

function _showLoading(title = '加载中...') {
  loadingCount += 1
  uni.showLoading({ title, mask: true })
}

function _hideLoading() {
  loadingCount = Math.max(0, loadingCount - 1)
  if (loadingCount === 0) {
    uni.hideLoading()
  }
}

// 对外导出（供页面 / API 模块使用）
export const toast = _toast
export const showLoading = _showLoading
export const hideLoading = _hideLoading

/* ---------- 多后端地址候选（自动切换） ---------- */
const hosts = [...new Set((Array.isArray(config.BACKEND_HOSTS) && config.BACKEND_HOSTS.length
  ? config.BACKEND_HOSTS
  : [config.BASE_URL]
).filter(Boolean))]
let preferredHost = hosts[0] || ''

// 当前请求固定使用自己的候选快照；并发请求不会互相重排地址列表。
function getHostCandidates() {
  return preferredHost
    ? [preferredHost, ...hosts.filter((host) => host !== preferredHost)]
    : hosts.slice()
}

function rememberHost(host) {
  preferredHost = host
}

const HTTP_ERROR_MAP = {
  400: '请求参数错误',
  401: '未授权，请重新登录',
  403: '没有访问权限',
  404: '请求的资源不存在',
  413: '上传文件过大',
  500: '服务器开小差了，请稍后重试',
  503: '服务暂不可用，请稍后重试',
}

const handleHttpError = (statusCode) => HTTP_ERROR_MAP[statusCode] || '请求失败'
const buildError = (code, msg) => ({ code, msg })

/**
 * 通用请求（多地址自动切换）
 * @param {Object} options
 * @param {string} options.url 接口路径（不含 BASE_URL）
 * @param {string} [options.method='GET']
 * @param {Object} [options.data]
 * @param {Object} [options.header]
 * @param {boolean} [options.showLoading=true] 是否显示全局 loading
 * @param {string} [options.loadingText='加载中...']
 * @param {number} [options.timeout]
 * @returns {Promise<any>} 成功返回 data 字段
 */
export function request(options) {
  const {
    url,
    method = 'GET',
    data = {},
    header = {},
    showLoading = true,
    loadingText = '加载中...',
    timeout = config.TIMEOUT,
  } = options
  const candidates = getHostCandidates()

  if (showLoading) _showLoading(loadingText)

  const doOnce = (base, resolve, reject) => {
    uni.request({
      url: base + url,
      method,
      data,
      header: { 'Content-Type': 'application/json', ...header },
      timeout,
      success: (res) => {
        const body = res.data
        if (res.statusCode >= 200 && res.statusCode < 300 && body && body.code === 200) {
          resolve(body.data)
          return
        }
        const msg = (body && body.msg) || handleHttpError(res.statusCode)
        _toast(msg)
        reject(buildError((body && body.code) || res.statusCode, msg))
      },
      fail: () => {
        reject({ __networkFail: true })
      },
    })
  }

  return new Promise((resolve, reject) => {
    const attempt = (idx) => {
      if (idx >= candidates.length) {
        if (showLoading) _hideLoading()
        _toast('网络连接失败，请检查网络或服务端是否启动')
        reject(buildError(-1, '网络连接失败，请检查网络或服务端是否启动'))
        return
      }
      doOnce(
        candidates[idx],
        (data) => {
          rememberHost(candidates[idx])
          if (showLoading) _hideLoading()
          resolve(data)
        },
        (err) => {
          if (err && err.__networkFail) {
            attempt(idx + 1)
          } else {
            if (showLoading) _hideLoading()
            reject(err)
          }
        }
      )
    }
    attempt(0)
  })
}

/**
 * 文件上传（多地址自动切换）
 * @param {Object} options
 * @param {string} options.url 接口路径
 * @param {string} options.filePath 本地文件路径
 * @param {string} [options.name='file'] 文件字段名
 * @param {Object} [options.formData]
 * @param {boolean} [options.showLoading=true]
 * @param {string} [options.loadingText='上传中...']
 * @returns {Promise<any>}
 */
export function uploadFile(options) {
  const {
    url,
    filePath,
    name = 'file',
    formData = {},
    showLoading = true,
    loadingText = '上传中...',
  } = options
  const candidates = getHostCandidates()

  if (showLoading) _showLoading(loadingText)

  const doOnce = (base, resolve, reject) => {
    uni.uploadFile({
      url: base + url,
      filePath,
      name,
      formData,
      timeout: config.UPLOAD_TIMEOUT,
      success: (res) => {
        try {
          const body = JSON.parse(res.data)
          if (res.statusCode >= 200 && res.statusCode < 300 && body && body.code === 200) {
            resolve(body.data)
            return
          }
          const msg = (body && body.msg) || handleHttpError(res.statusCode)
          _toast(msg)
          reject(buildError((body && body.code) || res.statusCode, msg))
        } catch (e) {
          _toast('服务端响应格式异常')
          reject(buildError(-1, '服务端响应格式异常'))
        }
      },
      fail: () => {
        reject({ __networkFail: true })
      },
    })
  }

  return new Promise((resolve, reject) => {
    const attempt = (idx) => {
      if (idx >= candidates.length) {
        if (showLoading) _hideLoading()
        _toast('网络连接失败，请检查网络或服务端是否启动')
        reject(buildError(-1, '网络连接失败，请检查网络或服务端是否启动'))
        return
      }
      doOnce(
        candidates[idx],
        (data) => {
          rememberHost(candidates[idx])
          if (showLoading) _hideLoading()
          resolve(data)
        },
        (err) => {
          if (err && err.__networkFail) {
            attempt(idx + 1)
          } else {
            if (showLoading) _hideLoading()
            reject(err)
          }
        }
      )
    }
    attempt(0)
  })
}

export default { request, uploadFile, toast, showLoading, hideLoading }
