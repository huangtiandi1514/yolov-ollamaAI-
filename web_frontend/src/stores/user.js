import { defineStore } from 'pinia'
import { login as apiLogin, register as apiRegister } from '@/api/auth'
import { getProfile as apiGetProfile } from '@/api/user'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: uni.getStorageSync('token') || '',
    userInfo: uni.getStorageSync('userInfo') || null,
  }),
  getters: {
    isLogin: (state) => !!state.token,
    isAdmin: (state) => !!(state.userInfo && state.userInfo.role === 'admin'),
  },
  actions: {
    setLogin(data) {
      this.token = data.token
      this.userInfo = data.user
      uni.setStorageSync('token', data.token)
      uni.setStorageSync('userInfo', data.user)
    },
    async login(payload) {
      const data = await apiLogin(payload)
      this.setLogin(data)
      return data
    },
    async register(payload) {
      const data = await apiRegister(payload)
      this.setLogin(data)
      return data
    },
    async fetchProfile() {
      if (!this.token) return null
      const data = await apiGetProfile()
      this.userInfo = data
      uni.setStorageSync('userInfo', data)
      return data
    },
    logout() {
      this.token = ''
      this.userInfo = null
      uni.removeStorageSync('token')
      uni.removeStorageSync('userInfo')
    },
  },
})
