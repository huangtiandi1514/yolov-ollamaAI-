import { get, post, put, del, uploadFile } from './request'

// 帖子列表
export const getPosts = (params) => get('/api/posts', params)
// 帖子详情
export const getPostDetail = (id) => get(`/api/posts/${id}`)
// 发布帖子
export const createPost = (data) => post('/api/posts', data)
// 更新帖子
export const updatePost = (id, data) => put(`/api/posts/${id}`, data)
// 删除帖子
export const deletePost = (id) => del(`/api/posts/${id}`)
// 评论列表
export const getComments = (postId, params) => get(`/api/posts/${postId}/comments`, params)
// 发表评论 / 回复
export const createComment = (postId, data) => post(`/api/posts/${postId}/comments`, data)
// 删除评论
export const deleteComment = (id) => del(`/api/comments/${id}`)
// 点赞
export const likePost = (postId) => post(`/api/posts/${postId}/like`)
// 取消点赞
export const unlikePost = (postId) => del(`/api/posts/${postId}/like`)
// 收藏
export const favoritePost = (postId) => post(`/api/posts/${postId}/favorite`)
// 取消收藏
export const unfavoritePost = (postId) => del(`/api/posts/${postId}/favorite`)
// 上传图片 / 头像
export const uploadImage = (filePath) => uploadFile('/api/upload/image', filePath)
export const uploadAvatar = (filePath) => uploadFile('/api/upload/avatar', filePath)

