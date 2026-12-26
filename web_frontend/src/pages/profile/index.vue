<template>
  <view class="profile-page">
    <!-- 用户卡片 -->
    <view class="user-card">
      <template v-if="userStore.isLogin && userInfo">
        <image class="avatar" :src="avatarUrl" mode="aspectFill" @error="onAvatarError" />
        <view class="user-meta">
          <view class="nickname-row">
            <text class="nickname">{{ userInfo.nickname || userInfo.username }}</text>
            <text v-if="userStore.isAdmin" class="admin-badge">管理员</text>
          </view>
          <text class="username">@{{ userInfo.username }}</text>
          <text class="bio">{{ userInfo.bio || '这个人很懒，什么都没写' }}</text>
        </view>
      </template>
      <template v-else>
        <image class="avatar" src="/static/default-avatar.png" mode="aspectFill" />
        <view class="user-meta">
          <view class="nickname">未登录</view>
          <view class="login-btns">
            <view class="login-btn primary" @click="goLogin">登录</view>
            <view class="login-btn outline" @click="goRegister">注册</view>
          </view>
        </view>
      </template>
    </view>

    <!-- 统计 -->
    <view class="stat-row" v-if="userStore.isLogin">
      <view class="stat-cell" @click="goMyPosts">
        <text class="stat-num">{{ myPostTotal }}</text>
        <text class="stat-label">我的帖子</text>
      </view>
      <view class="stat-cell" @click="goFavorites">
        <text class="stat-num">{{ favoriteTotal }}</text>
        <text class="stat-label">我的收藏</text>
      </view>
      <view class="stat-cell" @click="goHistory">
        <text class="stat-num">{{ historyTotal }}</text>
        <text class="stat-label">浏览历史</text>
      </view>
    </view>

    <!-- 功能菜单 -->
    <view class="menu card">
      <view class="menu-item" @click="goMyPosts">
        <text class="menu-icon">📝</text>
        <text class="menu-text">我的帖子</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goFavorites">
        <text class="menu-icon">⭐</text>
        <text class="menu-text">我的收藏</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goHistory">
        <text class="menu-icon">🕐</text>
        <text class="menu-text">浏览历史</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goCommunityPage">
        <text class="menu-icon">👥</text>
        <text class="menu-text">农友社区</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goMonitor">
        <text class="menu-icon">📡</text>
        <text class="menu-text">农田监测</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goDetect">
        <text class="menu-icon">🤖</text>
        <text class="menu-text">AI 病害检测</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goEdit">
        <text class="menu-icon">👤</text>
        <text class="menu-text">个人资料</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" v-if="userStore.isAdmin" @click="goAdmin">
        <text class="menu-icon">🛠️</text>
        <text class="menu-text">管理中心</text>
        <text class="menu-arrow">›</text>
      </view>
    </view>

    <view v-if="userStore.isLogin" class="logout-wrap">
      <button class="logout-btn" @click="logout">退出登录</button>
    </view>
  </view>
</template>

<script>
import { useUserStore } from '@/stores/user'
import { getMyFavorites, getMyHistory, getMyPosts } from '@/api/user'
import { resolveUrl } from '@/utils/format'

export default {
  data() {
    return {
      myPostTotal: 0,
      favoriteTotal: 0,
      historyTotal: 0,
    }
  },
  computed: {
    userStore() {
      return useUserStore()
    },
    userInfo() {
      return this.userStore.userInfo
    },
    avatarUrl() {
      return resolveUrl(this.userInfo && this.userInfo.avatar) || '/static/default-avatar.png'
    },
  },
  onShow() {
    this.userStore.fetchProfile().catch(() => {})
    if (this.userStore.isLogin) this.loadCounts()
  },
  onPullDownRefresh() {
    this.userStore.fetchProfile().catch(() => {})
    if (this.userStore.isLogin) this.loadCounts()
    uni.stopPullDownRefresh()
  },
  methods: {
    onAvatarError(e) {
      e.target.src = '/static/default-avatar.png'
    },
    async loadCounts() {
      try {
        const [posts, favs, hists] = await Promise.all([
          getMyPosts({ page: 1, page_size: 1 }),
          getMyFavorites({ page: 1, page_size: 1 }),
          getMyHistory({ page: 1, page_size: 1 }),
        ])
        this.myPostTotal = posts.total || 0
        this.favoriteTotal = favs.total || 0
        this.historyTotal = hists.total || 0
      } catch (e) {}
    },
    goLogin() {
      uni.navigateTo({ url: '/pages/login/login' })
    },
    goRegister() {
      uni.navigateTo({ url: '/pages/register/register' })
    },
    goMyPosts() {
      if (!this.userStore.isLogin) return this.goLogin()
      uni.navigateTo({ url: '/pages/profile/favorites?mode=posts' })
    },
    goFavorites() {
      if (!this.userStore.isLogin) return this.goLogin()
      uni.navigateTo({ url: '/pages/profile/favorites' })
    },
    goHistory() {
      if (!this.userStore.isLogin) return this.goLogin()
      uni.navigateTo({ url: '/pages/profile/history' })
    },
    goEdit() {
      if (!this.userStore.isLogin) return this.goLogin()
      uni.navigateTo({ url: '/pages/profile/edit' })
    },
    goCommunityPage() {
      uni.switchTab({ url: '/pages/community/index' })
    },
    goMonitor() {
      uni.navigateTo({ url: '/pages/cameras/index' })
    },
    goDetect() {
      if (!this.userStore.isLogin) return this.goLogin()
      uni.navigateTo({ url: '/pages/detect/index' })
    },
    goAdmin() {
      uni.navigateTo({ url: '/pages-admin/index/index' })
    },
    logout() {
      uni.showModal({
        title: '提示',
        content: '确定退出登录吗？',
        success: (res) => {
          if (res.confirm) {
            this.userStore.logout()
            this.myPostTotal = 0
            this.favoriteTotal = 0
            this.historyTotal = 0
            uni.showToast({ title: '已退出登录', icon: 'none' })
          }
        },
      })
    },
  },
}
</script>

<style lang="scss" scoped>
.profile-page {
  padding-bottom: 60rpx;
}

.user-card {
  background: linear-gradient(150deg, #22c55e, #16a34a 60%, #15803d);
  padding: 60rpx 32rpx 80rpx;
  display: flex;
  align-items: center;

  .avatar {
    width: 140rpx;
    height: 140rpx;
    border-radius: 50%;
    border: 6rpx solid rgba(255, 255, 255, 0.5);
    background: #fff;
  }

  .user-meta {
    margin-left: 28rpx;
    color: #fff;
    flex: 1;
    min-width: 0;

    .nickname-row {
      display: flex;
      align-items: center;

      .nickname {
        font-size: 38rpx;
        font-weight: 700;
      }

      .admin-badge {
        margin-left: 16rpx;
        background: rgba(255, 255, 255, 0.25);
        border-radius: 8rpx;
        padding: 4rpx 14rpx;
        font-size: 22rpx;
      }
    }

    .username {
      display: block;
      margin-top: 8rpx;
      font-size: 26rpx;
      opacity: 0.9;
    }

    .bio {
      display: block;
      margin-top: 12rpx;
      font-size: 24rpx;
      opacity: 0.85;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .login-btns {
      margin-top: 20rpx;
      display: flex;

      .login-btn {
        padding: 12rpx 40rpx;
        border-radius: 40rpx;
        font-size: 26rpx;
        font-weight: 600;
        margin-right: 20rpx;

        &.primary {
          background: #fff;
          color: #16a34a;
        }

        &.outline {
          border: 2rpx solid rgba(255, 255, 255, 0.85);
          color: #fff;
        }
      }
    }
  }
}

.stat-row {
  margin: -50rpx 24rpx 0;
  background: #fff;
  border-radius: 20rpx;
  display: flex;
  padding: 28rpx 0;
  position: relative;
  z-index: 2;
  box-shadow: 0 6rpx 20rpx rgba(31, 71, 39, 0.1);

  .stat-cell {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;

    .stat-num {
      font-size: 36rpx;
      font-weight: 700;
      color: #16a34a;
    }

    .stat-label {
      margin-top: 6rpx;
      font-size: 24rpx;
      color: #6f8175;
    }
  }
}

.menu {
  margin: 24rpx;

  .menu-item {
    display: flex;
    align-items: center;
    padding: 26rpx 8rpx;
    border-bottom: 1rpx solid #f0f2ef;

    &:last-child {
      border-bottom: none;
    }

    .menu-icon {
      font-size: 36rpx;
      margin-right: 20rpx;
    }

    .menu-text {
      flex: 1;
      font-size: 30rpx;
      color: #24332a;
    }

    .menu-arrow {
      color: #b0bab2;
      font-size: 32rpx;
    }
  }
}

.logout-wrap {
  margin: 40rpx 24rpx;

  .logout-btn {
    background: #fff;
    color: #dd524d;
    border-radius: 44rpx;
    font-size: 30rpx;
    border: none;

    &::after {
      border: none;
    }
  }
}
</style>
