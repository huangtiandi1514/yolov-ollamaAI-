<template>
  <view class="splash-container">
    <video
      id="splashVideo"
      class="splash-video"
      :src="videoSrc"
      :controls="false"
      :show-center-play-btn="false"
      :show-fullscreen-btn="false"
      :show-play-btn="false"
      :muted="true"
      :loop="false"
      :autoplay="true"
      :enable-progress-gesture="false"
      object-fit="cover"
      @ended="goHome"
      @error="onVideoError"
    ></video>

    <!-- 品牌遮罩 -->
    <view class="splash-mask">
      <view class="brand-box">
        <image class="brand-logo" src="/static/logo.png" mode="aspectFit" />
        <text class="brand-name">玉米病害智能诊断</text>
        <text class="brand-slogan">AI 识别 · 精准防治 · 守护丰收</text>
      </view>
    </view>

    <!-- 跳过按钮 -->
    <cover-view class="skip-btn" @click="goHome">
      <cover-view>跳过 {{ countDown }}s</cover-view>
    </cover-view>

    <!-- 底部加载条 -->
    <view class="loading-track">
      <view class="loading-bar" :style="{ width: progress + '%' }"></view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const videoSrc = '/static/video/corns.mp4'
const countDown = ref(5)
const progress = ref(0)
let timer = null
let progressTimer = null
let videoContext = null
let ended = false

const goHome = () => {
  if (ended) return
  ended = true
  clearInterval(timer)
  clearInterval(progressTimer)
  uni.reLaunch({ url: '/pages/dashboard/dashboard' })
}

const onVideoError = () => {
  clearInterval(timer)
  uni.showToast({ title: '视频加载失败', icon: 'none' })
  setTimeout(goHome, 800)
}

onMounted(() => {
  videoContext = uni.createVideoContext('splashVideo')
  videoContext.play()
  timer = setInterval(() => {
    countDown.value -= 1
    if (countDown.value <= 0) goHome()
  }, 1000)
  progressTimer = setInterval(() => {
    progress.value = Math.min(100, progress.value + 100 / 5)
  }, 1000)
})

onUnmounted(() => {
  clearInterval(timer)
  clearInterval(progressTimer)
})
</script>

<style lang="scss" scoped>
.splash-container {
  width: 100vw;
  height: 100vh;
  position: relative;
  overflow: hidden;
  background-color: #0c2318;
}

.splash-video {
  width: 100%;
  height: 100%;
  display: block;
}

.splash-mask {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  padding-bottom: 18vh;
  background: linear-gradient(180deg, rgba(12, 35, 24, 0.15) 0%, rgba(12, 35, 24, 0.55) 70%, rgba(12, 35, 24, 0.85) 100%);
}

.brand-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  animation: fadeUp 0.9s ease both;
}
.brand-logo {
  width: 132rpx;
  height: 132rpx;
  border-radius: 32rpx;
  margin-bottom: 28rpx;
  background: rgba(255, 255, 255, 0.95);
  padding: 12rpx;
  box-shadow: 0 12rpx 40rpx rgba(0, 0, 0, 0.35);
}
.brand-name {
  font-size: 52rpx;
  font-weight: 800;
  color: #ffffff;
  letter-spacing: 4rpx;
  text-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.3);
}
.brand-slogan {
  margin-top: 16rpx;
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.85);
  letter-spacing: 6rpx;
}

.skip-btn {
  position: absolute;
  top: calc(var(--status-bar-height, 20px) + 24rpx);
  right: 40rpx;
  padding: 14rpx 32rpx;
  background-color: rgba(255, 255, 255, 0.25);
  color: #fff;
  font-size: 26rpx;
  border-radius: 40rpx;
  z-index: 999;
  min-height: 60rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(10px);
  border: 2rpx solid rgba(255, 255, 255, 0.35);
}

.loading-track {
  position: absolute;
  left: 80rpx;
  right: 80rpx;
  bottom: calc(var(--window-bottom, 0px) + 60rpx);
  height: 8rpx;
  border-radius: 4rpx;
  background: rgba(255, 255, 255, 0.25);
  overflow: hidden;
}
.loading-bar {
  height: 100%;
  border-radius: 4rpx;
  background: linear-gradient(90deg, #8FA873, #9A9A45);
  transition: width 0.3s ease;
}

@keyframes fadeUp {
  from { opacity: 0; transform: translateY(40rpx); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
