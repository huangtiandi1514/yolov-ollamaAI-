/**
 * 全局应用状态（轻量响应式单例，零依赖）
 * 使用方式：import { appStore } from '@/stores/app.js'
 */
import { reactive } from 'vue'

export const appStore = reactive({
  // 背景音乐
  bgm: null,
  musicPlaying: true,

  // 系统信息（由"我的"页面拉取后缓存）
  health: null,

  // 最近一次检测结果（用于分享报告）
  lastResult: null,
})
