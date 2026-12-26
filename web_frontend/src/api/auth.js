import { post } from './request'

// 登录
export const login = (data) => post('/api/auth/login', data)
// 注册（注册成功后自动登录）
export const register = (data) => post('/api/auth/register', data)
