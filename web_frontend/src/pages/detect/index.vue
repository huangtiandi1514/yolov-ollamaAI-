<template>
  <view class="detect-page">
    <view class="switch-bar">
      <view class="sb-item" @click="goMonitor">🌍 农田监测</view>
      <view class="sb-item active">🔬 AI 检测</view>
    </view>
    <!-- 上传区 -->
    <view class="card upload-card" @click="chooseImage">
      <image v-if="preview" class="preview" :src="preview" mode="widthFix" />
      <view v-else class="upload-placeholder">
        <text class="up-icon">🌽</text>
        <text class="up-text">点击上传玉米叶片图片</text>
        <text class="up-sub">相机拍摄或相册选择，AI 识别病害并生成诊断报告</text>
      </view>
      <view v-if="preview" class="rechoose">重新选择图片</view>
    </view>

    <button class="btn-primary detect-btn" :disabled="detecting" @click="doDetect">
      {{ detecting ? '⏳ AI 检测中...' : '🔍 开始 AI 检测' }}
    </button>

    <!-- 检测结果 -->
    <view v-if="result" class="card result-card">
      <view class="result-head">
        <view class="result-left">
          <text class="result-title">检测结果</text>
          <text class="level-badge" :class="'lv-' + result.level">{{ result.level }}</text>
        </view>
        <view class="fav-btn" :class="{ active: result.favorite }" @click="toggleFav">
          <text class="fav-star">{{ result.favorite ? '⭐' : '☆' }}</text>
          <text>{{ result.favorite ? '已收藏' : '收藏' }}</text>
        </view>
      </view>
      <image class="annotated" :src="resolveUrl(result.annotated)" mode="widthFix" />
      <view class="risk-row">
        <text class="risk-label">风险指数</text>
        <view class="risk-track">
          <view class="risk-fill" :style="{ width: result.risk + '%', background: riskColor }"></view>
        </view>
        <text class="risk-num">{{ result.risk }}/100</text>
      </view>
      <view class="counts" v-if="result.counts">
        <text class="count-chip" v-for="(v, k) in result.counts" :key="k">{{ k }} × {{ v }}</text>
      </view>
      <view class="dets" v-if="result.detections && result.detections.length">
        <view class="det-item" v-for="(d, i) in result.detections" :key="i">
          <text class="det-name">{{ d.class }}</text>
          <view class="conf-track">
            <view class="conf-fill" :style="{ width: (d.confidence * 100) + '%' }"></view>
          </view>
          <text class="conf-num">{{ (d.confidence * 100).toFixed(0) }}%</text>
        </view>
      </view>
      <view v-if="result.total === 0" class="healthy-tip">✅ 未检测到玉米病害，植株状态正常。</view>
    </view>

    <!-- AI 报告 -->
    <view v-if="result" class="card report-card">
      <view class="report-title">🤖 AI 专家诊断报告</view>
      <text class="report-text" user-select>{{ result.report }}</text>
    </view>

    <!-- 历史记录 -->
    <view class="section-title">
      <view class="title-left"><view class="bar"></view>我的检测记录</view>
    </view>
    <view class="tabs">
      <view class="tab" :class="{ active: tab === 'all' }" @click="switchTab('all')">全部</view>
      <view class="tab" :class="{ active: tab === 'fav' }" @click="switchTab('fav')">⭐ 我的收藏</view>
    </view>
    <view class="card history-card" v-for="r in records" :key="r.id" @click="openRecord(r)">
      <image class="his-img" :src="resolveUrl(r.annotated)" mode="aspectFill" />
      <view class="his-info">
        <view class="his-row">
          <text class="his-level" :class="'lv-' + r.level">{{ r.level }}</text>
          <text v-if="r.favorite" class="his-star">⭐</text>
        </view>
        <text class="his-summary" v-if="recordSummary(r)">{{ recordSummary(r) }}</text>
        <text class="his-time">{{ r.created_at }}</text>
      </view>
      <view class="his-actions">
        <text class="his-fav" @click.stop="toggleRecordFav(r)">{{ r.favorite ? '取消收藏' : '收藏' }}</text>
        <text class="his-del" @click.stop="removeRecord(r)">删除</text>
      </view>
    </view>
    <StateBox v-if="loadingRecords" type="loading" />
    <StateBox v-else-if="!records.length" type="empty" text="还没有检测记录，上传叶片图片开始检测吧" />
    <view v-if="finished && records.length" class="load-tip">— 没有更多了 —</view>

    <view class="footer-tip">基于 YOLO 玉米病害识别模型 · AI 诊断由本地大模型生成</view>
  </view>
</template>

<script>
import { aiDetect, deleteAiRecord, getAiRecords, toggleFavoriteAiRecord } from '@/api/ai'
import { resolveUrl } from '@/utils/format'
import StateBox from '@/components/StateBox.vue'

export default {
  components: { StateBox },
  data() {
    return {
      preview: '',
      detecting: false,
      result: null,
      tab: 'all',
      records: [],
      page: 1,
      pageSize: 10,
      loadingRecords: false,
      finished: false,
    }
  },
  computed: {
    riskColor() {
      const r = this.result ? this.result.risk : 0
      if (r <= 0) return '#22c55e'
      if (r <= 30) return '#f59e0b'
      if (r <= 60) return '#f97316'
      return '#ef4444'
    },
  },
  onShow() {
    if (this.requireLogin()) {
      this.loadRecords(true)
    }
  },
  onReachBottom() {
    this.loadMore()
  },
  methods: {
    goMonitor() {
      uni.navigateTo({ url: '/pages/cameras/index' })
    },
    resolveUrl,
    recordSummary(r) {
      try {
        const obj = JSON.parse(r.summary || '{}')
        const counts = obj.counts || {}
        const parts = Object.keys(counts).map((k) => k + ' × ' + counts[k])
        return parts.join('　') || '未检测到病害'
      } catch (e) {
        return ''
      }
    },
    requireLogin() {
      if (!uni.getStorageSync('token')) {
        uni.showToast({ title: '请先登录', icon: 'none' })
        setTimeout(() => uni.navigateTo({ url: '/pages/login/login' }), 600)
        return false
      }
      return true
    },
    chooseImage() {
      if (!this.requireLogin()) return
      uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType: ['album', 'camera'],
        success: (res) => {
          this.preview = res.tempFilePaths[0]
          this.result = null
        },
      })
    },
    async doDetect() {
      if (!this.requireLogin()) return
      if (!this.preview) {
        uni.showToast({ title: '请先上传图片', icon: 'none' })
        return
      }
      this.detecting = true
      uni.showLoading({ title: 'AI 检测中...', mask: true })
      try {
        const data = await aiDetect(this.preview)
        this.result = data
        uni.hideLoading()
        uni.showToast({ title: '检测完成', icon: 'success' })
        this.loadRecords(true)
      } catch (e) {
        uni.hideLoading()
      } finally {
        this.detecting = false
      }
    },
    async toggleFav() {
      if (!this.result || !this.result.id) return
      try {
        const data = await toggleFavoriteAiRecord(this.result.id)
        this.result.favorite = data.favorited
        uni.showToast({ title: data.favorited ? '已收藏' : '已取消收藏', icon: 'none' })
        this.loadRecords(true)
      } catch (e) {}
    },
    switchTab(t) {
      if (this.tab === t) return
      this.tab = t
      this.loadRecords(true)
    },
    async loadRecords(reset) {
      if (reset) {
        this.page = 1
        this.finished = false
      }
      this.loadingRecords = true
      try {
        const data = await getAiRecords({
          page: this.page,
          page_size: this.pageSize,
          favorite: this.tab === 'fav' ? 1 : '',
        })
        const items = data.list || []
        this.records = reset ? items : this.records.concat(items)
        this.finished = !data.has_more
        this.page = (data.page || this.page) + 1
      } catch (e) {
      } finally {
        this.loadingRecords = false
      }
    },
    loadMore() {
      if (this.loadingRecords || this.finished) return
      this.loadRecords(false)
    },
    async openRecord(r) {
      try {
        const data = await getAiRecord(r.id)
        this.result = data
        uni.pageScrollTo({ scrollTop: 0, duration: 200 })
      } catch (e) {}
    },
    async toggleRecordFav(r) {
      try {
        const data = await toggleFavoriteAiRecord(r.id)
        r.favorite = data.favorited
        uni.showToast({ title: data.favorited ? '已收藏' : '已取消收藏', icon: 'none' })
        if (this.tab === 'fav' && !data.favorited) {
          this.records = this.records.filter((x) => x.id !== r.id)
        }
        if (this.result && this.result.id === r.id) {
          this.result.favorite = data.favorited
        }
      } catch (e) {}
    },
    removeRecord(r) {
      uni.showModal({
        title: '提示',
        content: '确定删除这条检测记录吗？',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await deleteAiRecord(r.id)
            this.records = this.records.filter((x) => x.id !== r.id)
            if (this.result && this.result.id === r.id) this.result = null
            uni.showToast({ title: '已删除', icon: 'success' })
          } catch (e) {}
        },
      })
    },
  },
}
</script>

<style lang="scss" scoped>
.switch-bar {
  display: flex;
  background: #f4f6f4;
  padding: 0 4rpx 12rpx;

  .sb-item {
    flex: 1;
    text-align: center;
    font-size: 25rpx;
    color: #52625a;
    padding: 14rpx 0;
    border-radius: 999rpx;
    background: #ffffff;
    margin: 0 6rpx;

    &.active {
      background: #16a34a;
      color: #ffffff;
      font-weight: 700;
    }
  }
}

.detect-page {
  padding: 16rpx 16rpx 48rpx;
}

.upload-card {
  padding: 0;
  overflow: hidden;

  .preview {
    width: 100%;
    max-width: 460rpx;
    margin: 0 auto;
    display: block;
    background: #f3f6f3;
  }

  .upload-placeholder {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 40rpx 24rpx;
    background: linear-gradient(160deg, #e9f8ee, #f0fdf4);

    .up-icon {
      font-size: 56rpx;
    }

    .up-text {
      margin-top: 12rpx;
      font-size: 26rpx;
      font-weight: 700;
      color: #123b1f;
    }

    .up-sub {
      margin-top: 6rpx;
      font-size: 22rpx;
      color: #6f8175;
    }
  }

  .rechoose {
    text-align: center;
    padding: 10rpx;
    font-size: 22rpx;
    color: #16a34a;
    border-top: 1rpx solid #eef1ee;
  }
}

.detect-btn {
  width: 100%;
  height: 80rpx;
  line-height: 80rpx;
  font-size: 28rpx;
  margin: 16rpx 0;
}

.result-card {
  .result-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12rpx;

    .result-left {
      display: flex;
      align-items: center;

      .result-title {
        font-size: 28rpx;
        font-weight: 800;
        color: #123b1f;
        margin-right: 14rpx;
      }
    }
  }

  .fav-btn {
    display: flex;
    align-items: center;
    padding: 6rpx 18rpx;
    border-radius: 999rpx;
    border: 2rpx solid #f59e0b;
    color: #b45309;
    font-size: 22rpx;
    font-weight: 600;
    background: #fffbeb;

    .fav-star {
      margin-right: 4rpx;
      font-size: 24rpx;
    }

    &.active {
      background: #f59e0b;
      color: #fff;
      border-color: #f59e0b;
    }
  }

  .annotated {
    width: 100%;
    max-width: 460rpx;
    margin: 0 auto;
    border-radius: 12rpx;
    background: #f3f6f3;
  }

  .risk-row {
    display: flex;
    align-items: center;
    margin-top: 12rpx;

    .risk-label {
      font-size: 22rpx;
      color: #52625a;
      width: 100rpx;
    }

    .risk-track {
      flex: 1;
      height: 16rpx;
      background: #eef1ee;
      border-radius: 8rpx;
      overflow: hidden;

      .risk-fill {
        height: 100%;
        border-radius: 8rpx;
        transition: width 0.4s;
      }
    }

    .risk-num {
      margin-left: 12rpx;
      font-size: 24rpx;
      font-weight: 700;
      color: #24332a;
    }
  }

  .counts {
    margin-top: 10rpx;
    display: flex;
    flex-wrap: wrap;

    .count-chip {
      margin: 0 10rpx 8rpx 0;
      padding: 4rpx 16rpx;
      border-radius: 999rpx;
      background: #dcfce7;
      color: #15803d;
      font-size: 22rpx;
      font-weight: 600;
    }
  }

  .dets {
    margin-top: 6rpx;

    .det-item {
      display: flex;
      align-items: center;
      padding: 6rpx 0;

      .det-name {
        width: 150rpx;
        font-size: 24rpx;
        color: #24332a;
      }

      .conf-track {
        flex: 1;
        height: 12rpx;
        background: #eef1ee;
        border-radius: 6rpx;
        overflow: hidden;

        .conf-fill {
          height: 100%;
          background: linear-gradient(90deg, #22c55e, #16a34a);
          border-radius: 6rpx;
        }
      }

      .conf-num {
        margin-left: 12rpx;
        font-size: 22rpx;
        color: #16a34a;
        font-weight: 700;
        width: 70rpx;
        text-align: right;
      }
    }
  }

  .healthy-tip {
    margin-top: 16rpx;
    padding: 16rpx 20rpx;
    background: #f0fdf4;
    border-radius: 12rpx;
    font-size: 26rpx;
    color: #15803d;
  }
}

.report-card {
  .report-title {
    font-size: 26rpx;
    font-weight: 800;
    color: #123b1f;
    margin-bottom: 10rpx;
  }

  .report-text {
    font-size: 24rpx;
    color: #405044;
    line-height: 1.7;
    white-space: pre-wrap;
    word-break: break-all;
  }
}

.tabs {
  display: flex;
  margin-bottom: 12rpx;

  .tab {
    margin-right: 16rpx;
    padding: 6rpx 22rpx;
    border-radius: 999rpx;
    background: #eef1ee;
    color: #52625a;
    font-size: 24rpx;

    &.active {
      background: #16a34a;
      color: #fff;
      font-weight: 700;
    }
  }
}

.history-card {
  display: flex;
  align-items: center;
  padding: 16rpx;

  .his-img {
    width: 96rpx;
    height: 72rpx;
    border-radius: 12rpx;
    background: #f3f6f3;
    flex-shrink: 0;
  }

  .his-info {
    flex: 1;
    margin-left: 20rpx;
    display: flex;
    flex-direction: column;

    .his-row {
      display: flex;
      align-items: center;

      .his-star {
        margin-left: 10rpx;
        font-size: 26rpx;
      }
    }

    .his-summary {
      font-size: 24rpx;
      color: #15803d;
      margin-top: 6rpx;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      max-width: 320rpx;
    }

    .his-time {
      font-size: 22rpx;
      color: #9aa5a0;
      margin-top: 6rpx;
    }
  }

  .his-actions {
    display: flex;
    flex-direction: column;
    align-items: flex-end;

    .his-fav {
      font-size: 22rpx;
      color: #f59e0b;
      padding: 4rpx 0;
    }

    .his-del {
      font-size: 22rpx;
      color: #ef4444;
      padding: 4rpx 0;
    }
  }
}

.level-badge,
.his-level {
  padding: 4rpx 20rpx;
  border-radius: 999rpx;
  font-size: 24rpx;
  font-weight: 700;

  &.lv-正常 {
    background: #dcfce7;
    color: #15803d;
  }

  &.lv-轻度 {
    background: #fef3c7;
    color: #b45309;
  }

  &.lv-中度 {
    background: #ffedd5;
    color: #c2410c;
  }

  &.lv-重度 {
    background: #fee2e2;
    color: #b91c1c;
  }
}

.load-tip {
  text-align: center;
  color: #b3bdb6;
  font-size: 24rpx;
  padding: 20rpx 0;
}

.footer-tip {
  text-align: center;
  color: #b3bdb6;
  font-size: 22rpx;
  padding: 30rpx 0 10rpx;
}
</style>
