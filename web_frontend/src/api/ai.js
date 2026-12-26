import { get, post, del, uploadFile } from './request'

// 上传图片并执行 AI 病害检测
export const aiDetect = (filePath) => uploadFile('/api/ai/detect', filePath)
// 我的检测历史
export const getAiRecords = (params) => get('/api/ai/records', params)
// 检测记录详情
export const getAiRecord = (id) => get(`/api/ai/records/${id}`)
// 删除检测记录
export const deleteAiRecord = (id) => del(`/api/ai/records/${id}`)

// 收藏 / 取消收藏检测记录
export const toggleFavoriteAiRecord = (id) => post(`/api/ai/records/${id}/favorite`)
