<template>
  <view class="page page-pad record-page">
    <view v-if="records.length" class="record-count">
      <text class="count-text">共 {{ records.length }} 条检测记录</text>
      <text class="refresh-text" @click="loadRecords">🔄 刷新</text>
    </view>

    <EmptyState
      v-if="!loading && records.length === 0"
      icon="📋"
      text="暂无检测记录"
      desc="完成一次图片检测后，记录会自动保存在这里"
      buttonText="去检测"
      @action="goDetect"
    />

    <view v-else class="record-list">
      <view v-for="(item, index) in records" :key="item.time + '_' + item.img_name + '_' + index" class="card record-card">
        <view class="card-top">
          <view class="card-meta">
            <text class="card-time">{{ item.time }}</text>
            <text class="card-name">{{ item.img_name }}</text>
          </view>
          <RiskBadge :level="recordLevel(item)" />
        </view>
        <view class="loc-row" v-if="item.location && (item.location.address || item.location.lng)">
          <text class="loc-icon">📍</text>
          <text class="loc-text">{{ item.location.address || (item.location.lng + ', ' + item.location.lat) }}</text>
        </view>
        <view class="summary">{{ item.summary }}</view>
        <view class="card-actions">
          <text v-if="item.risk !== undefined" class="risk-text">风险 {{ item.risk }}/100</text>
          <text class="detail-toggle" @click="toggleExpand(index)">
            {{ expanded[index] ? '收起报告 ▲' : '查看 AI 报告 ▼' }}
          </text>
          <text class="share-toggle" @click="shareRecord(item)">分享</text>
          <text class="delete-toggle" @click="handleDelete(item, index)">删除</text>
        </view>
        <view v-if="expanded[index]" class="report-box">
          <view class="report-title">🧑‍⚕️ AI 诊断报告</view>
          <text class="report-text">{{ item.report }}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import EmptyState from '@/components/EmptyState/EmptyState.vue'
import RiskBadge from '@/components/RiskBadge/RiskBadge.vue'
import { getRecords, deleteRecord } from '@/services/api/index.js'
import { appStore } from '@/stores/app.js'
import { toast, showModal } from '@/utils/feedback.js'

const records = ref([])
const expanded = ref({})
const loading = ref(false)

const loadRecords = async () => {
  loading.value = true
  try {
    records.value = await getRecords()
  } catch (e) {
    toast('加载失败')
  } finally {
    loading.value = false
  }
}

const toggleExpand = (index) => {
  expanded.value = { ...expanded.value, [index]: !expanded.value[index] }
}

const recordLevel = (item) => {
  const entries = Object.entries(item.counts || {})
  if (!entries.length) return item.level || '正常'
  const isHealthyName = (name) => {
    const normalized = String(name).replace(/[_-]/g, ' ').toLowerCase().trim()
    return ['healthy', 'health', 'normal', '健康', '正常', '无病害'].includes(normalized)
      || normalized.startsWith('healthy ')
  }
  const diseaseCount = entries.reduce((sum, [name, count]) =>
    sum + (isHealthyName(name) ? 0 : Number(count) || 0), 0)
  if (!diseaseCount) return '健康'
  if (diseaseCount <= 2) return '轻度'
  if (diseaseCount <= 5) return '中度'
  return '重度'
}

const handleDelete = async (item, index) => {
  const confirmed = await showModal({
    title: '删除确认',
    content: '确定删除这条检测记录吗？删除后无法恢复。',
  })
  if (!confirmed) return
  try {
    // Vue 代理对象先转为普通 JSON，兼容 uni.request 的原生序列化。
    const snapshot = JSON.parse(JSON.stringify(item))
    await deleteRecord(snapshot)
    const currentIndex = records.value.indexOf(item)
    if (currentIndex >= 0) records.value.splice(currentIndex, 1)
    expanded.value = {}
    toast('删除成功', 'success')
  } catch (e) {
    toast(e?.msg || e?.message || '删除失败，请刷新后重试')
  }
}

const goDetect = () => {
  uni.switchTab({ url: '/pages/index/index' })
}

const shareRecord = (item) => {
  appStore.lastResult = {
    level: recordLevel(item),
    risk: item.risk ?? 0,
    counts: item.counts || {},
    report: item.report || '',
    time: item.time || '',
  }
  uni.navigateTo({ url: '/pages/share/share' })
}

onMounted(loadRecords)
</script>

<style lang="scss" scoped>
.record-page {
  padding-bottom: 40rpx;
}
.record-count {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20rpx;
  padding: 0 8rpx;
}
.count-text {
  font-size: $font-sm;
  color: $text-muted;
}
.refresh-text {
  font-size: $font-sm;
  color: $brand;
  font-weight: 600;
}

.record-list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}
.card-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}
.card-meta {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}
.card-time {
  font-size: $font-sm;
  color: $text-muted;
}
.card-name {
  font-size: $font-md;
  color: $text-primary;
  font-weight: 700;
}
.loc-row {
  display: flex;
  align-items: center;
  gap: 8rpx;
  margin-bottom: 12rpx;
  background: #F6F9F2;
  border-radius: 12rpx;
  padding: 12rpx 16rpx;
}
.loc-icon {
  font-size: $font-sm;
}
.loc-text {
  font-size: $font-sm;
  color: $text-secondary;
  flex: 1;
}

.summary {
  font-size: $font-base;
  color: $text-secondary;
  line-height: 1.7;
  white-space: pre-wrap;
  background: $bg-soft;
  border-radius: $radius-md;
  padding: 20rpx;
}
.card-actions {
  margin-top: 16rpx;
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 20rpx;
}
.risk-text {
  font-size: $font-sm;
  color: $text-muted;
}
.share-toggle {
  font-size: $font-sm;
  color: $brand;
  font-weight: 600;
  padding: 8rpx 20rpx;
  background: $brand-soft;
  border-radius: $radius-full;
}
.delete-toggle {
  font-size: $font-sm;
  color: #C0504D;
  font-weight: 600;
  padding: 8rpx 20rpx;
  background: #F6E3E1;
  border-radius: $radius-full;
}
.detail-toggle {
  font-size: $font-sm;
  color: $brand;
  font-weight: 600;
  padding: 8rpx 20rpx;
  background: $brand-soft;
  border-radius: $radius-full;
}
.report-box {
  margin-top: 20rpx;
  border-top: 2rpx solid $border-light;
  padding-top: 20rpx;
}
.report-title {
  font-size: $font-base;
  font-weight: 700;
  color: $text-primary;
  margin-bottom: 12rpx;
}
.report-text {
  font-size: $font-base;
  color: $text-secondary;
  line-height: 1.9;
  white-space: pre-wrap;
}
</style>
