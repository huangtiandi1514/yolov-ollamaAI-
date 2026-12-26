<template>
  <view
    class="music-float"
    :class="{ playing: appStore.musicPlaying }"
    @click="toggleMusic"
  >
    <text class="music-icon">{{ appStore.musicPlaying ? '♪' : '♪' }}</text>
    <view v-if="appStore.musicPlaying" class="music-wave">
      <view class="wave-bar" v-for="i in 3" :key="i" :style="{ animationDelay: i * 0.2 + 's' }"></view>
    </view>
  </view>
</template>

<script setup>
import { appStore } from '@/stores/app.js'
import { toast } from '@/utils/feedback.js'

const toggleMusic = () => {
  const bgm = appStore.bgm
  if (!bgm) {
    toast('音频未初始化')
    return
  }
  if (appStore.musicPlaying) {
    bgm.pause()
    appStore.musicPlaying = false
    toast('背景音乐已暂停')
  } else {
    bgm.play()
    appStore.musicPlaying = true
    toast('背景音乐已开启')
  }
}
</script>

<style lang="scss" scoped>
.music-float {
  position: fixed;
  top: calc(var(--status-bar-height, 20px) + 140rpx);
  right: 28rpx;
  width: 84rpx;
  height: 84rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 8rpx 24rpx rgba(55, 71, 42, 0.18);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  transition: transform 0.2s ease;
}
.music-float:active {
  transform: scale(0.9);
}
.music-icon {
  font-size: 40rpx;
  color: $brand;
}
.music-wave {
  position: absolute;
  right: -6rpx;
  top: -6rpx;
  display: flex;
  align-items: flex-end;
  gap: 3rpx;
  padding: 6rpx;
  background: rgba(108, 132, 80, 0.12);
  border-radius: 12rpx;
}
.wave-bar {
  width: 4rpx;
  height: 12rpx;
  border-radius: 2rpx;
  background: $brand;
  animation: wave 1s ease-in-out infinite;
}
@keyframes wave {
  0%, 100% { height: 8rpx; opacity: 0.6; }
  50% { height: 16rpx; opacity: 1; }
}
</style>
