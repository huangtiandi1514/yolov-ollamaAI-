<template>
  <view class="news-card" @click="goDetail">
    <image
      v-if="item.cover"
      class="cover"
      :src="coverUrl"
      mode="aspectFill"
      @error="onCoverError"
    />
    <view v-else class="cover cover-placeholder">
      <text class="placeholder-text">🌾 智慧农业</text>
    </view>
    <view class="info">
      <view class="title-row">
        <text class="tag">{{ item.category }}</text>
        <view class="title">{{ item.title }}</view>
      </view>
      <view class="summary" v-if="item.summary">{{ item.summary }}</view>
      <view class="meta">
        <text class="meta-text">🕐 {{ time }}</text>
        <text class="meta-text">👁 {{ item.view_count || 0 }}</text>
      </view>
    </view>
  </view>
</template>

<script>
import { formatTime, resolveUrl } from '@/utils/format'

export default {
  name: 'NewsCard',
  props: {
    item: { type: Object, default: () => ({}) },
  },
  computed: {
    coverUrl() {
      return resolveUrl(this.item.cover)
    },
    time() {
      return formatTime(this.item.published_at || this.item.created_at)
    },
  },
  methods: {
    onCoverError(e) {
      e.target.style.display = 'none'
    },
    goDetail() {
      uni.navigateTo({ url: '/pages/news/detail?id=' + this.item.id })
    },
  },
}
</script>

<style lang="scss" scoped>
.news-card {
  display: flex;
  background: #ffffff;
  border-radius: 24rpx;
  padding: 20rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 4rpx 24rpx rgba(18, 59, 31, 0.06);
  overflow: hidden;

  .cover {
    width: 208rpx;
    height: 150rpx;
    border-radius: 18rpx;
    flex-shrink: 0;
    background: #dcfce7;
    box-shadow: 0 4rpx 12rpx rgba(18, 59, 31, 0.08);
  }

  .cover-placeholder {
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #bbf7d0, #86efac);

    .placeholder-text {
      color: #fff;
      font-size: 24rpx;
      font-weight: 700;
    }
  }

  .info {
    flex: 1;
    margin-left: 20rpx;
    display: flex;
    flex-direction: column;
    min-width: 0;

    .title-row {
      .title {
        margin-top: 10rpx;
        font-size: 30rpx;
        font-weight: 700;
        color: #123b1f;
        line-height: 1.45;
        display: -webkit-box;
        -webkit-box-orient: vertical;
        -webkit-line-clamp: 2;
        overflow: hidden;
      }
    }

    .summary {
      font-size: 24rpx;
      color: #6f8175;
      margin-top: 8rpx;
      display: -webkit-box;
      -webkit-box-orient: vertical;
      -webkit-line-clamp: 2;
      overflow: hidden;
    }

    .meta {
      margin-top: auto;
      padding-top: 12rpx;
      display: flex;
      align-items: center;
      font-size: 22rpx;
      color: #9aa5a0;

      .meta-text {
        margin-right: 20rpx;
      }
    }
  }
}
</style>
