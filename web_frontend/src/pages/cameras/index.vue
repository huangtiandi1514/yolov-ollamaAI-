<template>
  <view class="mon-page">
    <!-- 底部导航只有 5 个位置：把「AI 检测」放在这里一键进入 -->
    <view class="switch-bar">
      <view class="sb-item active">🌍 农田监测</view>
      <view class="sb-item" @click="goDetect">🔬 AI 检测</view>
    </view>
    <!-- 顶部 -->
    <view class="hero">
      <view class="hero-title">全球农田监测</view>
      <view class="hero-sub">观察世界各地公开农田影像，了解作物生长情况</view>
      <view class="hero-chips">
        <text class="hero-chip">📡 数据来源：PhenoCam Network</text>
        <text class="hero-chip" :class="'src-' + sourceStatus">{{ sourceStatusText }}</text>
      </view>
    </view>

    <!-- 真实统计 -->
    <view class="stats">
      <view class="stat">
        <text class="stat-num">{{ stats.siteCount || 0 }}</text>
        <text class="stat-label">监测地点</text>
      </view>
      <view class="stat">
        <text class="stat-num">{{ formatCount(stats.imageCount) }}</text>
        <text class="stat-label">可用影像</text>
      </view>
      <view class="stat">
        <text class="stat-num">{{ stats.countryCount || 0 }}</text>
        <text class="stat-label">国家 / 地区</text>
      </view>
      <view class="stat">
        <text class="stat-num small">{{ stats.lastUpdated || '—' }}</text>
        <text class="stat-label">最近更新时间</text>
      </view>
    </view>

    <!-- 搜索 -->
    <view class="search-bar">
      <view class="search-box">
        <text class="search-icon">🔍</text>
        <input class="search-input" v-model="keyword" placeholder="搜索农田 / 摄像头" confirm-type="search" @confirm="onSearch" />
        <text v-if="keyword" class="clear" @click="clearKeyword">✕</text>
      </view>
      <view class="search-btn" @click="onSearch">搜索</view>
    </view>

    <!-- 筛选 -->
    <scroll-view class="chips-scroll" scroll-x>
      <view class="chips">
        <view
          v-for="c in filterChips"
          :key="c"
          class="chip"
          :class="{ active: filterName === c }"
          @click="setFilter(c)"
        >{{ c }}</view>
      </view>
    </scroll-view>

    <!-- 模式切换 -->
    <view class="mode-row">
      <view class="mode-tabs">
        <view class="mode-tab" :class="{ active: mode === 'list' }" @click="switchMode('list')">列表模式</view>
        <view class="mode-tab" :class="{ active: mode === 'map' }" @click="switchMode('map')">地图模式</view>
      </view>
      <text class="mode-hint">{{ list.length }} / {{ total }} 个站点</text>
    </view>

    <!-- 数据源不可用提示（第三方故障不影响平台） -->
    <view v-if="sourceStatus !== 'live' && sourceStatus !== 'cache'" class="warn">⚠️ {{ warningText }}</view>
    <view v-if="sourceNotice" class="warn">⚠️ {{ sourceNotice }}</view>

    <!-- 地图模式 -->
    <view v-if="mode === 'map'" class="map-wrap">
      <scroll-view class="map-scroll" scroll-x>
        <view class="map-inner">
          <image class="map-bg" src="/static/world-map.png" mode="widthFix" />
          <view
            v-for="p in mapPoints"
            :key="p.id"
            class="marker"
            :style="{ left: lonPct(p.lon) + '%', top: latPct(p.lat) + '%' }"
            @click="goDetail(p.id)"
          >
            <text class="marker-dot"></text>
          </view>
        </view>
      </scroll-view>
      <view class="map-note">
        地图显示 {{ mapShown }} / {{ mapTotal }} 个站点（真实经纬度·等距圆柱投影）
        <text class="map-hint-text">点标记查看农田</text>
      </view>
    </view>

    <!-- 列表模式 -->
    <view v-if="mode === 'list'" class="list">
      <view v-for="item in list" :key="item.id" class="card" @click="goDetail(item.id)">
        <view class="thumb">
          <image v-if="item.hasImagery" class="thumb-img" :src="item.thumbUrl || (item.latestImage && (item.latestImage.thumbUrl || item.latestImage.url))" mode="aspectFill" lazy-load />
          <view v-else class="thumb-empty">
            <text class="te-icon">🌾</text>
            <text class="te-text">{{ item.source === 'official_web' ? '官方页面直播' : '暂无公开影像' }}</text>
          </view>
          <view class="badge" :class="'st-' + (item.dataStatus && item.dataStatus.status)">
            <text>{{ (item.dataStatus && item.dataStatus.dot) || '⚪' }}</text>
            <text class="badge-text">{{ (item.dataStatus && item.dataStatus.label) || '暂无数据' }}</text>
          </view>
          <view class="src-tag">{{ item.sourceName }}</view>
        </view>

        <view class="body">
          <text class="site-name">{{ item.name }}</text>
          <view class="loc">
            <text class="flag">{{ item.flag }}</text>
            <text class="loc-text">{{ item.countryCn || '国家/地区未知' }}<text v-if="item.region"> · {{ item.region }}</text></text>
          </view>
          <view class="tags">
            <text class="tag crop" v-if="item.crop">🌽 {{ item.crop }}</text>
            <text class="tag crop-none" v-else>作物信息：未明确</text>
            <text class="tag" v-if="item.vegTypeCn">🌱 {{ item.vegTypeCn }}</text>
          </view>
          <view class="meta">
            <text class="meta-line">🕒 最近更新：{{ (item.latestImage && item.latestImage.date) || item.dateLast || '—' }}</text>
            <text class="meta-line">📡 数据来源：{{ item.sourceName }}</text>
          </view>
          <view class="actions">
            <view class="btn-view" @click.stop="goDetail(item.id)">查看农田</view>
          </view>
        </view>
      </view>

      <StateBox v-if="loading && !list.length" type="loading" />
      <StateBox v-else-if="error" type="error" text="加载失败，请重试" :retry="true" @retry="loadData(true)" />
      <StateBox v-else-if="!list.length" type="empty" text="该条件下暂无农田站点" />
      <view v-else-if="hasMore" class="more-btn" @click="loadMore">{{ loading ? '加载中...' : '加载更多' }}</view>
      <view v-else class="load-tip">— 已显示全部 {{ list.length }} 个站点 —</view>
    </view>

    <view class="footer">
      <text class="footer-line">数据来源：PhenoCam Network（CC BY 4.0）</text>
      <text class="footer-line">影像版权归 PhenoCam Network 及各站点所有，使用需遵守其 Fair Use 政策</text>
      <view class="footer-links">
        <text class="footer-link" @click="openUrl('https://phenocam.nau.edu/')">访问 PhenoCam 官网</text>
        <text class="footer-link" @click="openUrl('https://phenocam.nau.edu/webcam/fairuse_statement/')">数据使用政策</text>
      </view>
    </view>
  </view>
</template>

<script>
import { getCameraMap, getCameras } from '@/api/cameras'
import StateBox from '@/components/StateBox.vue'

export default {
  components: { StateBox },
  data() {
    return {
      list: [],
      total: 0,
      page: 1,
      pageSize: 12,
      hasMore: false,
      keyword: '',
      filterName: '全部',
      filterChips: ['全部', '玉米', '农田', '作物', '美国', '其他'],
      stats: {},
      sourceStatus: 'live',
      sourceNotice: '',
      warningText: 'PhenoCam 数据暂时不可用，稍后会自动重试',
      loading: false,
      error: false,
      mode: 'list',
      mapPoints: [],
      mapTotal: 0,
      mapShown: 0,
    }
  },
  computed: {
    sourceStatusText() {
      if (this.sourceStatus === 'live') return '🟢 数据正常'
      if (this.sourceStatus === 'cache' || this.sourceStatus === 'stale') return '🟡 数据延迟'
      return '⚪ 暂无数据'
    },
  },
  onLoad() {
    this.loadData(true)
  },
  onPullDownRefresh() {
    this.loadData(true, true)
  },
  onReachBottom() {
    if (this.mode === 'list') this.loadMore()
  },
  methods: {
    goDetect() {
      uni.navigateTo({ url: '/pages/detect/index' })
    },
    formatCount(n) {
      const v = Number(n || 0)
      if (v >= 10000) return (v / 10000).toFixed(1) + '万'
      return String(v)
    },
    lonPct(lon) {
      return Math.max(0, Math.min(100, ((Number(lon) + 180) / 360) * 100))
    },
    latPct(lat) {
      return Math.max(0, Math.min(100, ((90 - Number(lat)) / 180) * 100))
    },
    async loadData(reset, force) {
      if (reset) {
        this.page = 1
        this.hasMore = false
      }
      this.loading = true
      this.error = false
      try {
        const data = await getCameras({
          page: this.page,
          page_size: this.pageSize,
          keyword: this.keyword,
          filter: this.filterName,
          refresh: force ? 1 : '',
        })
        const items = data.list || []
        this.list = reset ? items : this.list.concat(items)
        this.total = data.total || 0
        this.hasMore = !!data.has_more
        this.stats = data.stats || {}
        if (data.filterChips && data.filterChips.length) this.filterChips = data.filterChips
        this.sourceStatus = data.sourceStatus || 'live'
        if (data.warning) this.warningText = data.warning
        this.sourceNotice = data.sourceNotice || ''
        if (this.mode === 'map') this.loadMap()
      } catch (e) {
        this.error = true
      } finally {
        this.loading = false
        uni.stopPullDownRefresh()
      }
    },
    loadMore() {
      if (this.loading || !this.hasMore) return
      this.page += 1
      this.loadData(false)
    },
    async loadMap() {
      try {
        const data = await getCameraMap({ keyword: this.keyword, filter: this.filterName, limit: 400 })
        this.mapPoints = data.points || []
        this.mapTotal = data.total || 0
        this.mapShown = data.shown || 0
      } catch (e) {}
    },
    switchMode(m) {
      this.mode = m
      if (m === 'map' && !this.mapPoints.length) this.loadMap()
    },
    onSearch() {
      this.loadData(true)
      if (this.mode === 'map') this.loadMap()
    },
    clearKeyword() {
      this.keyword = ''
      this.loadData(true)
      if (this.mode === 'map') this.loadMap()
    },
    setFilter(c) {
      if (this.filterName === c) return
      this.filterName = c
      this.mapPoints = []
      this.loadData(true)
      if (this.mode === 'map') this.loadMap()
    },
    goDetail(id) {
      uni.navigateTo({ url: '/pages/cameras/detail?id=' + encodeURIComponent(id) })
    },
    openUrl(url) {
      // #ifdef H5
      window.open(url, '_blank')
      // #endif
      // #ifndef H5
      uni.setClipboardData({ data: url, success: () => uni.showToast({ title: '链接已复制', icon: 'none' }) })
      // #endif
    },
  },
}
</script>

<style lang="scss" scoped>
.switch-bar {
  display: flex;
  background: #ffffff;
  padding: 12rpx 24rpx 0;

  .sb-item {
    flex: 1;
    text-align: center;
    font-size: 25rpx;
    color: #52625a;
    padding: 14rpx 0;
    border-radius: 999rpx;
    background: #f2f4f2;
    margin: 0 6rpx;

    &.active {
      background: #16a34a;
      color: #ffffff;
      font-weight: 700;
    }
  }
}

.mon-page {
  min-height: 100vh;
  background: #f4f6f4;
  padding-bottom: 40rpx;
}

.hero {
  background: linear-gradient(160deg, #e9f8ee, #d3f0dd);
  padding: 30rpx 28rpx 26rpx;
  border-radius: 0 0 28rpx 28rpx;

  .hero-title {
    font-size: 38rpx;
    font-weight: 800;
    color: #123b1f;
  }

  .hero-sub {
    margin-top: 8rpx;
    font-size: 24rpx;
    color: #4d6b58;
  }

  .hero-chips {
    margin-top: 16rpx;
    display: flex;
    flex-wrap: wrap;

    .hero-chip {
      font-size: 21rpx;
      color: #15803d;
      background: rgba(255, 255, 255, 0.9);
      border-radius: 999rpx;
      padding: 6rpx 18rpx;
      margin: 0 12rpx 8rpx 0;
    }
  }
}

.stats {
  margin: -16rpx 20rpx 0;
  display: flex;
  background: #ffffff;
  border-radius: 20rpx;
  padding: 20rpx 8rpx;
  box-shadow: 0 6rpx 20rpx rgba(18, 59, 31, 0.07);
  position: relative;
  z-index: 2;

  .stat {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 0 6rpx;
    border-right: 1rpx solid #f0f2f0;

    &:last-child {
      border-right: none;
    }

    .stat-num {
      font-size: 34rpx;
      font-weight: 800;
      color: #16a34a;

      &.small {
        font-size: 22rpx;
        color: #123b1f;
      }
    }

    .stat-label {
      margin-top: 4rpx;
      font-size: 20rpx;
      color: #8a958e;
      text-align: center;
    }
  }
}

.search-bar {
  display: flex;
  align-items: center;
  padding: 20rpx 24rpx 6rpx;

  .search-box {
    flex: 1;
    display: flex;
    align-items: center;
    background: #ffffff;
    border-radius: 999rpx;
    padding: 14rpx 24rpx;

    .search-icon {
      margin-right: 10rpx;
    }

    .search-input {
      flex: 1;
      font-size: 25rpx;
    }

    .clear {
      color: #9aa5a0;
      padding: 0 6rpx;
    }
  }

  .search-btn {
    margin-left: 16rpx;
    color: #16a34a;
    font-size: 26rpx;
    font-weight: 700;
  }
}

.chips-scroll {
  white-space: nowrap;

  .chips {
    display: inline-flex;
    padding: 8rpx 24rpx;

    .chip {
      padding: 8rpx 26rpx;
      margin-right: 14rpx;
      border-radius: 999rpx;
      background: #ffffff;
      color: #52625a;
      font-size: 24rpx;
      white-space: nowrap;

      &.active {
        background: #16a34a;
        color: #fff;
        font-weight: 700;
      }
    }
  }
}

.mode-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6rpx 24rpx 0;

  .mode-tabs {
    display: flex;
    background: #eaeFEA;
    border-radius: 999rpx;
    padding: 4rpx;

    .mode-tab {
      padding: 8rpx 24rpx;
      font-size: 23rpx;
      color: #52625a;
      border-radius: 999rpx;

      &.active {
        background: #ffffff;
        color: #16a34a;
        font-weight: 700;
      }
    }
  }

  .mode-hint {
    font-size: 21rpx;
    color: #9aa5a0;
  }
}

.warn {
  margin: 16rpx 24rpx 0;
  padding: 12rpx 18rpx;
  background: #fffbeb;
  color: #b45309;
  border-radius: 12rpx;
  font-size: 22rpx;
}

.map-wrap {
  margin: 16rpx 24rpx 0;
  background: #ffffff;
  border-radius: 20rpx;
  padding: 12rpx;
  box-shadow: 0 4rpx 20rpx rgba(18, 59, 31, 0.06);

  .map-scroll {
    white-space: nowrap;

    .map-inner {
      position: relative;
      width: 900rpx;
      height: 450rpx;

      .map-bg {
        width: 900rpx;
        height: 450rpx;
      }

      .marker {
        position: absolute;
        width: 28rpx;
        height: 28rpx;
        margin-left: -14rpx;
        margin-top: -14rpx;
        display: flex;
        align-items: center;
        justify-content: center;

        .marker-dot {
          width: 16rpx;
          height: 16rpx;
          border-radius: 50%;
          background: #16a34a;
          border: 2rpx solid #ffffff;
          box-shadow: 0 1rpx 4rpx rgba(0, 0, 0, 0.3);
        }
      }
    }
  }

  .map-note {
    margin-top: 10rpx;
    font-size: 21rpx;
    color: #8a958e;
    display: flex;
    justify-content: space-between;

    .map-hint-text {
      color: #16a34a;
    }
  }
}

.list {
  padding: 16rpx 24rpx 0;
}

.card {
  background: #ffffff;
  border-radius: 24rpx;
  box-shadow: 0 4rpx 24rpx rgba(18, 59, 31, 0.06);
  overflow: hidden;
  margin-bottom: 22rpx;

  .thumb {
    position: relative;
    height: 320rpx;
    background: #e8f0e9;

    .thumb-img {
      width: 100%;
      height: 100%;
    }

    .thumb-empty {
      height: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      background: linear-gradient(150deg, #dfeee2, #cfe6d6);

      .te-icon {
        font-size: 54rpx;
      }

      .te-text {
        margin-top: 8rpx;
        font-size: 23rpx;
        color: #4d6b58;
      }
    }

    .badge {
      position: absolute;
      top: 14rpx;
      left: 14rpx;
      display: flex;
      align-items: center;
      background: rgba(255, 255, 255, 0.94);
      border-radius: 999rpx;
      padding: 5rpx 16rpx;
      font-size: 21rpx;
      font-weight: 700;

      .badge-text {
        margin-left: 6rpx;
      }

      &.st-ok {
        color: #15803d;
      }

      &.st-stale {
        color: #b45309;
      }

      &.st-nodata {
        color: #6b7280;
      }
    }

    .src-tag {
      position: absolute;
      bottom: 14rpx;
      right: 14rpx;
      background: rgba(18, 59, 31, 0.72);
      color: #ffffff;
      font-size: 19rpx;
      border-radius: 999rpx;
      padding: 4rpx 14rpx;
    }
  }

  .body {
    padding: 18rpx 22rpx 20rpx;

    .site-name {
      font-size: 29rpx;
      font-weight: 800;
      color: #123b1f;
      word-break: break-all;
    }

    .loc {
      margin-top: 8rpx;
      display: flex;
      align-items: center;

      .flag {
        font-size: 28rpx;
        margin-right: 8rpx;
      }

      .loc-text {
        font-size: 24rpx;
        color: #52625a;
      }
    }

    .tags {
      margin-top: 12rpx;
      display: flex;
      flex-wrap: wrap;

      .tag {
        font-size: 21rpx;
        color: #15803d;
        background: #dcfce7;
        border-radius: 999rpx;
        padding: 5rpx 16rpx;
        margin: 0 10rpx 8rpx 0;

        &.crop {
          color: #7c5a12;
          background: #fef3c7;
        }

        &.crop-none {
          color: #6b7280;
          background: #f1f3f1;
        }
      }
    }

    .meta {
      margin-top: 4rpx;

      .meta-line {
        display: block;
        font-size: 21rpx;
        color: #9aa5a0;
        line-height: 1.7;
      }
    }

    .actions {
      margin-top: 14rpx;

      .btn-view {
        text-align: center;
        background: linear-gradient(135deg, #22c55e, #16a34a);
        color: #ffffff;
        font-size: 26rpx;
        font-weight: 700;
        border-radius: 999rpx;
        padding: 14rpx 0;
        box-shadow: 0 6rpx 16rpx rgba(22, 163, 74, 0.26);
      }
    }
  }
}

.more-btn {
  text-align: center;
  color: #16a34a;
  font-size: 25rpx;
  font-weight: 600;
  border: 2rpx solid #16a34a;
  border-radius: 999rpx;
  padding: 14rpx 0;
  background: #ffffff;
}

.load-tip {
  text-align: center;
  color: #b3bdb6;
  font-size: 22rpx;
  padding: 20rpx 0;
}

.footer {
  padding: 24rpx 30rpx 0;
  text-align: center;

  .footer-line {
    display: block;
    font-size: 20rpx;
    color: #a8b2ab;
    line-height: 1.7;
  }

  .footer-links {
    margin-top: 10rpx;
    display: flex;
    justify-content: center;

    .footer-link {
      font-size: 21rpx;
      color: #16a34a;
      margin: 0 14rpx;
      text-decoration: underline;
    }
  }
}
</style>
