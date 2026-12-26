<template>
  <view class="home-page">
    <!-- ===== Hero 区域 ===== -->
    <view class="hero">
      <view class="hero-deco deco-1"></view>
      <view class="hero-deco deco-2"></view>
      <view class="hero-inner">
        <view class="hero-badge">🌾 现代农业 · 智慧服务</view>
        <view class="hero-title">智慧农业信息服务平台</view>
        <view class="hero-sub">汇聚农业资讯、种植技术与农友交流，助力现代农业发展。</view>
        <view class="hero-btns">
          <view class="hero-btn primary" @click="goNews">探索资讯</view>
          <view class="hero-btn outline" @click="goCommunity">进入社区</view>
          <view class="hero-btn outline" @click="goMonitor">📡 农田监测</view>
        </view>
      </view>

      <view class="search-box" @click="goSearch">
        <text class="search-icon">🔍</text>
        <text class="search-text">搜索农业资讯、种植技术、农产品…</text>
      </view>
    </view>

    <!-- ===== 统计卡片 ===== -->
    <view class="stats">
      <view class="stat-card" v-for="s in statList" :key="s.label" @click="s.url && go(s.url)">
        <view class="stat-icon" :style="{ background: s.bg }">{{ s.icon }}</view>
        <view class="stat-num">{{ s.value }}</view>
        <view class="stat-label">{{ s.label }}</view>
      </view>
    </view>

    <!-- AI 检测入口 -->
    <view class="ai-banner" @click="goDetect">
      <view class="ai-icon">🤖</view>
      <view class="ai-info">
        <view class="ai-title">AI 玉米病害检测</view>
        <view class="ai-sub">拍照识病 · 秒出诊断报告与防治方案</view>
      </view>
      <view class="ai-arrow">›</view>
    </view>

    <view v-if="loading" class="page-container">
      <StateBox type="loading" />
    </view>
    <view v-else-if="error" class="page-container">
      <StateBox type="error" text="加载失败，请重试" :retry="true" @retry="loadData" />
    </view>

    <template v-else>
      <!-- ===== 最新资讯 ===== -->
      <view class="section">
        <view class="section-title">
          <view class="title-left"><view class="bar"></view>最新农业资讯</view>
          <view class="more" @click="goNews">更多 ›</view>
        </view>
        <NewsCard v-for="n in newsList" :key="n.id" :item="n" />
        <view v-if="!newsList.length" class="card">
          <StateBox type="empty" text="暂无资讯" />
        </view>
      </view>

      <!-- ===== 热门帖子 ===== -->
      <view class="section">
        <view class="section-title">
          <view class="title-left"><view class="bar"></view>热门帖子</view>
          <view class="more" @click="goCommunity">更多 ›</view>
        </view>
        <PostCard v-for="p in postList" :key="p.id" :item="p" />
        <view v-if="!postList.length" class="card">
          <StateBox type="empty" text="暂无帖子" />
        </view>
      </view>

      <view class="footer-tip">— 农业信息综合服务平台 —</view>
    </template>
  </view>
</template>

<script>
import { getHome } from '@/api/news'
import NewsCard from '@/components/NewsCard.vue'
import PostCard from '@/components/PostCard.vue'
import StateBox from '@/components/StateBox.vue'

export default {
  components: { NewsCard, PostCard, StateBox },
  data() {
    return {
      loading: true,
      error: false,
      stats: {
        news_count: 0,
        user_count: 0,
        post_count: 0,
        comment_count: 0,
      },
      newsList: [],
      postList: [],
    }
  },
  computed: {
    statList() {
      return [
        { label: '农业资讯', value: this.stats.news_count || 0, icon: '📰', bg: 'linear-gradient(135deg,#dcfce7,#bbf7d0)', url: '/pages/news/index' },
        { label: '农业用户', value: this.stats.user_count || 0, icon: '👥', bg: 'linear-gradient(135deg,#e0f2fe,#bae6fd)', url: '' },
        { label: '社区帖子', value: this.stats.post_count || 0, icon: '📝', bg: 'linear-gradient(135deg,#fef3c7,#fde68a)', url: '/pages/community/index' },
        { label: '评论数量', value: this.stats.comment_count || 0, icon: '💬', bg: 'linear-gradient(135deg,#fce7f3,#fbcfe8)', url: '' },
      ]
    },
  },
  onLoad() {
    this.loadData()
  },
  onShow() {
    if (!this.loading) this.loadData(true)
  },
  onPullDownRefresh() {
    this.loadData(true)
  },
  methods: {
    async loadData(silent) {
      if (!silent) this.loading = true
      this.error = false
      try {
        const data = await getHome()
        this.stats = data.stats || {}
        this.newsList = data.latest_news || []
        this.postList = data.hot_posts || []
      } catch (e) {
        this.error = true
      } finally {
        this.loading = false
        uni.stopPullDownRefresh()
      }
    },
    go(url) {
      // tabBar 页面用 switchTab，普通页面用 navigateTo
      const TAB_PAGES = ['/pages/index/index', '/pages/news/index', '/pages/community/index', '/pages/channel/index', '/pages/profile/index']
      if (TAB_PAGES.indexOf(url) >= 0) {
        uni.switchTab({ url })
      } else {
        uni.navigateTo({ url })
      }
    },
    goNews() {
      uni.switchTab({ url: '/pages/news/index' })
    },
    goCommunity() {
      uni.switchTab({ url: '/pages/community/index' })
    },
    goMonitor() {
      // 农田监测不在底部导航，从首页直接进入
      uni.navigateTo({ url: '/pages/cameras/index' })
    },
    goSearch() {
      uni.switchTab({ url: '/pages/news/index' })
    },
    goDetect() {
      // 检测不在底部导航，从首页横幅直接进入
      uni.navigateTo({ url: '/pages/detect/index' })
    },
  },
}
</script>

<style lang="scss" scoped>
.home-page {
  min-height: 100vh;
  padding-bottom: 40rpx;
}

/* ===== Hero ===== */
.hero {
  position: relative;
  overflow: hidden;
  background: linear-gradient(165deg, #e9f8ee 0%, #d4f0dc 45%, #bbebcb 100%);
  padding: 48rpx 32rpx 72rpx;
  border-radius: 0 0 40rpx 40rpx;

  .hero-deco {
    position: absolute;
    border-radius: 50%;
    border: 2rpx solid rgba(22, 163, 74, 0.18);

    &.deco-1 {
      width: 260rpx;
      height: 260rpx;
      right: -80rpx;
      top: -80rpx;
    }

    &.deco-2 {
      width: 140rpx;
      height: 140rpx;
      left: -40rpx;
      bottom: 40rpx;
    }
  }

  .hero-inner {
    position: relative;
    z-index: 1;

    .hero-badge {
      display: inline-flex;
      align-items: center;
      background: rgba(255, 255, 255, 0.7);
      color: #15803d;
      font-size: 24rpx;
      font-weight: 600;
      border-radius: 999rpx;
      padding: 8rpx 22rpx;
      margin-bottom: 24rpx;
    }

    .hero-title {
      font-size: 48rpx;
      font-weight: 800;
      color: #123b1f;
      letter-spacing: 2rpx;
      line-height: 1.3;
    }

    .hero-sub {
      margin-top: 16rpx;
      font-size: 27rpx;
      color: #4d6b58;
      line-height: 1.7;
    }

    .hero-btns {
      margin-top: 36rpx;
      display: flex;
      flex-wrap: wrap;

      .hero-btn {
        padding: 16rpx 30rpx;
        border-radius: 999rpx;
        font-size: 26rpx;
        font-weight: 700;
        margin-right: 16rpx;
        margin-bottom: 16rpx;

        &:last-child {
          margin-right: 0;
        }

        &.primary {
          background: linear-gradient(135deg, #22c55e, #16a34a);
          color: #fff;
          box-shadow: 0 8rpx 22rpx rgba(22, 163, 74, 0.35);
        }

        &.outline {
          background: rgba(255, 255, 255, 0.85);
          color: #15803d;
          border: 2rpx solid rgba(21, 128, 61, 0.35);
        }
      }
    }
  }

  .search-box {
    position: relative;
    z-index: 1;
    margin-top: 40rpx;
    background: #ffffff;
    border-radius: 999rpx;
    padding: 20rpx 30rpx;
    display: flex;
    align-items: center;
    color: #7c8b80;
    box-shadow: 0 10rpx 28rpx rgba(18, 59, 31, 0.12);

    .search-icon {
      margin-right: 14rpx;
    }

    .search-text {
      font-size: 26rpx;
    }
  }
}

/* ===== 统计卡片 ===== */
.stats {
  margin: -40rpx 24rpx 0;
  display: flex;
  flex-wrap: wrap;
  position: relative;
  z-index: 2;

  .stat-card {
    width: calc(25% - 12rpx);
    background: #ffffff;
    border-radius: 24rpx;
    padding: 26rpx 0 22rpx;
    margin-right: 12rpx;
    margin-bottom: 12rpx;
    display: flex;
    flex-direction: column;
    align-items: center;
    box-shadow: 0 6rpx 24rpx rgba(18, 59, 31, 0.08);

    &:nth-child(4n) {
      margin-right: 0;
    }

    .stat-icon {
      width: 64rpx;
      height: 64rpx;
      border-radius: 20rpx;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 32rpx;
      margin-bottom: 14rpx;
    }

    .stat-num {
      font-size: 38rpx;
      font-weight: 800;
      color: #123b1f;
      line-height: 1;
    }

    .stat-label {
      margin-top: 8rpx;
      font-size: 22rpx;
      color: #6f8175;
    }
  }
}

/* ===== 区块 ===== */
.section {
  padding: 0 24rpx;
}
.ai-banner {
  margin: 24rpx 24rpx 0;
  display: flex;
  align-items: center;
  background: linear-gradient(135deg, #15803d, #16a34a 55%, #22c55e);
  border-radius: 24rpx;
  padding: 28rpx 32rpx;
  box-shadow: 0 10rpx 28rpx rgba(22, 163, 74, 0.3);

  .ai-icon {
    font-size: 56rpx;
    margin-right: 20rpx;
  }

  .ai-info {
    flex: 1;

    .ai-title {
      color: #fff;
      font-size: 32rpx;
      font-weight: 800;
    }

    .ai-sub {
      margin-top: 6rpx;
      color: rgba(255, 255, 255, 0.9);
      font-size: 24rpx;
    }
  }

  .ai-arrow {
    color: #fff;
    font-size: 40rpx;
  }
}

.footer-tip {
  text-align: center;
  color: #b3bdb6;
  font-size: 24rpx;
  padding: 40rpx 0 10rpx;
}
</style>
