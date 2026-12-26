<template>
  <view class="risk-badge" :style="{ color: level.color, background: level.bg }">
    <text class="dot" :style="{ background: level.color }"></text>
    <text>{{ level.label }}</text>
  </view>
</template>

<script setup>
import { computed } from 'vue'
import { RISK_LEVELS } from '@/constants/disease.js'

const props = defineProps({
  level: { type: String, default: '正常' },
})

const level = computed(() => RISK_LEVELS[props.level] || RISK_LEVELS['正常'])
</script>

<style lang="scss" scoped>
.risk-badge {
  display: inline-flex;
  align-items: center;
  gap: 10rpx;
  padding: 6rpx 20rpx;
  border-radius: $radius-full;
  font-size: $font-sm;
  font-weight: 600;
}
.dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
}
</style>
