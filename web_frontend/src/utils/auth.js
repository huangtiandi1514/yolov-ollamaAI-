// 简单的权限判断工具
export function isAdmin() {
  const userInfo = uni.getStorageSync('userInfo')
  return !!(userInfo && userInfo.role === 'admin')
}

export function isLogin() {
  return !!uni.getStorageSync('token')
}
