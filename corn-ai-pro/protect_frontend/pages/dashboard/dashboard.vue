<template>
  <view class="dash-page">
    <!-- 顶部品牌区 -->
    <view class="dash-header">
      <view class="header-inner">
        <view class="header-top">
          <view class="header-left">
            <text class="dash-title">🌽 玉米卫士 · 数据大屏</text>
            <text class="dash-date">{{ todayStr }} · 智慧农业监测中心</text>
          </view>
          <view class="header-right">
            <view class="status-chip" :class="healthStatus.cls">
              <text class="status-dot"></text>
              <text class="status-text">{{ healthStatus.text }}</text>
            </view>
          </view>
        </view>
      </view>
    </view>

    <MusicFloat />

    <view class="dash-body">
      <!-- 统计卡片 -->
      <view class="stats-grid">
        <view class="stat-card" v-for="s in stats" :key="s.label">
          <view class="stat-icon" :style="{ background: s.bg }">{{ s.icon }}</view>
          <view class="stat-info">
            <text class="stat-value">{{ s.value }}</text>
            <text class="stat-label">{{ s.label }}</text>
          </view>
        </view>
      </view>

      <!-- 近7日趋势 -->
      <view class="card chart-card">
        <view class="section-title">📈 近 7 日检测趋势</view>
        <view class="bar-chart">
          <view v-for="(d, i) in trend" :key="i" class="bar-col">
            <text class="bar-count">{{ d.count > 0 ? d.count : '' }}</text>
            <view class="bar-area">
              <view
                class="bar"
                :style="{ height: barHeight(d.count) + '%' }"
              ></view>
            </view>
            <text class="bar-date">{{ d.date }}</text>
          </view>
        </view>
      </view>

      <!-- 等级分布 + 病害排行 -->
      <view class="two-col">
        <view class="card half-card">
          <view class="section-title">🔎 病害等级</view>
          <view class="level-list">
            <view v-for="lv in levels" :key="lv.label" class="level-row">
              <text class="level-label">{{ lv.label }}</text>
              <view class="level-track">
                <view class="level-fill" :style="{ width: levelPct(lv.key) + '%', background: lv.color }"></view>
              </view>
              <text class="level-num">{{ levelCount(lv.key) }}</text>
            </view>
          </view>
        </view>

        <view class="card half-card">
          <view class="section-title">🏆 病害排行</view>
          <view v-if="topDiseases.length" class="rank-list">
            <view v-for="(item, i) in topDiseases" :key="i" class="rank-row">
              <view class="rank-badge" :class="'rank-' + (i + 1)">{{ i + 1 }}</view>
              <text class="rank-name">{{ item.name }}</text>
              <text class="rank-count">{{ item.count }} 处</text>
            </view>
          </view>
          <view v-else class="mini-empty">暂无数据，快去检测吧</view>
        </view>
      </view>

      <!-- 快捷入口 -->
      <view class="section-title entry-title">⚡ 快捷功能</view>
      <view class="quick-grid">
        <view v-for="q in quickEntries" :key="q.key" class="quick-item" @click="goQuick(q)">
          <view class="quick-icon" :style="{ background: q.bg }">{{ q.icon }}</view>
          <text class="quick-name">{{ q.name }}</text>
        </view>
      </view>

      <view class="foot-note">玉米病害智能诊断系统</view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import MusicFloat from '@/components/MusicFloat/MusicFloat.vue'
import { getDashboardStats, getHealth } from '@/services/api/index.js'
import { appStore } from '@/stores/app.js'

const statsData = ref(null)
const healthStatus = ref({ text: '连接中', cls: 'pending' })

const todayStr = ref('')
const stats = computed(() => {
  const d = statsData.value || {}
  return [
    { icon: '🔬', label: '累计检测', value: d.total_detects ?? '--', bg: '#E3EEDB' },
    { icon: '📅', label: '今日检测', value: d.today_detects ?? '--', bg: '#EFEBCF' },
    { icon: '⭐', label: '收藏方案', value: d.total_favorites ?? '--', bg: '#E7EEF6' },
    { icon: '🌾', label: '病害种类', value: d.supported_diseases ?? '--', bg: '#DCF0EC' },
  ]
})
const trend = computed(() => statsData.value?.daily_trend || [])
const levels = [
  { key: '健康', label: '健康', color: '#6C8450' },
  { key: '正常', label: '正常', color: '#6C8450' },
  { key: '轻度', label: '轻度', color: '#9A9A45' },
  { key: '中度', label: '中度', color: '#C0853C' },
  { key: '重度', label: '重度', color: '#C0504D' },
]
const topDiseases = computed(() => statsData.value?.top_diseases || [])

const quickEntries = [
  { key: 'detect', icon: '🔍', name: '一键检测', bg: '#E3EEDB' },
  { key: 'batch', icon: '🗂️', name: '批量检测', bg: '#E3EEDB' },
  { key: 'knowledge', icon: '📚', name: '病害百科', bg: '#DCF0EC' },
  { key: 'mall', icon: '🛒', name: '农资商城', bg: '#EFEBCF' },
  { key: 'map', icon: '🗺️', name: '附近站点', bg: '#E7EEF6' },
  { key: 'favorites', icon: '⭐', name: '收藏方案', bg: '#F6E3E1' },
]

const maxTrend = computed(() => Math.max(1, ...trend.value.map((d) => d.count || 0)))
const barHeight = (count) => Math.max(4, Math.round((count / maxTrend.value) * 100))
const levelTotal = computed(() => {
  const d = statsData.value?.level_dist || {}
  return Object.values(d).reduce((a, b) => a + b, 0)
})
const levelCount = (key) => (statsData.value?.level_dist || {})[key] || 0
const levelPct = (key) => {
  if (!levelTotal.value) return 0
  return Math.round((levelCount(key) / levelTotal.value) * 100)
}

const goQuick = (q) => {
  const map = {
    detect: '/pages/index/index',
    batch: '/pages/batch/batch',
    knowledge: '/pages/knowledge/knowledge',
    mall: '/pages/mall/mall',
    map: '/pages/map/map',
    favorites: '/pages/favorites/favorites',
  }
  const url = map[q.key]
  if (q.key === 'detect') {
    uni.switchTab({ url })
    return
  }
  uni.navigateTo({ url })
}

const load = async () => {
  const now = new Date()
  todayStr.value = `${now.getMonth() + 1}月${now.getDate()}日 ${['周日','周一','周二','周三','周四','周五','周六'][now.getDay()]}`
  try {
    const data = await getDashboardStats()
    statsData.value = data
  } catch (e) {
    statsData.value = null
  }
  try {
    const data = await getHealth()
    appStore.health = data
    const parts = []
    if (data.model) parts.push('模型在线')
    if (data.ollama) parts.push('AI 在线')
    healthStatus.value = {
      text: parts.length ? parts.join(' · ') : '服务在线',
      cls: 'online',
    }
  } catch (e) {
    healthStatus.value = { text: '后端未连接', cls: 'offline' }
  }
}

onShow(load)
onMounted(() => {})
</script>

<style lang="scss" scoped>
.dash-page {
  min-height: 100vh;
  background: $bg-page;
  padding-bottom: 60rpx;
}

/* ========== 顶部 ========== */
.dash-header {
  background: $gradient-header;
  border-radius: 0 0 48rpx 48rpx;
  padding: calc(var(--status-bar-height, 20px) + 28rpx) 32rpx 40rpx;
  box-shadow: $shadow-lg;
  position: relative;
  overflow: hidden;
}
.dash-header::after {
  content: '';
  position: absolute;
  right: -120rpx;
  top: -120rpx;
  width: 360rpx;
  height: 360rpx;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.12), transparent 70%);
}
.header-inner {
  position: relative;
  z-index: 1;
}
.header-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}
.dash-title {
  display: block;
  font-size: 42rpx;
  font-weight: 800;
  color: #fff;
  letter-spacing: 2rpx;
}
.dash-date {
  display: block;
  margin-top: 12rpx;
  font-size: 24rpx;
  color: rgba(255, 255, 255, 0.78);
}
.status-chip {
  display: inline-flex;
  align-items: center;
  gap: 10rpx;
  padding: 10rpx 20rpx;
  border-radius: $radius-full;
  font-size: 22rpx;
  background: rgba(255, 255, 255, 0.18);
}
.status-dot {
  width: 14rpx;
  height: 14rpx;
  border-radius: 50%;
  background: #B3B35A;
}
.status-chip.online .status-dot { background: #8FA873; }
.status-chip.offline .status-dot { background: #C0504D; }
.status-text {
  color: #fff;
  font-weight: 500;
}

/* ========== 主体 ========== */
.dash-body {
  padding: 24rpx;
  max-width: 760px;
  margin: 0 auto;
  width: 100%;
  box-sizing: border-box;
}

/* 统计卡片 */
.stats-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 20rpx;
  margin-bottom: 24rpx;
}
.stat-card {
  width: calc((100% - 20rpx) / 2);
  background: #fff;
  border-radius: $radius-md;
  padding: 24rpx;
  display: flex;
  align-items: center;
  gap: 20rpx;
  box-shadow: $shadow-sm;
  box-sizing: border-box;
}
.stat-icon {
  width: 84rpx;
  height: 84rpx;
  border-radius: 22rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 42rpx;
  flex-shrink: 0;
}
.stat-info {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}
.stat-value {
  font-size: $font-xl;
  font-weight: 800;
  color: $text-primary;
}
.stat-label {
  font-size: $font-sm;
  color: $text-muted;
}

/* 图表卡片 */
.chart-card {
  margin-bottom: 24rpx;
}
.bar-chart {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  height: 260rpx;
  padding-top: 20rpx;
}
.bar-col {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  height: 100%;
  gap: 10rpx;
}
.bar-count {
  font-size: $font-xs;
  color: $brand;
  font-weight: 700;
  min-height: 28rpx;
}
.bar-area {
  width: 36rpx;
  height: 180rpx;
  display: flex;
  align-items: flex-end;
  background: rgba(108, 132, 80, 0.08);
  border-radius: 12rpx;
  overflow: hidden;
}
.bar {
  width: 100%;
  background: $gradient-primary;
  border-radius: 12rpx;
  transition: height 0.5s ease;
}
.bar-date {
  font-size: $font-xs;
  color: $text-muted;
}

/* 双栏 */
.two-col {
  display: flex;
  gap: 20rpx;
  margin-bottom: 24rpx;
}
.half-card {
  flex: 1;
  width: 0;
}
.level-list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}
.level-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
}
.level-label {
  width: 60rpx;
  font-size: $font-sm;
  color: $text-secondary;
}
.level-track {
  flex: 1;
  height: 14rpx;
  background: rgba(47, 59, 42, 0.07);
  border-radius: 7rpx;
  overflow: hidden;
}
.level-fill {
  height: 100%;
  border-radius: 7rpx;
  transition: width 0.5s ease;
}
.level-num {
  width: 40rpx;
  text-align: right;
  font-size: $font-sm;
  color: $text-primary;
  font-weight: 700;
}

/* 排行 */
.rank-list {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
}
.rank-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
}
.rank-badge {
  width: 40rpx;
  height: 40rpx;
  border-radius: 12rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: $font-sm;
  font-weight: 800;
  color: #fff;
  flex-shrink: 0;
}
.rank-1 { background: $gradient-gold; }
.rank-2 { background: #A3B098; }
.rank-3 { background: #C8A88A; }
.rank-row:nth-child(n + 4) .rank-badge { background: #DCEAD0; color: #4C6138; }
.rank-name {
  flex: 1;
  font-size: $font-sm;
  color: $text-primary;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
.rank-count {
  font-size: $font-sm;
  color: $brand;
  font-weight: 700;
}
.mini-empty {
  font-size: $font-sm;
  color: $text-muted;
  text-align: center;
  padding: 40rpx 0;
}

/* 快捷入口 */
.entry-title {
  margin-top: 8rpx;
}
.quick-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 20rpx;
}
.quick-item {
  width: calc((100% - 60rpx) / 4);
  background: #fff;
  border-radius: $radius-md;
  padding: 24rpx 0 20rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12rpx;
  box-shadow: $shadow-sm;
}
.quick-item:active {
  transform: scale(0.94);
}
.quick-icon {
  width: 80rpx;
  height: 80rpx;
  border-radius: 22rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40rpx;
}
.quick-name {
  font-size: $font-sm;
  color: $text-primary;
  font-weight: 600;
}

.foot-note {
  margin-top: 48rpx;
  text-align: center;
  font-size: $font-sm;
  color: $text-muted;
}
</style>
