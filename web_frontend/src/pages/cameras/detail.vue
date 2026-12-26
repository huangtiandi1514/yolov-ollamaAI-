<template>
  <view class="detail-page">
    <StateBox v-if="loading && !site.id" type="loading" />
    <StateBox v-else-if="error" type="error" text="加载失败，请重试" :retry="true" @retry="loadData" />

    <template v-else-if="site.id">
      <!-- 标题 -->
      <view class="hero">
        <view class="hero-top">
          <text class="site-name">{{ site.name }}</text>
          <view class="badge" :class="'st-' + (site.dataStatus && site.dataStatus.status)">
            <text>{{ (site.dataStatus && site.dataStatus.dot) || '⚪' }}</text>
            <text class="badge-text">{{ (site.dataStatus && site.dataStatus.label) || '暂无数据' }}</text>
          </view>
        </view>
        <view class="hero-loc">
          <text class="flag">{{ site.flag }}</text>
          <text class="loc-text">{{ site.countryCn || '国家/地区未知' }}<text v-if="site.region"> · {{ site.region }}</text></text>
        </view>
        <view class="hero-tags">
          <text class="tag crop" v-if="site.crop">🌽 {{ site.crop }}</text>
          <text class="tag crop-none" v-else>作物信息：未明确</text>
          <text class="tag" v-if="site.vegTypeCn">🌱 {{ site.vegTypeCn }}</text>
        </view>
      </view>

      <!-- 最新影像 -->
      <view class="card">
        <view class="card-title">最新影像</view>
        <view v-if="latest && latest.url" class="latest">
          <image class="latest-img" :src="latest.url" mode="widthFix" lazy-load @click="previewImage(latest.url)" />
          <view class="latest-meta">
            <text class="lm-line">🕒 更新时间：{{ latest.date || '—' }}</text>
            <text class="lm-line">📡 数据来源：PhenoCam Network</text>
          </view>
        </view>
        <view v-else class="empty-img">
          <text class="ei-icon">⚪</text>
          <text class="ei-text">{{ site.source === 'official_web' ? '该摄像头由官方页面提供直播，未开放公开影像接口' : '该站点暂无可用的公开影像' }}</text>
        </view>
        <button v-if="site.source === 'official_web' && site.sourceUrl" class="btn-primary official-btn" @click="openUrl(site.sourceUrl)">打开官方直播</button>
      </view>

      <!-- 地点信息 -->
      <view class="card">
        <view class="card-title">地点信息</view>
        <view class="row"><text class="k">站点名称</text><text class="v">{{ site.name }}</text></view>
        <view class="row"><text class="k">站点 ID</text><text class="v">{{ site.siteId || site.id }}</text></view>
        <view class="row"><text class="k">国家 / 地区</text><text class="v">{{ site.countryCn || '未知' }}<text v-if="site.region"> · {{ site.region }}</text></text></view>
        <view class="row"><text class="k">作物</text><text class="v">{{ site.crop || '作物信息：未明确' }}</text></view>
        <view class="row" v-if="site.latitude !== null && site.latitude !== undefined"><text class="k">经纬度</text><text class="v">{{ site.latitude }}, {{ site.longitude }}</text></view>
        <view class="row" v-if="site.elevation !== null && site.elevation !== undefined"><text class="k">海拔</text><text class="v">{{ site.elevation }} m</text></view>
        <view class="row" v-if="site.timezone"><text class="k">时区</text><text class="v">{{ site.timezone }}（UTC）</text></view>
        <view class="row" v-if="site.dateFirst"><text class="k">影像区间</text><text class="v">{{ site.dateFirst }} ~ {{ site.dateLast || '至今' }}</text></view>
        <view class="row" v-if="site.geoDerived"><text class="k">国家/地区依据</text><text class="v">依据官方公开坐标推断</text></view>
        <view class="desc" v-if="site.description">{{ site.description }}</view>
      </view>

      <!-- 数据来源 -->
      <view class="card">
        <view class="card-title">数据来源</view>
        <view class="source-row">
          <text class="source-name">📡 {{ site.sourceName || 'PhenoCam Network' }}</text>
          <text class="source-license">{{ site.license || 'CC BY 4.0' }}</text>
        </view>
        <text class="source-note">影像为公开的生态/农田观测影像，使用时需注明来源并遵守 PhenoCam Fair Use 政策。</text>
        <view class="source-links">
          <view class="link-btn" @click="openUrl(officialUrl)">查看官方站点</view>
          <view class="link-btn ghost" @click="openUrl('https://phenocam.nau.edu/webcam/fairuse_statement/')">数据使用政策</view>
        </view>
      </view>

      <!-- 历史影像 -->
      <view class="card" v-if="site.hasImagery">
        <view class="card-title">历史影像</view>
        <view class="range-chips">
          <view v-for="d in ranges" :key="d.value" class="range-chip" :class="{ active: days === d.value && !customOpen }" @click="loadHistory(d.value)">
            {{ d.label }}
          </view>
          <view class="range-chip" :class="{ active: customOpen }" @click="toggleCustom">自定义日期</view>
        </view>

        <view v-if="customOpen" class="custom-range">
          <picker mode="date" :value="customStart" @change="onStartChange">
            <view class="date-box">{{ customStart || '开始日期' }}</view>
          </picker>
          <text class="range-sep">至</text>
          <picker mode="date" :value="customEnd" @change="onEndChange">
            <view class="date-box">{{ customEnd || '结束日期' }}</view>
          </picker>
          <view class="range-go" @click="loadCustom">查询</view>
        </view>

        <view v-if="history.limited" class="hist-warn">⚠️ {{ history.limitReason }}</view>
        <view class="history-info" v-if="history.count">
          共 {{ history.count }} 张 · {{ history.start }} ~ {{ history.end }}（影像较大，已启用按需加载）
        </view>

        <StateBox v-if="historyLoading" type="loading" />
        <StateBox v-else-if="!history.count" type="empty" text="该时间段暂无公开影像" />
        <view v-else class="timeline">
          <view v-for="(h, i) in visibleHistory" :key="h.date" class="tl-item">
            <view class="tl-dot-col">
              <view class="tl-dot"></view>
              <view class="tl-line" v-if="i < visibleHistory.length - 1"></view>
            </view>
            <view class="tl-body">
              <text class="tl-date">{{ h.date }}</text>
              <image class="tl-img" :src="h.url" mode="widthFix" lazy-load @click="previewImage(h.url)" />
            </view>
          </view>
          <view v-if="!showAllHistory && history.list.length > visibleHistory.length" class="tl-more" @click="showAllHistory = true">
            显示全部 {{ history.list.length }} 张
          </view>
        </view>
      </view>

      <!-- AI 检测（预留） -->
      <view class="card ai-card">
        <view class="card-title">AI 病害分析</view>
        <view class="ai-status">
          <text class="ai-dot">⚪</text>
          <text class="ai-text">等待接入 AI 视频/影像分析</text>
        </view>
        <text class="ai-note">{{ site.aiNote || '该站点影像暂未接入 AI 分析接口' }}</text>
        <text class="ai-sub">接入后可用于识别（当前均未启用）：</text>
        <view class="ai-chips">
          <text class="ai-chip" v-for="c in aiClasses" :key="c">{{ c }}</text>
        </view>
        <button class="ai-btn" disabled>使用 AI 检测（即将支持）</button>
        <text class="ai-foot">第三方站点影像需获得授权并接入真实推理链路后才会启用，本站不显示任何虚拟检测结果。</text>
        <view class="ai-jump" @click="goDetect">📷 检测自己的玉米叶片 → 前往「检测」</view>
      </view>

      <view class="foot">
        <text class="foot-line">数据来源：PhenoCam Network（CC BY 4.0）</text>
        <text class="foot-line" v-if="site.acknowledgements">致谢：{{ site.acknowledgements }}</text>
      </view>
    </template>
  </view>
</template>

<script>
import { getCameraDetail, getCameraHistory } from '@/api/cameras'
import StateBox from '@/components/StateBox.vue'

export default {
  components: { StateBox },
  data() {
    return {
      id: '',
      site: {},
      latest: null,
      loading: true,
      error: false,
      days: 7,
      ranges: [
        { label: '最近7天', value: 7 },
        { label: '最近30天', value: 30 },
        { label: '最近90天', value: 90 },
      ],
      customOpen: false,
      customStart: '',
      customEnd: '',
      history: { list: [], count: 0 },
      historyLoading: false,
      showAllHistory: false,
      aiClasses: ['Healthy 健康', 'Common Rust 锈病', 'Northern Leaf Blight 大斑病', 'Gray Leaf Spot 灰斑病', '置信度', '检测历史', '病害趋势'],
    }
  },
  computed: {
    visibleHistory() {
      const list = (this.history && this.history.list) || []
      return this.showAllHistory ? list : list.slice(0, 12)
    },
    officialUrl() {
      return this.site.officialSiteUrl || this.site.sourceUrl || 'https://phenocam.nau.edu/'
    },
  },
  onLoad(options) {
    this.id = decodeURIComponent(options.id || '')
    this.loadData()
  },
  onPullDownRefresh() {
    this.loadData()
  },
  methods: {
    async loadData() {
      this.loading = true
      this.error = false
      try {
        const data = await getCameraDetail(this.id)
        this.site = data || {}
        this.latest = data.latestImage || null
        uni.setNavigationBarTitle({ title: data.name || '农田详情' })
        if (data.hasImagery) this.loadHistory(this.days)
      } catch (e) {
        this.error = true
      } finally {
        this.loading = false
        uni.stopPullDownRefresh()
      }
    },
    async loadHistory(d) {
      this.days = d
      this.customOpen = false
      await this.fetchHistory({ days: d })
    },
    toggleCustom() {
      this.customOpen = !this.customOpen
      if (this.customOpen && !this.customStart) {
        const end = (this.latest && this.latest.date) || ''
        this.customEnd = end
        if (end) {
          const dt = new Date(end.replace(/-/g, '/'))
          dt.setDate(dt.getDate() - 6)
          const pad = (n) => (n < 10 ? '0' + n : '' + n)
          this.customStart = dt.getFullYear() + '-' + pad(dt.getMonth() + 1) + '-' + pad(dt.getDate())
        }
      }
    },
    onStartChange(e) {
      this.customStart = e.detail.value
    },
    onEndChange(e) {
      this.customEnd = e.detail.value
    },
    loadCustom() {
      if (!this.customStart || !this.customEnd) {
        uni.showToast({ title: '请选择起止日期', icon: 'none' })
        return
      }
      this.fetchHistory({ start: this.customStart, end: this.customEnd })
    },
    async fetchHistory(params) {
      this.historyLoading = true
      this.showAllHistory = false
      try {
        const data = await getCameraHistory(this.id, params)
        this.history = data || { list: [], count: 0 }
      } catch (e) {
        this.history = { list: [], count: 0 }
      } finally {
        this.historyLoading = false
      }
    },
    previewImage(url) {
      const urls = [url]
      if (this.latest && this.latest.url && this.latest.url !== url) urls.push(this.latest.url)
      uni.previewImage({ current: url, urls })
    },
    openUrl(url) {
      if (!url) return
      // #ifdef H5
      window.open(url, '_blank')
      // #endif
      // #ifndef H5
      uni.setClipboardData({ data: url, success: () => uni.showToast({ title: '链接已复制，请在浏览器打开', icon: 'none' }) })
      // #endif
    },
    goDetect() {
      uni.switchTab({ url: '/pages/detect/index' })
    },
  },
}
</script>

<style lang="scss" scoped>
.detail-page {
  min-height: 100vh;
  background: #f4f6f4;
  padding: 24rpx 24rpx 48rpx;
}

.hero {
  background: linear-gradient(160deg, #e9f8ee, #d3f0dd);
  border-radius: 24rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;

  .hero-top {
    display: flex;
    align-items: center;
    justify-content: space-between;

    .site-name {
      flex: 1;
      font-size: 32rpx;
      font-weight: 800;
      color: #123b1f;
      margin-right: 12rpx;
      word-break: break-all;
    }
  }

  .hero-loc {
    margin-top: 10rpx;
    display: flex;
    align-items: center;
    font-size: 25rpx;
    color: #4d6b58;

    .flag {
      font-size: 30rpx;
      margin-right: 8rpx;
    }
  }

  .hero-tags {
    margin-top: 12rpx;
    display: flex;
    flex-wrap: wrap;

    .tag {
      font-size: 21rpx;
      color: #15803d;
      background: #ffffff;
      border-radius: 999rpx;
      padding: 5rpx 16rpx;
      margin: 0 10rpx 8rpx 0;

      &.crop {
        background: #fef3c7;
        color: #7c5a12;
      }

      &.crop-none {
        background: #f1f3f1;
        color: #6b7280;
      }
    }
  }
}

.badge {
  display: flex;
  align-items: center;
  background: #ffffff;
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

.card {
  background: #ffffff;
  border-radius: 24rpx;
  box-shadow: 0 4rpx 24rpx rgba(18, 59, 31, 0.06);
  padding: 22rpx;
  margin-bottom: 20rpx;
}

.card-title {
  font-size: 28rpx;
  font-weight: 800;
  color: #123b1f;
  margin-bottom: 14rpx;
}

.latest {
  .latest-img {
    width: 100%;
    border-radius: 16rpx;
    background: #eef1ee;
  }

  .latest-meta {
    margin-top: 12rpx;

    .lm-line {
      display: block;
      font-size: 22rpx;
      color: #8a958e;
      line-height: 1.8;
    }
  }
}

.empty-img {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 40rpx 20rpx;
  background: #f6f8f6;
  border-radius: 16rpx;

  .ei-icon {
    font-size: 40rpx;
  }

  .ei-text {
    margin-top: 10rpx;
    font-size: 23rpx;
    color: #8a958e;
    text-align: center;
    line-height: 1.7;
  }
}

.official-btn {
  width: 100%;
  margin-top: 16rpx;
  height: 80rpx;
  line-height: 80rpx;
  font-size: 27rpx;
}

.row {
  display: flex;
  align-items: flex-start;
  padding: 9rpx 0;

  .k {
    width: 180rpx;
    font-size: 23rpx;
    color: #8a958e;
    flex-shrink: 0;
  }

  .v {
    flex: 1;
    font-size: 24rpx;
    color: #24332a;
    word-break: break-all;
  }
}

.desc {
  margin-top: 12rpx;
  padding: 14rpx 16rpx;
  background: #f6f8f6;
  border-radius: 12rpx;
  font-size: 22rpx;
  color: #52625a;
  line-height: 1.75;
}

.source-row {
  display: flex;
  align-items: center;
  justify-content: space-between;

  .source-name {
    font-size: 25rpx;
    font-weight: 700;
    color: #123b1f;
  }

  .source-license {
    font-size: 20rpx;
    color: #15803d;
    background: #dcfce7;
    border-radius: 999rpx;
    padding: 4rpx 14rpx;
  }
}

.source-note {
  display: block;
  margin-top: 10rpx;
  font-size: 21rpx;
  color: #8a958e;
  line-height: 1.7;
}

.source-links {
  margin-top: 14rpx;
  display: flex;

  .link-btn {
    flex: 1;
    text-align: center;
    font-size: 24rpx;
    font-weight: 600;
    color: #ffffff;
    background: linear-gradient(135deg, #22c55e, #16a34a);
    border-radius: 999rpx;
    padding: 13rpx 0;
    margin-right: 14rpx;

    &.ghost {
      background: #ffffff;
      color: #16a34a;
      border: 2rpx solid #16a34a;
      margin-right: 0;
    }
  }
}

.range-chips {
  display: flex;
  flex-wrap: wrap;

  .range-chip {
    font-size: 22rpx;
    color: #52625a;
    background: #f2f4f2;
    border-radius: 999rpx;
    padding: 7rpx 22rpx;
    margin: 0 12rpx 10rpx 0;

    &.active {
      background: #16a34a;
      color: #ffffff;
      font-weight: 700;
    }
  }
}

.custom-range {
  display: flex;
  align-items: center;
  margin: 6rpx 0 12rpx;

  .date-box {
    font-size: 22rpx;
    color: #24332a;
    background: #f6f8f6;
    border-radius: 10rpx;
    padding: 10rpx 16rpx;
  }

  .range-sep {
    font-size: 22rpx;
    color: #8a958e;
    margin: 0 10rpx;
  }

  .range-go {
    margin-left: auto;
    font-size: 23rpx;
    color: #ffffff;
    background: #16a34a;
    border-radius: 999rpx;
    padding: 9rpx 26rpx;
  }
}

.history-info {
  font-size: 21rpx;
  color: #8a958e;
  margin-bottom: 10rpx;
}

.timeline {
  .tl-item {
    display: flex;

    .tl-dot-col {
      width: 28rpx;
      display: flex;
      flex-direction: column;
      align-items: center;

      .tl-dot {
        width: 14rpx;
        height: 14rpx;
        border-radius: 50%;
        background: #16a34a;
        margin-top: 8rpx;
      }

      .tl-line {
        flex: 1;
        width: 2rpx;
        background: #d8e6dc;
        margin: 4rpx 0;
      }
    }

    .tl-body {
      flex: 1;
      padding: 0 0 18rpx 12rpx;

      .tl-date {
        display: block;
        font-size: 22rpx;
        color: #52625a;
        margin-bottom: 8rpx;
      }

      .tl-img {
        width: 100%;
        border-radius: 12rpx;
        background: #eef1ee;
      }
    }
  }
}

.hist-warn {
  font-size: 21rpx;
  color: #b45309;
  background: #fffbeb;
  border-radius: 10rpx;
  padding: 10rpx 14rpx;
  line-height: 1.7;
  margin-bottom: 10rpx;
}

.tl-more {
  text-align: center;
  font-size: 23rpx;
  color: #16a34a;
  font-weight: 600;
  background: #f0fdf4;
  border-radius: 999rpx;
  padding: 12rpx 0;
  margin-top: 4rpx;
}

.ai-card {
  border: 2rpx dashed #cfe3d4;

  .ai-status {
    display: flex;
    align-items: center;
    background: #f2f4f2;
    border-radius: 999rpx;
    padding: 10rpx 20rpx;

    .ai-dot {
      margin-right: 8rpx;
      font-size: 20rpx;
    }

    .ai-text {
      font-size: 24rpx;
      color: #52625a;
      font-weight: 600;
    }
  }

  .ai-note {
    display: block;
    margin-top: 12rpx;
    font-size: 22rpx;
    color: #b45309;
    background: #fffbeb;
    border-radius: 10rpx;
    padding: 10rpx 16rpx;
  }

  .ai-sub {
    display: block;
    margin-top: 14rpx;
    font-size: 21rpx;
    color: #8a958e;
  }

  .ai-chips {
    margin-top: 10rpx;
    display: flex;
    flex-wrap: wrap;

    .ai-chip {
      margin: 0 10rpx 10rpx 0;
      padding: 6rpx 18rpx;
      border-radius: 999rpx;
      background: #f2f4f2;
      color: #a3ada6;
      font-size: 20rpx;
      border: 1rpx solid #e6eae6;
    }
  }

  .ai-btn {
    margin-top: 12rpx;
    width: 100%;
    background: #f2f4f2;
    color: #a3ada6;
    font-size: 25rpx;
    border-radius: 999rpx;
    height: 74rpx;
    line-height: 74rpx;
    border: none;

    &::after {
      border: none;
    }
  }

  .ai-foot {
    display: block;
    margin-top: 10rpx;
    font-size: 20rpx;
    color: #9aa5a0;
    line-height: 1.7;
  }

  .ai-jump {
    margin-top: 14rpx;
    padding: 13rpx 16rpx;
    background: #f0fdf4;
    border-radius: 12rpx;
    font-size: 22rpx;
    color: #15803d;
    font-weight: 600;
  }
}

.foot {
  padding: 10rpx 20rpx 0;
  text-align: center;

  .foot-line {
    display: block;
    font-size: 20rpx;
    color: #a8b2ab;
    line-height: 1.7;
  }
}
</style>
