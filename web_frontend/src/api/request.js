import BASE_URL, { API_BASE_URLS, setActiveBaseUrl } from '@/utils/config'

const CANDIDATE_BASE_URLS = Array.from(new Set([BASE_URL, ...API_BASE_URLS]))
let preferredBaseUrl = CANDIDATE_BASE_URLS[0] || BASE_URL

function orderedBaseUrls() {
  return [
    preferredBaseUrl,
    ...CANDIDATE_BASE_URLS.filter((url) => url !== preferredBaseUrl),
  ].filter(Boolean)
}

function candidateUrls(url) {
  if (/^https?:\/\//i.test(url)) return [{ url, base: '' }]
  return orderedBaseUrls().map((base, index) => ({
    url: base + url,
    base,
    fallback: index > 0,
  }))
}

function buildHeader(options) {
  const token = uni.getStorageSync('token')
  const header = { ...(options.header || {}) }
  if (token) header.Authorization = `Bearer ${token}`
  if (!header['Content-Type']) header['Content-Type'] = 'application/json'
  return header
}

function parseResponse(res, options) {
  const statusCode = res.statusCode
  const body = res.data || {}
  if (statusCode >= 200 && statusCode < 300 && body.code === 200) {
    return body.data
  }
  if (statusCode === 401) {
    uni.removeStorageSync('token')
    uni.removeStorageSync('userInfo')
  }
  if (options.silent !== true) {
    uni.showToast({
      title: body.message || '请求失败',
      icon: 'none',
      duration: 2000,
    })
  }
  const err = new Error(body.message || '请求失败')
  err.code = statusCode || body.code
  err.body = body
  throw err
}

function requestOnce(url, options, header, timeout) {
  return new Promise((resolve, reject) => {
    uni.request({
      url,
      method: options.method || 'GET',
      data: options.data || {},
      header: { ...header },
      timeout,
      success: resolve,
      fail: reject,
    })
  })
}

function showNetworkError(options) {
  if (options.silent !== true) {
    uni.showToast({
      title: '网络异常，已尝试所有后端地址',
      icon: 'none',
      duration: 2400,
    })
  }
}

export async function request(options = {}) {
  const url = options.url || ''
  if (!url) return Promise.reject(new Error('请求地址不能为空'))

  const header = buildHeader(options)
  let lastError = null

  for (const candidate of candidateUrls(url)) {
    let res = null
    try {
      const timeout = options.timeout || (candidate.fallback ? 6000 : 15000)
      res = await requestOnce(candidate.url, options, header, timeout)
    } catch (err) {
      lastError = err
      continue
    }

    if (!res || res.statusCode === 0) {
      lastError = new Error('网络连接失败')
      continue
    }

    if (candidate.base) {
      preferredBaseUrl = candidate.base
      setActiveBaseUrl(candidate.base)
    }
    return parseResponse(res, options)
  }

  showNetworkError(options)
  throw lastError || new Error('网络异常')
}

export const get = (url, data, opts) => request({ url, method: 'GET', data, ...opts })
export const post = (url, data, opts) => request({ url, method: 'POST', data, ...opts })
export const put = (url, data, opts) => request({ url, method: 'PUT', data, ...opts })
export const del = (url, data, opts) => request({ url, method: 'DELETE', data, ...opts })

function uploadOnce(url, filePath, header, timeout) {
  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url,
      filePath,
      name: 'file',
      header: { ...header },
      timeout,
      success: resolve,
      fail: reject,
    })
  })
}

/**
 * 文件上传封装
 * @param {string} url 上传接口，如 /api/upload/image
 * @param {string} filePath 本地文件路径
 */
export async function uploadFile(url, filePath) {
  const token = uni.getStorageSync('token')
  const header = token ? { Authorization: `Bearer ${token}` } : {}
  let lastError = null

  for (const candidate of candidateUrls(url)) {
    let res = null
    try {
      const timeout = candidate.fallback ? 8000 : 20000
      res = await uploadOnce(candidate.url, filePath, header, timeout)
    } catch (err) {
      lastError = err
      continue
    }

    if (!res || res.statusCode === 0) {
      lastError = new Error('上传连接失败')
      continue
    }

    if (candidate.base) {
      preferredBaseUrl = candidate.base
      setActiveBaseUrl(candidate.base)
    }

    let body = null
    try {
      body = JSON.parse(res.data)
    } catch (err) {
      uni.showToast({ title: '上传失败', icon: 'none' })
      throw err
    }

    if (body.code === 200) {
      return body.data
    }

    uni.showToast({ title: body.message || '上传失败', icon: 'none' })
    const err = new Error(body.message || '上传失败')
    err.code = res.statusCode || body.code
    err.body = body
    throw err
  }

  if (lastError) {
    uni.showToast({ title: '上传失败，请检查网络', icon: 'none' })
  }
  throw lastError || new Error('上传失败')
}

export default request
