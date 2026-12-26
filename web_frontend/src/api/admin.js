import { get, post, put, del } from './request'

// 管理员：数据统计
export const getDashboard = () => get('/api/admin/dashboard')
// 管理员：用户列表
export const getAdminUsers = (params) => get('/api/admin/users', params)
// 管理员：更新用户
export const updateAdminUser = (id, data) => put(`/api/admin/users/${id}`, data)
// 管理员：删除用户
export const deleteAdminUser = (id) => del(`/api/admin/users/${id}`)
// 管理员：帖子列表
export const getAdminPosts = (params) => get('/api/admin/posts', params)
// 管理员：评论列表
export const getAdminComments = (params) => get('/api/admin/comments', params)

// 管理员：每日内容生成状态
export const getDailyContentStatus = () => get('/api/admin/daily-content')
// 管理员：手动生成一批社区内容
export const generateDailyContent = (count) => post('/api/admin/daily-content', { count })
