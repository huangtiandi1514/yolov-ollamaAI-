<template>
  <view class="page home-page">
    <!-- 顶部品牌区 -->
    <view class="home-header">
      <view class="header-inner">
        <view class="header-top">
          <view class="header-left">
            <text class="hello">🌽 你好，农技员</text>
            <text class="subtitle">玉米病害智能检测与防治助手</text>
          </view>
          <view class="header-right">
            <view class="status-chip" :class="healthStatus.cls">
              <text class="status-dot"></text>
              <text class="status-text">{{ healthStatus.text }}</text>
            </view>
          </view>
        </view>

        <!-- 功能入口 -->
        <view class="entry-grid">
          <view
            v-for="entry in HOME_ENTRIES"
            :key="entry.key"
            class="entry-item"
            @click="onEntry(entry.key)"
          >
            <view class="entry-icon" :style="{ background: entry.bg }">{{ entry.icon }}</view>
            <view class="entry-info">
              <text class="entry-name">{{ entry.name }}</text>
              <text class="entry-desc">{{ entry.desc }}</text>
            </view>
          </view>
        </view>
      </view>
    </view>

    <MusicFloat />

    <view class="page-pad">
      <!-- 数据总览 -->
      <view class="stats-card">
        <view class="stat-cell" v-for="s in stats" :key="s.label">
          <text class="stat-value" :style="{ color: s.color }">{{ s.value }}</text>
          <text class="stat-label">{{ s.label }}</text>
        </view>
      </view>

      <!-- 检测卡片 -->
      <view class="card detect-card">
        <view class="section-title">图片检测</view>

        <!-- 上传区 -->
        <view class="upload-box" @click="chooseImage">
          <image v-if="selectedImg" :src="selectedImg" class="preview-img" mode="aspectFill" />
          <view v-else class="upload-placeholder">
            <view class="upload-icon-wrap"><text class="upload-icon">📷</text></view>
            <text class="upload-text">点击上传或拍摄玉米叶片图片</text>
            <text class="upload-tip">支持相册选取 / 现场拍照</text>
          </view>
          <view v-if="selectedImg" class="re-choose">
            <text>重新选择</text>
          </view>
        </view>

        <!-- 置信度 -->
        <view class="conf-box">
          <view class="conf-header">
            <text class="conf-label">置信度阈值</text>
            <text class="conf-value">{{ Math.round(confValue * 100) }}%</text>
          </view>
          <slider
            :value="Math.round(confValue * 100)"
            :min="10"
            :max="90"
            :step="5"
            @change="onConfChange"
            activeColor="#6C8450"
            backgroundColor="#E2EADB"
            block-size="20"
          />
          <view class="slider-tips">数值越高，AI 判定病害的标准越严格</view>
        </view>

        <!-- 检测按钮 -->
        <button
          class="btn btn-primary detect-btn"
          :disabled="!selectedImg || loading"
          @click="startDetect"
        >
          <text class="detect-btn-text">{{ loading ? 'AI 检测中...' : '🔍 一键检测 + AI 诊断' }}</text>
        </button>
      </view>

      <!-- 检测结果 -->
      <view v-if="detectResult" class="card result-card">
        <!-- 风险横幅 -->
        <view class="risk-banner" :style="{ background: riskLevel.bg }">
          <view class="risk-main">
            <text class="risk-icon">{{ riskLevel.icon }}</text>
            <view class="risk-info">
              <text class="risk-level" :style="{ color: riskLevel.color }">病害等级：{{ detectResult.level }}</text>
              <text class="risk-desc" :style="{ color: riskLevel.color }">{{ riskDesc }}</text>
            </view>
          </view>
          <view class="risk-gauge">
            <view class="gauge-ring" :style="{ borderColor: riskLevel.color }">
              <text class="gauge-value" :style="{ color: riskLevel.color }">{{ detectResult.risk }}</text>
            </view>
          </view>
        </view>

        <!-- 检测时间与位置 -->
        <view class="loc-line" v-if="detectResult">
          <text class="loc-line-icon">🕐</text>
          <text class="loc-line-text">{{ detectTime }}<template v-if="locText"> · 📍 {{ locText }}</template></text>
        </view>

        <!-- 风险进度条 -->
        <view class="risk-progress">
          <view class="progress-track">
            <view
              class="progress-fill"
              :style="{ width: detectResult.risk + '%', background: riskLevel.color }"
            ></view>
          </view>
          <view class="progress-scale">
            <text>0</text>
            <text>50</text>
            <text>100</text>
          </view>
        </view>

        <!-- 检测明细 -->
        <view class="result-section">
          <view class="result-section-title">📊 检测结果</view>
          <view v-if="countEntries.length" class="count-pills">
            <CountPill v-for="item in countEntries" :key="item.name" :name="item.name" :count="item.count" />
          </view>
          <view v-else class="normal-text">未检测到玉米病害，植株状态健康 ✅</view>

          <!-- 病害占比进度条 -->
          <view v-if="countEntries.length" class="bar-list">
            <view v-for="item in countEntries" :key="item.name" class="bar-item">
              <view class="bar-head">
                <text class="bar-name">{{ item.name }}</text>
                <text class="bar-pct">{{ percentOf(item.count) }}% · {{ item.count }} 处</text>
              </view>
              <view class="bar-track">
                <view class="bar-fill" :style="{ width: percentOf(item.count) + '%' }"></view>
              </view>
            </view>
          </view>
        </view>

        <!-- AI 诊断 -->
        <view class="result-section report-section">
          <view class="result-section-title">🧑‍⚕️ AI 专业诊断报告</view>
          <text class="report-text">{{ detectResult.report }}</text>
        </view>

        <!-- 操作 -->
        <view class="action-row">
          <button class="btn btn-ghost action-btn" @click="saveReport">⭐ 收藏方案</button>
          <button class="btn btn-gold action-btn" @click="readReport">🔊 语音播报</button>
        </view>
        <button class="btn btn-primary records-btn" @click="goRecords">📋 查看检测记录</button>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import MusicFloat from '@/components/MusicFloat/MusicFloat.vue'
import CountPill from '@/components/CountPill/CountPill.vue'
import { detectDisease, addFavorite, textToSpeech, getHealth, getRecords, getFavorites } from '@/services/api/index.js'
import { HOME_ENTRIES, RISK_LEVELS } from '@/constants/disease.js'
import config from '@/config/index.js'
import { appStore } from '@/stores/app.js'
import { toast, showLoading, hideLoading } from '@/utils/feedback.js'

const selectedImg = ref('')
const confValue = ref(0.25)
const loading = ref(false)
const detectResult = ref(null)
const healthStatus = ref({ text: '连接中', cls: 'pending' })
const recordCount = ref('--')
const favoriteCount = ref('--')

const riskLevel = computed(() => {
  const level = detectResult.value?.level || '正常'
  return RISK_LEVELS[level] || RISK_LEVELS.正常
})
const riskDesc = computed(() => {
  const descriptions = {
    健康: '未发现明显病害，植株状态健康。',
    正常: '未发现明显病害，请继续保持日常巡查。',
    轻度: '发现少量病害迹象，建议及时观察并处理。',
    中度: '病害较明显，建议尽快采取防治措施。',
    重度: '病害情况较重，建议及时进行综合防治。',
  }
  return descriptions[detectResult.value?.level] || descriptions.正常
})
const countEntries = computed(() =>
  Object.entries(detectResult.value?.counts || {}).map(([name, count]) => ({ name, count }))
)

const stats = computed(() => [
  { label: '累计检测', value: recordCount.value, color: '#6C8450' },
  { label: '收藏方案', value: favoriteCount.value, color: '#9A9A45' },
  { label: '支持病害', value: '6', color: '#4F8F86' },
])

const totalDisease = computed(() =>
  detectResult.value?.counts
    ? Object.values(detectResult.value.counts).reduce((a, b) => a + b, 0)
    : 0
)
const percentOf = (count) => {
  if (!totalDisease.value) return 0
  return Math.round((count / totalDisease.value) * 100)
}
// 健康状态检查
onMounted(async () => {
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
  // 统计数量（失败不影响页面）
  try {
    const records = await getRecords()
    recordCount.value = records.length
  } catch (e) { /* ignore */ }
  try {
    const favs = await getFavorites()
    favoriteCount.value = favs.length
  } catch (e) { /* ignore */ }
})

const goTab = (url) => {
  uni.switchTab({ url })
}

const chooseImage = () => {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: (res) => {
      selectedImg.value = res.tempFilePaths[0]
      detectResult.value = null
    },
  })
}

const onConfChange = (e) => {
  confValue.value = e.detail.value / 100
}

const startDetect = async () => {
  if (!selectedImg.value || loading.value) return
  loading.value = true
  try {
    // 实时获取位置（App 端有效；H5/浏览器不支持时自动跳过，不影响检测）
    const location = await getLocation()
    const res = await detectDisease(selectedImg.value, confValue.value, location)
    detectResult.value = res
    detectTime.value = new Date().toLocaleString('zh-CN', { hour12: false })
    const currentCount = Number(recordCount.value)
    recordCount.value = Number.isFinite(currentCount) ? currentCount + 1 : 1
    toast('检测完成')
  } catch (e) {
    console.error('检测失败', e)
    toast(e?.msg || e?.message || '检测失败，请检查网络和后端服务')
  } finally {
    loading.value = false
  }
}

// 获取当前位置（带 3 秒超时保护）
const getLocation = () =>
  new Promise((resolve) => {
    let done = false
    const finish = (v) => {
      if (!done) {
        done = true
        resolve(v)
      }
    }
    try {
      uni.getLocation({
        type: 'gcj02',
        success: (res) => finish({ lng: res.longitude, lat: res.latitude }),
        fail: () => finish(null),
      })
    } catch (e) {
      finish(null)
    }
    setTimeout(() => finish(null), 3000)
  })

const detectTime = ref('')
const locText = computed(() => {
  const l = detectResult.value && detectResult.value.location
  if (!l) return ''
  return l.address || (l.lng + ', ' + l.lat)
})

// 跳转到检测记录页
const goRecords = () => {
  uni.switchTab({ url: '/pages/record/record' })
}

const saveReport = async () => {
  if (!detectResult.value) return
  try {
    await addFavorite('玉米病害防治方案', detectResult.value.report)
    toast('收藏成功', 'success')
  } catch (e) { /* 错误已统一提示 */ }
}

const readReport = async () => {
  if (!detectResult.value?.report) {
    toast('暂无诊断内容可朗读')
    return
  }
  showLoading('生成语音中...')
  try {
    const res = await textToSpeech(detectResult.value.report)
    const audio = uni.createInnerAudioContext()
    audio.src = config.BASE_URL + res.url
    audio.onError(() => toast('语音播放失败'))
    audio.play()
  } catch (e) {
    console.error('语音生成失败', e)
  } finally {
    hideLoading()
  }
}

// 功能入口跳转
const onEntry = (key) => {
  const map = {
    batch: '/pages/batch/batch',
    mall: '/pages/mall/mall',
    favorites: '/pages/favorites/favorites',
    evaluate: '/pages/mine/mine?focus=evaluate',
  }
  const url = map[key]
  if (!url) return
  if (key === 'evaluate') {
    uni.switchTab({ url: '/pages/mine/mine' })
    return
  }
  uni.navigateTo({ url })
}
</script>

<style lang="scss" scoped>
.home-page {
  background: $bg-page;
}

/* ========== 顶部品牌区 ========== */
.home-header {
  background: $gradient-header;
  border-radius: 0 0 48rpx 48rpx;
  padding: calc(var(--status-bar-height, 20px) + 24rpx) 32rpx 40rpx;
  box-shadow: $shadow-lg;
  position: relative;
  overflow: hidden;
}
.home-header::after {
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
.hello {
  display: block;
  font-size: 40rpx;
  font-weight: 800;
  color: #fff;
}
.subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 24rpx;
  color: rgba(255, 255, 255, 0.75);
}
.status-chip {
  display: inline-flex;
  align-items: center;
  gap: 10rpx;
  padding: 10rpx 20rpx;
  border-radius: $radius-full;
  font-size: 22rpx;
  background: rgba(255, 255, 255, 0.18);
  backdrop-filter: blur(8px);
}
.status-dot {
  width: 14rpx;
  height: 14rpx;
  border-radius: 50%;
  background: #B3B35A;
}
.status-chip.online .status-dot { background: #8FA873; }
.status-chip.offline .status-dot { background: #f87171; }
.status-text {
  color: #fff;
  font-weight: 500;
}

/* 功能入口 */
.entry-grid {
  margin-top: 32rpx;
  display: flex;
  justify-content: space-between;
  gap: 16rpx;
}
.entry-item {
  flex: 1;
  background: rgba(255, 255, 255, 0.14);
  border: 2rpx solid rgba(255, 255, 255, 0.18);
  border-radius: $radius-md;
  padding: 20rpx 12rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12rpx;
  transition: transform 0.15s ease;
  backdrop-filter: blur(6px);
}
.entry-item:active {
  transform: scale(0.94);
}
.entry-icon {
  width: 76rpx;
  height: 76rpx;
  border-radius: 24rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40rpx;
}
.entry-name {
  font-size: 26rpx;
  font-weight: 700;
  color: #fff;
}
.entry-desc {
  font-size: 20rpx;
  color: rgba(255, 255, 255, 0.7);
}

/* ========== 数据总览 ========== */
.stats-card {
  display: flex;
  background: #fff;
  border-radius: $radius-md;
  padding: 28rpx 0;
  margin-bottom: 24rpx;
  box-shadow: $shadow-sm;
}
.stat-cell {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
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

/* ========== 风险进度条 ========== */
.risk-progress {
  margin: 20rpx 0 0;
}
.progress-track {
  height: 16rpx;
  border-radius: 8rpx;
  background: rgba(47, 59, 42, 0.08);
  overflow: hidden;
}
.progress-fill {
  height: 100%;
  border-radius: 8rpx;
  transition: width 0.5s ease;
}
.progress-scale {
  display: flex;
  justify-content: space-between;
  margin-top: 8rpx;
  font-size: $font-xs;
  color: $text-muted;
}

/* ========== 识别置信度 ========== */
.conf-section {
  margin-top: 24rpx;
  border-top: 2rpx solid $border-light;
  padding-top: 24rpx;
}
.conf-row {
  margin-bottom: 16rpx;
}
.conf-head {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8rpx;
}
.conf-name {
  font-size: $font-sm;
  color: $text-primary;
  font-weight: 600;
}
.conf-num {
  font-size: $font-sm;
  color: $brand;
  font-weight: 800;
}
.conf-track {
  height: 14rpx;
  background: rgba(47, 59, 42, 0.07);
  border-radius: 7rpx;
  overflow: hidden;
}
.conf-fill {
  height: 100%;
  border-radius: 7rpx;
  transition: width 0.5s ease;
}
.conf-tip {
  font-size: $font-xs;
  color: $text-muted;
  margin-top: 8rpx;
}
.action-row.second {
  margin-top: 0;
}

/* ========== 病害占比进度条 ========== */
.bar-list {
  margin-top: 20rpx;
  display: flex;
  flex-direction: column;
  gap: 18rpx;
}
.bar-item {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}
.bar-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.bar-name {
  font-size: $font-sm;
  color: $text-primary;
  font-weight: 600;
}
.bar-pct {
  font-size: $font-sm;
  color: $brand;
  font-weight: 700;
}
.bar-track {
  height: 14rpx;
  border-radius: 7rpx;
  background: rgba(47, 59, 42, 0.07);
  overflow: hidden;
}
.bar-fill {
  height: 100%;
  border-radius: 7rpx;
  background: $gradient-primary;
  transition: width 0.5s ease;
}

/* ========== 检测时间与位置 ========== */
.loc-line {
  display: flex;
  align-items: center;
  gap: 10rpx;
  margin-bottom: 24rpx;
  background: #F6F9F2;
  border-radius: 12rpx;
  padding: 12rpx 18rpx;
}
.loc-line-icon {
  font-size: $font-sm;
}
.loc-line-text {
  font-size: $font-sm;
  color: $text-secondary;
  flex: 1;
}
.records-btn {
  height: 84rpx;
  font-size: $font-base;
  font-weight: 700;
  margin-top: 8rpx;
}

/* ========== 检测卡片 ========== */
.detect-card {
  margin-top: 0;
}
.upload-box {
  position: relative;
  background: $brand-soft;
  border: 3rpx dashed rgba(108, 132, 80, 0.35);
  border-radius: $radius-md;
  height: 400rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  margin-bottom: 28rpx;
  transition: all 0.2s ease;
}
.upload-box:active {
  transform: scale(0.985);
}
.preview-img {
  width: 100%;
  height: 100%;
}
.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14rpx;
}
.upload-icon-wrap {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: $shadow-sm;
  margin-bottom: 8rpx;
}
.upload-icon {
  font-size: 60rpx;
}
.upload-text {
  font-size: $font-md;
  color: $text-secondary;
  font-weight: 600;
}
.upload-tip {
  font-size: $font-sm;
  color: $text-muted;
}
.re-choose {
  position: absolute;
  right: 20rpx;
  bottom: 20rpx;
  padding: 8rpx 24rpx;
  background: rgba(55, 71, 42, 0.75);
  color: #fff;
  border-radius: $radius-full;
  font-size: $font-sm;
}

.conf-box {
  margin-bottom: 28rpx;
}
.conf-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12rpx;
}
.conf-label {
  font-size: $font-base;
  color: $text-primary;
  font-weight: 600;
}
.conf-value {
  font-size: $font-md;
  color: $brand;
  font-weight: 800;
}
.slider-tips {
  margin-top: 8rpx;
  font-size: $font-sm;
  color: $text-muted;
}

.detect-btn {
  height: 96rpx;
  font-size: $font-lg;
  font-weight: 700;
  letter-spacing: 2rpx;
}

/* ========== 结果卡片 ========== */
.risk-banner {
  border-radius: $radius-md;
  padding: 28rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 28rpx;
}
.risk-main {
  display: flex;
  align-items: center;
  gap: 20rpx;
  flex: 1;
}
.risk-icon {
  font-size: 60rpx;
}
.risk-info {
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}
.risk-level {
  font-size: $font-lg;
  font-weight: 800;
}
.risk-desc {
  font-size: $font-sm;
  opacity: 0.85;
}
.gauge-ring {
  width: 96rpx;
  height: 96rpx;
  border-radius: 50%;
  border: 10rpx solid;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fff;
}
.gauge-value {
  font-size: $font-lg;
  font-weight: 800;
}

.result-section {
  margin-bottom: 28rpx;
}
.result-section-title {
  font-size: $font-md;
  font-weight: 700;
  color: $text-primary;
  margin-bottom: 16rpx;
}
.count-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
}
.normal-text {
  font-size: $font-base;
  color: $brand-dark;
  background: $brand-soft;
  border-radius: $radius-md;
  padding: 20rpx;
  display: block;
}
.report-section {
  border-top: 2rpx solid $border-light;
  padding-top: 24rpx;
}
.report-text {
  font-size: $font-base;
  line-height: 1.9;
  color: $text-secondary;
  white-space: pre-wrap;
}

.action-row {
  display: flex;
  gap: 20rpx;
  margin-top: 8rpx;
}
.action-btn {
  flex: 1;
  height: 80rpx;
  font-size: $font-base;
  font-weight: 600;
}
</style>
