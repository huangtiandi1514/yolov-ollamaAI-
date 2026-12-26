<template>
  <view class="state-box">
    <view class="state-icon" v-if="type === 'loading'">⏳</view>
    <view class="state-icon" v-else-if="type === 'empty'">🌱</view>
    <view class="state-icon" v-else>⚠️</view>
    <text class="state-text">{{ text || defaultText }}</text>
    <view v-if="type === 'error' && retry" class="retry-btn" @click="onRetry">点击重试</view>
  </view>
</template>

<script>
export default {
  name: 'StateBox',
  props: {
    type: { type: String, default: 'loading' },
    text: { type: String, default: '' },
    retry: { type: Boolean, default: false },
  },
  computed: {
    defaultText() {
      if (this.type === 'loading') return '加载中...'
      if (this.type === 'empty') return '暂无数据'
      return '加载失败，请重试'
    },
  },
  methods: {
    onRetry() {
      this.$emit('retry')
    },
  },
}
</script>

<style lang="scss" scoped>
.state-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100rpx 40rpx;
  color: #9aa89c;

  .state-icon {
    font-size: 64rpx;
    margin-bottom: 20rpx;
  }

  .state-text {
    font-size: 28rpx;
  }

  .retry-btn {
    margin-top: 24rpx;
    padding: 12rpx 48rpx;
    border: 2rpx solid #16a34a;
    color: #16a34a;
    border-radius: 40rpx;
    font-size: 26rpx;
  }
}
</style>
