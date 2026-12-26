<template>
  <view class="admin-page">
    <view v-if="!isAdminUser" class="forbidden">
      <view class="forbidden-icon">🔒</view>
      <view class="forbidden-text">无权限访问管理中心</view>
      <view class="forbidden-sub">仅管理员可访问此页面</view>
      <view class="btn-primary back-btn" @click="goBack">返回</view>
    </view>

    <template v-else>
      <view v-if="loading" class="page-container">
        <StateBox type="loading" />
      </view>
      <view v-else-if="error" class="page-container">
        <StateBox type="error" text="加载失败，请重试" :retry="true" @retry="loadData" />
      </view>
      <template v-else>
        <!-- 统计卡片 -->
        <view class="stat-grid">
          <view class="stat-card" v-for="s in statCards" :key="s.label" @click="s.url && go(s.url)">
            <view class="stat-num">{{ s.value }}</view>
            <view class="stat-label">{{ s.label }}</view>
          </view>
        </view>

        <!-- 功能入口 -->
        <view class="card menu">
          <view class="menu-item" @click="go('/pages-admin/users/index')">
            <text class="menu-icon">👥</text>
            <text class="menu-text">用户管理</text>
            <text class="menu-arrow">›</text>
          </view>
          <view class="menu-item" @click="go('/pages-admin/news/index')">
            <text class="menu-icon">📰</text>
            <text class="menu-text">新闻管理</text>
            <text class="menu-arrow">›</text>
          </view>
          <view class="menu-item" @click="go('/pages-admin/posts/index')">
            <text class="menu-icon">📝</text>
            <text class="menu-text">帖子管理</text>
            <text class="menu-arrow">›</text>
          </view>
          <view class="menu-item" @click="go('/pages-admin/comments/index')">
            <text class="menu-icon">💬</text>
            <text class="menu-text">评论管理</text>
            <text class="menu-arrow">›</text>
          </view>
          <view class="menu-item" @click="go('/pages-admin/statistics/index')">
            <text class="menu-icon">📊</text>
            <text class="menu-text">数据统计</text>
            <text class="menu-arrow">›</text>
          </view>
        </view>

        <!-- 每日内容生成 -->
        <view v-if="daily.enabled" class="card daily-card">
          <view class="daily-head">
            <text class="daily-title">🗓️ 每日社区内容</text>
            <text class="daily-range">{{ daily.enabled ? '自动开启' : '已关闭' }}</text>
          </view>
          <view class="daily-body">
            <text class="daily-line">今日已生成：<text class="daily-num">{{ daily.createdToday || 0 }}</text> / 目标 {{ daily.target || 0 }} 条</text>
            <text class="daily-line">每天自动生成 {{ (daily.range && daily.range[0]) || 1 }} - {{ (daily.range && daily.range[1]) || 10 }} 条（新用户或已有用户发布）</text>
            <text class="daily-line small">最近一条：{{ daily.latestPostAt || '—' }}</text>
          </view>
          <view class="daily-btn" @click="genDaily">{{ generating ? '生成中...' : '立即生成一批' }}</view>
        </view>

        <!-- 简要图表 -->
        <view class="card chart-card">
          <view class="chart-title">近 7 天新增用户</view>
          <view class="bar-chart">
            <view class="bar-item" v-for="g in dash.user_growth" :key="g.date">
              <view class="bar-track">
                <view class="bar-fill" :style="{ height: barHeight(g.count) }"></view>
              </view>
              <text class="bar-label">{{ g.date }}</text>
            </view>
          </view>
        </view>
      </template>
    </template>
  </view>
</template>

<script>
import { generateDailyContent, getDailyContentStatus, getDashboard } from '@/api/admin'
import { isAdmin } from '@/utils/auth'
import StateBox from '@/components/StateBox.vue'

export default {
  components: { StateBox },
  data() {
    return {
      isAdminUser: false,
      loading: true,
      error: false,
      dash: {},
      daily: {},
      generating: false,
    }
  },
  computed: {
    statCards() {
      return [
        { label: '用户总数', value: this.dash.user_count || 0, url: '/pages-admin/users/index' },
        { label: '新闻总数', value: this.dash.news_count || 0, url: '/pages-admin/news/index' },
        { label: '帖子总数', value: this.dash.post_count || 0, url: '/pages-admin/posts/index' },
        { label: '评论总数', value: this.dash.comment_count || 0, url: '/pages-admin/comments/index' },
        { label: '点赞总数', value: this.dash.like_count || 0, url: '' },
        { label: '收藏总数', value: this.dash.favorite_count || 0, url: '' },
        { label: '总访问量', value: this.dash.total_views || 0, url: '' },
        { label: '浏览记录', value: this.dash.history_count || 0, url: '' },
      ]
    },
  },
  onShow() {
    this.isAdminUser = isAdmin()
    if (this.isAdminUser) {
      this.loadData()
      this.loadDaily()
    }
  },
  methods: {
    async loadData() {
      this.loading = true
      this.error = false
      try {
        this.dash = await getDashboard()
      } catch (e) {
        this.error = true
      } finally {
        this.loading = false
      }
    },
    go(url) {
      uni.navigateTo({ url })
    },
    async loadDaily() {
      try {
        this.daily = await getDailyContentStatus()
      } catch (e) {}
    },
    async genDaily() {
      if (this.generating) return
      this.generating = true
      try {
        const res = await generateDailyContent(1)
        uni.showToast({ title: '已生成 ' + (res.generated || 0) + ' 条', icon: 'none' })
        this.daily = res.status || this.daily
        this.loadData()
      } catch (e) {
      } finally {
        this.generating = false
      }
    },
    goBack() {
      uni.navigateBack()
    },
    barHeight(count) {
      const max = Math.max(...(this.dash.user_growth || []).map((g) => g.count), 1)
      const ratio = max ? count / max : 0
      return Math.max(4, Math.round(ratio * 120)) + 'rpx'
    },
  },
}
</script>

<style lang="scss" scoped>
.admin-page {
  padding-bottom: 60rpx;
}

.forbidden {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 200rpx;

  .forbidden-icon {
    font-size: 100rpx;
  }

  .forbidden-text {
    margin-top: 24rpx;
    font-size: 34rpx;
    font-weight: 700;
    color: #24332a;
  }

  .forbidden-sub {
    margin-top: 10rpx;
    font-size: 26rpx;
    color: #9aa89c;
  }

  .back-btn {
    margin-top: 48rpx;
    padding: 16rpx 80rpx;
  }
}

.stat-grid {
  display: flex;
  flex-wrap: wrap;
  padding: 24rpx 24rpx 0;

  .stat-card {
    width: calc(25% - 15rpx);
    background: #fff;
    border-radius: 18rpx;
    padding: 26rpx 0;
    margin-right: 12rpx;
    margin-bottom: 12rpx;
    text-align: center;
    box-shadow: 0 4rpx 14rpx rgba(31, 71, 39, 0.06);

    &:nth-child(4n) {
      margin-right: 0;
    }

    .stat-num {
      font-size: 34rpx;
      font-weight: 700;
      color: #16a34a;
    }

    .stat-label {
      margin-top: 6rpx;
      font-size: 22rpx;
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
      font-size: 34rpx;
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

.daily-card {
  margin: 24rpx;

  .daily-head {
    display: flex;
    align-items: center;
    justify-content: space-between;

    .daily-title {
      font-size: 30rpx;
      font-weight: 700;
      color: #123b1f;
    }

    .daily-range {
      font-size: 22rpx;
      color: #15803d;
      background: #dcfce7;
      border-radius: 999rpx;
      padding: 4rpx 16rpx;
    }
  }

  .daily-body {
    margin-top: 14rpx;

    .daily-line {
      display: block;
      font-size: 24rpx;
      color: #52625a;
      line-height: 1.9;

      &.small {
        font-size: 21rpx;
        color: #9aa5a0;
      }

      .daily-num {
        font-size: 28rpx;
        font-weight: 800;
        color: #16a34a;
      }
    }
  }

  .daily-btn {
    margin-top: 16rpx;
    text-align: center;
    background: linear-gradient(135deg, #22c55e, #16a34a);
    color: #ffffff;
    font-size: 26rpx;
    font-weight: 700;
    border-radius: 999rpx;
    padding: 14rpx 0;
  }
}

.chart-card {
  margin: 0 24rpx;

  .chart-title {
    font-size: 30rpx;
    font-weight: 700;
    color: #123b1f;
    margin-bottom: 24rpx;
  }

  .bar-chart {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    height: 180rpx;

    .bar-item {
      display: flex;
      flex-direction: column;
      align-items: center;
      flex: 1;

      .bar-track {
        width: 40rpx;
        height: 140rpx;
        background: #eef1ee;
        border-radius: 8rpx;
        display: flex;
        align-items: flex-end;
        overflow: hidden;

        .bar-fill {
          width: 100%;
          background: linear-gradient(180deg, #66bb6a, #16a34a);
          border-radius: 8rpx;
        }
      }

      .bar-label {
        margin-top: 8rpx;
        font-size: 20rpx;
        color: #9aa89c;
      }
    }
  }
}
</style>
