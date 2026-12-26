<template>
  <view class="statistics-page">
    <view v-if="!isAdminUser" class="forbidden">
      <view class="forbidden-icon">🔒</view>
      <view class="forbidden-text">无权限访问</view>
    </view>
    <template v-else>
      <view v-if="loading" class="page-container">
        <StateBox type="loading" />
      </view>
      <view v-else-if="error" class="page-container">
        <StateBox type="error" text="加载失败，请重试" :retry="true" @retry="loadData" />
      </view>
      <template v-else>
        <!-- 总览 -->
        <view class="overview">
          <view class="ov-item" v-for="o in overview" :key="o.label">
            <text class="ov-num">{{ o.value }}</text>
            <text class="ov-label">{{ o.label }}</text>
          </view>
        </view>

        <!-- 用户增长 -->
        <view class="card chart-card">
          <view class="chart-title">近 7 天新增用户</view>
          <view class="bar-chart">
            <view class="bar-item" v-for="g in dash.user_growth" :key="g.date">
              <view class="bar-track">
                <view class="bar-fill" :style="{ height: barHeight(g.count, maxUserGrowth) }"></view>
              </view>
              <text class="bar-num">{{ g.count }}</text>
              <text class="bar-label">{{ g.date }}</text>
            </view>
          </view>
        </view>

        <!-- 新闻分类分布 -->
        <view class="card chart-card">
          <view class="chart-title">新闻分类分布</view>
          <view v-for="c in dash.news_categories" :key="c.name" class="h-bar-row">
            <text class="h-label">{{ c.name }}</text>
            <view class="h-track">
              <view class="h-fill" :style="{ width: barWidth(c.count, maxNewsCat) }"></view>
            </view>
            <text class="h-num">{{ c.count }}</text>
          </view>
        </view>

        <!-- 帖子分类分布 -->
        <view class="card chart-card">
          <view class="chart-title">帖子分类分布</view>
          <view v-for="c in dash.post_categories" :key="c.name" class="h-bar-row">
            <text class="h-label">{{ c.name }}</text>
            <view class="h-track">
              <view class="h-fill green" :style="{ width: barWidth(c.count, maxPostCat) }"></view>
            </view>
            <text class="h-num">{{ c.count }}</text>
          </view>
        </view>

        <!-- 访问量 -->
        <view class="card chart-card">
          <view class="chart-title">近 7 天资讯发布与阅读量</view>
          <view class="bar-chart">
            <view class="bar-item" v-for="v in dash.view_stats" :key="v.date">
              <view class="bar-track">
                <view class="bar-fill orange" :style="{ height: barHeight(v.views, maxViews) }"></view>
              </view>
              <text class="bar-num">{{ v.views }}</text>
              <text class="bar-label">{{ v.date }}</text>
            </view>
          </view>
        </view>
      </template>
    </template>
  </view>
</template>

<script>
import { getDashboard } from '@/api/admin'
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
    }
  },
  computed: {
    overview() {
      return [
        { label: '用户', value: this.dash.user_count || 0 },
        { label: '新闻', value: this.dash.news_count || 0 },
        { label: '帖子', value: this.dash.post_count || 0 },
        { label: '评论', value: this.dash.comment_count || 0 },
        { label: '点赞', value: this.dash.like_count || 0 },
        { label: '收藏', value: this.dash.favorite_count || 0 },
        { label: '总访问', value: this.dash.total_views || 0 },
        { label: '浏览记录', value: this.dash.history_count || 0 },
      ]
    },
    maxUserGrowth() {
      return Math.max(...(this.dash.user_growth || []).map((g) => g.count), 1)
    },
    maxNewsCat() {
      return Math.max(...(this.dash.news_categories || []).map((c) => c.count), 1)
    },
    maxPostCat() {
      return Math.max(...(this.dash.post_categories || []).map((c) => c.count), 1)
    },
    maxViews() {
      return Math.max(...(this.dash.view_stats || []).map((v) => v.views), 1)
    },
  },
  onShow() {
    this.isAdminUser = isAdmin()
    if (this.isAdminUser) this.loadData()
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
    barHeight(value, max) {
      const ratio = max ? value / max : 0
      return Math.max(4, Math.round(ratio * 120)) + 'rpx'
    },
    barWidth(value, max) {
      const ratio = max ? value / max : 0
      return Math.max(4, Math.round(ratio * 100)) + '%'
    },
  },
}
</script>

<style lang="scss" scoped>
.statistics-page {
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
    font-size: 32rpx;
    color: #24332a;
  }
}

.overview {
  display: flex;
  flex-wrap: wrap;
  padding: 24rpx 24rpx 0;

  .ov-item {
    width: 25%;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 20rpx 0;

    .ov-num {
      font-size: 36rpx;
      font-weight: 700;
      color: #16a34a;
    }

    .ov-label {
      margin-top: 6rpx;
      font-size: 22rpx;
      color: #6f8175;
    }
  }
}

.chart-card {
  margin: 24rpx;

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
    height: 200rpx;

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

          &.orange {
            background: linear-gradient(180deg, #ffb74d, #f57c00);
          }
        }
      }

      .bar-num {
        margin-top: 6rpx;
        font-size: 20rpx;
        color: #55645a;
      }

      .bar-label {
        margin-top: 4rpx;
        font-size: 20rpx;
        color: #9aa89c;
      }
    }
  }

  .h-bar-row {
    display: flex;
    align-items: center;
    margin-bottom: 18rpx;

    .h-label {
      width: 140rpx;
      font-size: 24rpx;
      color: #44534a;
    }

    .h-track {
      flex: 1;
      height: 28rpx;
      background: #eef1ee;
      border-radius: 14rpx;
      overflow: hidden;
      margin: 0 16rpx;

      .h-fill {
        height: 100%;
        background: linear-gradient(90deg, #66bb6a, #16a34a);
        border-radius: 14rpx;

        &.green {
          background: linear-gradient(90deg, #80cbc4, #26a69a);
        }
      }
    }

    .h-num {
      width: 60rpx;
      text-align: right;
      font-size: 24rpx;
      color: #55645a;
    }
  }
}
</style>
