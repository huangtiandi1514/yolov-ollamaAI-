<template>
  <view class="page mine-page">
    <!-- 用户信息卡片 -->
    <view class="user-card">
      <view class="user-main">
        <view class="avatar">👨‍🌾</view>
        <view class="user-info">
          <text class="user-name">农业管理员</text>
          <text class="user-desc">玉米病害智能诊断系统</text>
        </view>
      </view>
      <view class="stats-row">
        <view class="stat-item">
          <text class="stat-num">{{ recordCount }}</text>
          <text class="stat-label">检测记录</text>
        </view>
        <view class="stat-item">
          <text class="stat-num">{{ favoriteCount }}</text>
          <text class="stat-label">收藏方案</text>
        </view>
        <view class="stat-item">
          <text class="stat-num">6</text>
          <text class="stat-label">支持病害</text>
        </view>
      </view>
    </view>

    <!-- 功能菜单 -->
    <view class="card menu-card">
      <view class="menu-item" @click="go('/pages/favorites/favorites')">
        <view class="menu-icon" style="background:#E3EEDB">⭐</view>
        <text class="menu-title">收藏的防治方案</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="go('/pages/batch/batch')">
        <view class="menu-icon" style="background:#E7EEF6">🗂️</view>
        <text class="menu-title">批量图片检测</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="runEvaluate">
        <view class="menu-icon" style="background:#f0e9ff">📊</view>
        <text class="menu-title">模型精度评估</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="go('/pages/mall/mall')">
        <view class="menu-icon" style="background:#EFEBCF">🛒</view>
        <text class="menu-title">农资商城</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="clearCache">
        <view class="menu-icon" style="background:#fde8e8">🧹</view>
        <text class="menu-title">清理缓存</text>
        <text class="menu-arrow">›</text>
      </view>
    </view>

    <!-- 系统信息 -->
    <view class="card info-card">
      <view class="card-title">系统信息</view>
      <view class="info-row">
        <text class="info-label">检测模型</text>
        <text class="info-value">YOLOv11 病害模型</text>
      </view>
      <view class="info-row">
        <text class="info-label">AI 大模型</text>
        <text class="info-value" :class="{ online: health?.ollama }">{{ health ? (health.ollama ? 'Qwen2.5 在线' : '未连接') : '--' }}</text>
      </view>
      <view class="info-row">
        <text class="info-label">识别模型状态</text>
        <text class="info-value" :class="{ online: health?.model }">{{ health ? (health.model ? '已加载' : '未加载') : '--' }}</text>
      </view>
      <view class="info-row">
        <text class="info-label">服务状态</text>
        <text class="info-value" :class="{ online: health }">{{ health ? '后端在线' : '离线' }}</text>
      </view>
    </view>

    <view class="version">玉米病害智能诊断 v6.0 · Industrial Edition</view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { evaluateModel, getRecords, getFavorites, getHealth } from '@/services/api/index.js'
import { toast, showLoading, hideLoading, showModal } from '@/utils/feedback.js'
import { appStore } from '@/stores/app.js'

const recordCount = ref('--')
const favoriteCount = ref('--')
const health = ref(null)

const loadData = async () => {
  // 拉取健康状态（缓存到全局）
  try {
    const data = await getHealth()
    health.value = data
    appStore.health = data
  } catch (e) {
    health.value = null
  }
  // 统计数量（失败不影响）
  try {
    const records = await getRecords()
    recordCount.value = records.length
  } catch (e) { /* ignore */ }
  try {
    const favs = await getFavorites()
    favoriteCount.value = favs.length
  } catch (e) { /* ignore */ }
}

const go = (url) => {
  uni.navigateTo({ url })
}

const runEvaluate = async () => {
  const confirm = await showModal({
    title: '模型精度评估',
    content: '评估将在服务端运行验证集，耗时约 1-3 分钟，是否继续？',
    confirmText: '开始评估',
  })
  if (!confirm) return
  showLoading('评估中，请稍候...')
  try {
    const res = await evaluateModel()
    uni.showModal({
      title: '✅ 评估完成',
      content: `mAP@0.5：${res.map50}\nmAP@0.5:0.95：${res.map50_95}`,
      showCancel: false,
      confirmText: '知道了',
    })
  } catch (e) {
    // 错误已统一提示
  } finally {
    hideLoading()
  }
}

const clearCache = async () => {
  const confirm = await showModal({
    title: '清理缓存',
    content: '将清除本机临时文件与图片缓存，检测记录与收藏不会受影响。',
  })
  if (!confirm) return
  try {
    // 清理上传临时目录（App 平台）
    // #ifdef APP-PLUS
    const plus = (typeof plus !== 'undefined') ? plus : null
    if (plus && plus.io) {
      try {
        const dir = plus.io.convertLocalFileSystemURL('_doc/uniapp_temp')
        plus.io.resolveLocalFileSystemURL(dir, (entry) => {
          entry.removeRecursively(() => toast('清理完成', 'success'), () => toast('部分文件清理完成', 'success'))
        })
      } catch (e) {
        toast('清理完成', 'success')
      }
    }
    // #endif
    // #ifndef APP-PLUS
    toast('清理完成', 'success')
    // #endif
  } catch (e) {
    toast('清理失败')
  }
}

onShow(loadData)
</script>

<style lang="scss" scoped>
.mine-page {
  padding-bottom: 60rpx;
}

/* 用户卡片 */
.user-card {
  background: $gradient-header;
  border-radius: 0 0 48rpx 48rpx;
  padding: calc(var(--status-bar-height, 20px) + 32rpx) 32rpx 40rpx;
  box-shadow: $shadow-lg;
}
.user-main {
  display: flex;
  align-items: center;
  gap: 24rpx;
}
.avatar {
  width: 120rpx;
  height: 120rpx;
  border-radius: 36rpx;
  background: rgba(255, 255, 255, 0.18);
  border: 2rpx solid rgba(255, 255, 255, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 64rpx;
}
.user-info {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}
.user-name {
  font-size: $font-xl;
  font-weight: 800;
  color: #fff;
}
.user-desc {
  font-size: $font-sm;
  color: rgba(255, 255, 255, 0.75);
}

.stats-row {
  margin-top: 36rpx;
  display: flex;
  background: rgba(255, 255, 255, 0.14);
  border-radius: $radius-md;
  padding: 24rpx 0;
  border: 2rpx solid rgba(255, 255, 255, 0.15);
}
.stat-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
}
.stat-num {
  font-size: $font-xl;
  font-weight: 800;
  color: #fff;
}
.stat-label {
  font-size: $font-sm;
  color: rgba(255, 255, 255, 0.7);
}

/* 菜单 */
.menu-card {
  margin-top: -20rpx;
  position: relative;
  z-index: 2;
  padding: 8rpx 24rpx;
}
.menu-item {
  display: flex;
  align-items: center;
  padding: 26rpx 8rpx;
  border-bottom: 2rpx solid $border-light;
}
.menu-item:last-child {
  border-bottom: none;
}
.menu-item:active {
  background: $bg-soft;
}
.menu-icon {
  width: 72rpx;
  height: 72rpx;
  border-radius: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 36rpx;
  margin-right: 24rpx;
  flex-shrink: 0;
}
.menu-title {
  flex: 1;
  font-size: $font-base;
  color: $text-primary;
  font-weight: 500;
}
.menu-arrow {
  font-size: $font-lg;
  color: $text-muted;
}

/* 系统信息 */
.info-card {
  margin: 24rpx 24rpx 0;
}
.card-title {
  font-size: $font-md;
  font-weight: 700;
  color: $text-primary;
  margin-bottom: 20rpx;
}
.info-row {
  display: flex;
  justify-content: space-between;
  padding: 14rpx 0;
}
.info-label {
  font-size: $font-base;
  color: $text-muted;
}
.info-value {
  font-size: $font-base;
  color: $text-primary;
  font-weight: 600;
}
.info-value.online {
  color: $brand;
}

.version {
  text-align: center;
  margin-top: 40rpx;
  font-size: $font-sm;
  color: $text-muted;
}
</style>
