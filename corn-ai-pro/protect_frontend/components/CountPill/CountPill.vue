<template>
  <view class="count-pill">
    <text class="pill-name">{{ name }}</text>
    <text class="pill-count">{{ count }} 处</text>
  </view>
</template>

<script setup>
defineProps({
  name: { type: String, default: '' },
  count: { type: Number, default: 0 },
})
</script>

<style lang="scss" scoped>
.count-pill {
  display: inline-flex;
  align-items: center;
  gap: 12rpx;
  padding: 10rpx 22rpx;
  background: $brand-soft;
  border-radius: $radius-full;
  border: 2rpx solid rgba(108, 132, 80, 0.12);
}
.pill-name {
  font-size: $font-sm;
  color: $brand-dark;
  font-weight: 600;
}
.pill-count {
  font-size: $font-sm;
  color: $brand;
  font-weight: 700;
}
</style>
