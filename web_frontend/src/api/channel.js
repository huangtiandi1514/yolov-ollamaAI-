import { del, get, post, put } from './request'

export const searchUsers = (params) => get('/api/channel/users', params)
export const getFriendRequests = () => get('/api/channel/friend-requests')
export const sendFriendRequest = (userId) => post('/api/channel/friend-requests', { user_id: userId })
export const acceptFriendRequest = (requestId) => put(`/api/channel/friend-requests/${requestId}/accept`)
export const rejectFriendRequest = (requestId) => put(`/api/channel/friend-requests/${requestId}/reject`)
export const getFriends = () => get('/api/channel/friends')
export const removeFriend = (friendId) => del(`/api/channel/friends/${friendId}`)
export const getConversations = () => get('/api/channel/conversations')
export const getMessages = (friendId) => get(`/api/channel/conversations/${friendId}/messages`)
export const sendMessage = (friendId, content) => post(`/api/channel/conversations/${friendId}/messages`, { content })
export const clearConversation = (friendId) => del(`/api/channel/conversations/${friendId}`)
export const getSuggestions = (params) => get('/api/channel/suggestions', params)
