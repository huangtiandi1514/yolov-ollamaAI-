<template>
  <view class="empty">
    <text class="empty-icon">{{ icon }}</text>
    <text class="empty-text">{{ text }}</text>
    <text v-if="desc" class="empty-desc">{{ desc }}</text>
    <button v-if="buttonText" class="btn btn-primary empty-btn" @click="$emit('action')">
      {{ buttonText }}
    </button>
  </view>
</template>

<script setup>
defineProps({
  icon: { type: String, default: '📭' },
  text: { type: String, default: '暂无数据' },
  desc: { type: String, default: '' },
  buttonText: { type: String, default: '' },
})
defineEmits(['action'])
</script>

<style lang="scss" scoped>
.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 120rpx 48rpx;
}
.empty-icon {
  font-size: 110rpx;
  margin-bottom: 28rpx;
  opacity: 0.75;
}
.empty-text {
  font-size: $font-md;
  color: $text-secondary;
  margin-bottom: 12rpx;
  font-weight: 500;
}
.empty-desc {
  font-size: $font-sm;
  color: $text-muted;
  text-align: center;
  line-height: 1.7;
  margin-bottom: 32rpx;
}
.empty-btn {
  height: 76rpx;
  padding: 0 56rpx;
  font-size: $font-base;
}
</style>
