<template>
  <view class="page share-page">
    <!-- 报告预览（HTML 渲染，与画布同风格） -->
    <view class="report-preview" v-if="result">
      <view class="rp-head">
        <text class="rp-title">🌽 玉米病害检测报告</text>
        <text class="rp-sub">AI 智能诊断 · 玉米卫士</text>
      </view>
      <view class="rp-body">
        <view class="rp-level-row">
          <view class="rp-level-badge" :style="{ background: riskLevel.bg, color: riskLevel.color }">
            <text class="rp-level-icon">{{ riskLevel.icon }}</text>
            <text class="rp-level-text">{{ result.level }}</text>
          </view>
          <view class="rp-risk">
            <text class="rp-risk-label">风险指数</text>
            <text class="rp-risk-num" :style="{ color: riskLevel.color }">{{ result.risk }}/100</text>
          </view>
        </view>

        <view v-if="countEntries.length" class="rp-counts">
          <view v-for="item in countEntries" :key="item.name" class="rp-count-row">
            <text class="rp-count-name">{{ item.name }}</text>
            <text class="rp-count-num">{{ item.count }} 处</text>
          </view>
        </view>
        <text v-else class="rp-normal">✅ 未检测到玉米病害，植株状态正常</text>

        <view class="rp-report">
          <text class="rp-report-title">🧑‍⚕️ AI 诊断摘要</text>
          <text class="rp-report-text">{{ reportExcerpt }}</text>
        </view>

        <view class="rp-footer">
          <text class="rp-time">{{ result.time || '' }}</text>
          <text class="rp-app">玉米病害智能诊断系统</text>
        </view>
      </view>
    </view>

    <view v-if="!result" class="empty">
      <text class="empty-icon">📤</text>
      <text class="empty-text">暂无检测结果</text>
      <text class="empty-desc">请先在首页完成一次检测</text>
    </view>

    <!-- 画布（生成分享图用） -->
    <canvas
      canvas-id="shareCanvas"
      id="shareCanvas"
      class="share-canvas"
      style="width: 600px; height: 900px;"
    ></canvas>

    <view v-if="result" class="action-bar">
      <button class="btn btn-primary share-btn" @click="generateImage">🎨 生成分享图</button>
      <!-- #ifdef APP-PLUS -->
      <button class="btn btn-gold share-btn" @click="saveImage">💾 保存到相册</button>
      <!-- #endif -->
    </view>
    <view v-if="generated" class="save-tip">分享图已生成：预览后长按图片即可保存/转发</view>
  </view>
</template>

<script setup>
import { ref, computed, nextTick } from 'vue'
import { appStore } from '@/stores/app.js'
import { RISK_LEVELS } from '@/constants/disease.js'
import { toast, showLoading, hideLoading } from '@/utils/feedback.js'

const result = ref(appStore.lastResult)
const generated = ref(false)
let imagePath = ''

const riskLevel = computed(() => RISK_LEVELS[result.value?.level] || RISK_LEVELS['正常'])
const countEntries = computed(() => {
  const counts = result.value?.counts || {}
  return Object.entries(counts).map(([name, count]) => ({ name, count }))
})
const reportExcerpt = computed(() => {
  const text = result.value?.report || ''
  return text.length > 180 ? text.slice(0, 180) + '……' : text
})

// ---------- 画布绘制 ----------
const drawCard = () => {
  if (!result.value) return
  const ctx = uni.createCanvasContext('shareCanvas')
  const W = 600
  const H = 900

  // 背景
  ctx.setFillStyle('#F1F6EC')
  ctx.fillRect(0, 0, W, H)

  // 头部渐变
  const g = ctx.createLinearGradient(0, 0, W, 0)
  g.addColorStop(0, '#8FA873')
  g.addColorStop(0.6, '#6C8450')
  g.addColorStop(1, '#4C6138')
  ctx.setFillStyle(g)
  ctx.fillRect(0, 0, W, 240)

  ctx.setFillStyle('#FFFFFF')
  ctx.setFontSize(34)
  ctx.setTextAlign('center')
  ctx.fillText('🌽 玉米病害检测报告', W / 2, 90)
  ctx.setFontSize(22)
  ctx.setFillStyle('rgba(255,255,255,0.85)')
  ctx.fillText('AI 智能诊断 · 玉米卫士', W / 2, 140)

  // 等级徽章
  ctx.setFillStyle('#FFFFFF')
  ctx.beginPath()
  ctx.arc(W / 2 - 130, 310, 56, 0, Math.PI * 2)
  ctx.fill()
  ctx.setFillStyle(riskLevel.value.color)
  ctx.setFontSize(30)
  ctx.fillText(riskLevel.value.icon, W / 2 - 130, 318)
  ctx.setFontSize(34)
  ctx.fillText(riskLevel.value.label, W / 2 - 20, 320)

  // 风险进度
  ctx.setFillStyle('rgba(47,59,42,0.10)')
  ctx.fillRect(80, 400, W - 160, 16)
  ctx.setFillStyle(riskLevel.value.color)
  ctx.fillRect(80, 400, (W - 160) * (result.value.risk / 100), 16)
  ctx.setFillStyle('#2F3B2A')
  ctx.setFontSize(24)
  ctx.fillText('风险指数：' + result.value.risk + ' / 100', W / 2, 455)

  // 病害计数
  let y = 500
  ctx.setTextAlign('left')
  if (countEntries.value.length) {
    countEntries.value.forEach((item) => {
      ctx.setFillStyle('#2F3B2A')
      ctx.setFontSize(26)
      ctx.fillText(item.name, 70, y)
      ctx.setFillStyle('#6C8450')
      ctx.setFontSize(26)
      ctx.fillText(item.count + ' 处', 470, y)
      y += 44
    })
  } else {
    ctx.setFillStyle('#6C8450')
    ctx.setFontSize(26)
    ctx.fillText('✅ 未检测到玉米病害，植株状态正常', 70, y)
    y += 60
  }

  // 报告摘要
  y += 24
  ctx.setFillStyle('#2F3B2A')
  ctx.setFontSize(26)
  ctx.fillText('🧑‍⚕️ AI 诊断摘要', 70, y)
  y += 40
  ctx.setFillStyle('#66785A')
  ctx.setFontSize(22)
  const lines = wrapText(reportExcerpt.value, 24)
  lines.slice(0, 6).forEach((line) => {
    ctx.fillText(line, 70, y)
    y += 36
  })

  // 底部
  ctx.setTextAlign('center')
  ctx.setFillStyle('#93A388')
  ctx.setFontSize(20)
  ctx.fillText(result.value.time || '', W / 2, 820)
  ctx.fillText('玉米病害智能诊断系统 · 国赛版', W / 2, 855)

  ctx.draw(false, () => {
    setTimeout(() => {
      uni.canvasToTempFilePath({
        canvasId: 'shareCanvas',
        width: W,
        height: H,
        destWidth: W * 2,
        destHeight: H * 2,
        success: (res) => {
          imagePath = res.tempFilePath
          generated.value = true
        },
        fail: () => toast('生成失败，请重试'),
      })
    }, 300)
  })
}

const wrapText = (text, max) => {
  const lines = []
  let line = ''
  for (const ch of String(text)) {
    if (line.length >= max) {
      lines.push(line)
      line = ''
    }
    line += ch
  }
  if (line) lines.push(line)
  return lines
}

const generateImage = () => {
  showLoading('生成分享图中...')
  nextTick(() => {
    drawCard()
    setTimeout(hideLoading, 1200)
  })
}

// #ifdef APP-PLUS
const saveImage = () => {
  if (!imagePath) {
    toast('请先生成分享图')
    return
  }
  uni.saveImageToPhotosAlbum({
    filePath: imagePath,
    success: () => toast('已保存到相册', 'success'),
    fail: (e) => {
      if (e.errMsg && e.errMsg.includes('auth')) {
        toast('需要相册权限')
      } else {
        toast('保存失败')
      }
    },
  })
}
// #endif
</script>

<style lang="scss" scoped>
.share-page {
  padding: 24rpx;
  padding-bottom: 60rpx;
}
.report-preview {
  background: #F1F6EC;
  border-radius: $radius-lg;
  overflow: hidden;
  box-shadow: $shadow-md;
  margin-bottom: 24rpx;
}
.rp-head {
  background: $gradient-header;
  padding: 44rpx 32rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10rpx;
}
.rp-title {
  font-size: 36rpx;
  font-weight: 800;
  color: #fff;
}
.rp-sub {
  font-size: $font-sm;
  color: rgba(255, 255, 255, 0.8);
}
.rp-body {
  padding: 32rpx;
}
.rp-level-row {
  display: flex;
  align-items: center;
  gap: 28rpx;
  margin-bottom: 28rpx;
}
.rp-level-badge {
  display: flex;
  align-items: center;
  gap: 12rpx;
  padding: 14rpx 28rpx;
  border-radius: $radius-full;
  font-size: $font-lg;
  font-weight: 800;
}
.rp-level-icon {
  font-size: 36rpx;
}
.rp-risk {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}
.rp-risk-label {
  font-size: $font-sm;
  color: $text-muted;
}
.rp-risk-num {
  font-size: $font-xl;
  font-weight: 800;
}
.rp-counts {
  background: #fff;
  border-radius: $radius-md;
  padding: 20rpx 24rpx;
  margin-bottom: 24rpx;
}
.rp-count-row {
  display: flex;
  justify-content: space-between;
  padding: 10rpx 0;
}
.rp-count-name {
  font-size: $font-base;
  color: $text-primary;
}
.rp-count-num {
  font-size: $font-base;
  color: $brand;
  font-weight: 700;
}
.rp-normal {
  display: block;
  font-size: $font-base;
  color: $brand-dark;
  background: $brand-soft;
  border-radius: $radius-md;
  padding: 20rpx;
  margin-bottom: 24rpx;
}
.rp-report {
  border-top: 2rpx solid $border-light;
  padding-top: 24rpx;
}
.rp-report-title {
  display: block;
  font-size: $font-md;
  font-weight: 700;
  color: $text-primary;
  margin-bottom: 12rpx;
}
.rp-report-text {
  font-size: $font-base;
  color: $text-secondary;
  line-height: 1.8;
  white-space: pre-wrap;
}
.rp-footer {
  display: flex;
  justify-content: space-between;
  margin-top: 32rpx;
  font-size: $font-xs;
  color: $text-muted;
}

.share-canvas {
  position: fixed;
  left: -2000px;
  top: 0;
  width: 600px;
  height: 900px;
}

.action-bar {
  display: flex;
  gap: 20rpx;
  margin-top: 12rpx;
}
.share-btn {
  flex: 1;
  height: 88rpx;
  font-size: $font-base;
  font-weight: 700;
}
.save-tip {
  margin-top: 20rpx;
  text-align: center;
  font-size: $font-sm;
  color: $text-muted;
}
</style>
