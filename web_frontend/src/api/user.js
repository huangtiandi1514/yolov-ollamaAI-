import { get, post, put, del } from './request'

// 获取当前用户资料
export const getProfile = () => get('/api/user/profile')
// 更新资料
export const updateProfile = (data) => put('/api/user/profile', data)
// 我的帖子
export const getMyPosts = (params) => get('/api/user/posts', params)
// 我的收藏
export const getMyFavorites = (params) => get('/api/user/favorites', params)
// 浏览历史
export const getMyHistory = (params) => get('/api/user/history', params)
// 新增浏览历史
export const addHistory = (data) => post('/api/user/history', data)
// 删除浏览历史
export const deleteHistory = (id) => del(`/api/user/history/${id}`)
