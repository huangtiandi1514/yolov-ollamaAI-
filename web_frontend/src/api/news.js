import { get, post, put, del } from './request'

// 首页聚合数据
export const getHome = () => get('/api/home')
// 资讯列表
export const getNews = (params) => get('/api/news', params)
// 资讯详情
export const getNewsDetail = (id) => get(`/api/news/${id}`)
// 新增资讯（管理员）
export const createNews = (data) => post('/api/news', data)
// 更新资讯（管理员）
export const updateNews = (id, data) => put(`/api/news/${id}`, data)
// 删除资讯（管理员）
export const deleteNews = (id) => del(`/api/news/${id}`)
