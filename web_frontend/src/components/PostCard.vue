<template>
  <view class="post-card" @click="goDetail">
    <view class="head">
      <image class="avatar" :src="avatarUrl" mode="aspectFill" @error="onAvatarError" />
      <view class="user-info">
        <text class="nickname">{{ item.user ? item.user.nickname : '匿名用户' }}</text>
        <text class="time">{{ time }}</text>
      </view>
      <text class="tag">{{ item.category }}</text>
    </view>

    <view class="body">
      <view class="title">{{ item.title }}</view>
      <view class="content">{{ item.content }}</view>
      <view class="images" v-if="item.images && item.images.length">
        <image
          v-for="(img, idx) in item.images"
          :key="idx"
          class="post-img"
          :class="{ single: item.images.length === 1 }"
          :src="resolveUrl(img)"
          mode="aspectFill"
        />
      </view>
    </view>

    <view class="foot">
      <text class="stat">👁 {{ item.view_count || 0 }}</text>
      <text class="stat">👍 {{ item.like_count || 0 }}</text>
      <text class="stat">💬 {{ item.comment_count || 0 }}</text>
    </view>
  </view>
</template>

<script>
import { relativeTime, resolveUrl } from '@/utils/format'

export default {
  name: 'PostCard',
  props: {
    item: { type: Object, default: () => ({}) },
  },
  computed: {
    avatarUrl() {
      const avatar = this.item.user ? this.item.user.avatar : ''
      return resolveUrl(avatar) || '/static/default-avatar.png'
    },
    time() {
      return relativeTime(this.item.created_at)
    },
  },
  methods: {
    resolveUrl,
    onAvatarError(e) {
      e.target.src = '/static/default-avatar.png'
    },
    goDetail() {
      uni.navigateTo({ url: '/pages/community/detail?id=' + this.item.id })
    },
  },
}
</script>

<style lang="scss" scoped>
.post-card {
  background: #ffffff;
  border-radius: 24rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 4rpx 24rpx rgba(18, 59, 31, 0.06);

  .head {
    display: flex;
    align-items: center;

    .avatar {
      width: 76rpx;
      height: 76rpx;
      border-radius: 50%;
      background: #dcfce7;
      border: 3rpx solid #bbf7d0;
      flex-shrink: 0;
    }

    .user-info {
      flex: 1;
      margin-left: 16rpx;
      display: flex;
      flex-direction: column;
      min-width: 0;

      .nickname {
        font-size: 28rpx;
        font-weight: 700;
        color: #24332a;
      }

      .time {
        font-size: 22rpx;
        color: #9aa5a0;
      }
    }
  }

  .body {
    margin-top: 16rpx;

    .title {
      font-size: 32rpx;
      font-weight: 800;
      color: #123b1f;
      line-height: 1.4;
    }

    .content {
      margin-top: 10rpx;
      font-size: 28rpx;
      color: #405044;
      line-height: 1.6;
      display: -webkit-box;
      -webkit-box-orient: vertical;
      -webkit-line-clamp: 3;
      overflow: hidden;
      white-space: pre-wrap;
    }

    .images {
      margin-top: 16rpx;
      display: flex;
      flex-wrap: wrap;

      .post-img {
        width: 200rpx;
        height: 200rpx;
        border-radius: 16rpx;
        margin: 0 12rpx 12rpx 0;
        background: #dcfce7;
        box-shadow: 0 4rpx 10rpx rgba(18, 59, 31, 0.08);

        &.single {
          width: 100%;
          height: 320rpx;
        }
      }
    }
  }

  .foot {
    margin-top: 16rpx;
    padding-top: 16rpx;
    border-top: 1rpx solid #eef1ee;
    display: flex;
    justify-content: flex-start;

    .stat {
      font-size: 24rpx;
      color: #8a958e;
      margin-right: 40rpx;
    }
  }
}
</style>
