<script>
import { appStore } from '@/stores/app.js'

export default {
  onLaunch() {
    console.log('玉米病害智能诊断系统启动')
    const musicUrl = ''
    if (!musicUrl) return
    try {
      const bgm = uni.createInnerAudioContext()
      bgm.src = musicUrl
      bgm.loop = true
      bgm.volume = 0.4
      bgm.onError((err) => {
        console.error('背景音乐加载失败：', err)
        appStore.musicPlaying = false
      })
      appStore.bgm = bgm
      if (appStore.musicPlaying) bgm.play()
    } catch (e) {
      console.error('背景音乐初始化失败：', e)
    }
  },
  onShow() {
    const { bgm, musicPlaying } = appStore
    if (bgm && musicPlaying) bgm.play()
  },
  onHide() {
    const bgm = appStore.bgm
    if (bgm) bgm.pause()
  },
  onUnload() {
    const bgm = appStore.bgm
    if (bgm) {
      bgm.stop()
      bgm.destroy()
      appStore.bgm = null
    }
  },
}
</script>

<style lang="scss">
/* 全局通用样式 */
@import '@/styles/common.scss';
</style>
