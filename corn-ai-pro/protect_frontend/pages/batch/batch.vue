<template>
  <view class="page page-pad batch-page">
    <!-- 图片选择 -->
    <view class="card">
      <view class="section-title">选择检测图片</view>
      <view class="image-grid">
        <view v-for="(img, idx) in imageList" :key="idx" class="image-item">
          <image :src="img" mode="aspectFill" class="img-preview" />
          <view class="delete-icon" @click="removeImage(idx)">×</view>
          <view v-if="resultList[idx] && resultList[idx].success" class="result-tag">
            <RiskBadge :level="resultList[idx].level" />
          </view>
          <view v-else-if="resultList[idx]" class="result-tag">
            <view class="risk-badge fail-badge">失败</view>
          </view>
        </view>
        <view v-if="imageList.length < maxCount" class="add-btn" @click="chooseImage">
          <text class="add-icon">+</text>
          <text class="add-text">添加图片</text>
        </view>
      </view>
      <view class="tip-text">最多可选择 {{ maxCount }} 张图片</view>
    </view>

    <!-- 置信度 -->
    <view class="card">
      <view class="conf-header">
        <text class="conf-label">置信度阈值</text>
        <text class="conf-value">{{ Math.round(confThreshold * 100) }}%</text>
      </view>
      <slider
        :value="Math.round(confThreshold * 100)"
        :min="10"
        :max="90"
        :step="5"
        @change="onConfChange"
        activeColor="#6C8450"
        backgroundColor="#E2EADB"
        block-size="20"
      />
    </view>

    <!-- 开始检测 -->
    <button class="btn btn-primary detect-btn" :disabled="imageList.length === 0 || detecting" @click="startBatchDetect">
      {{ detecting ? '检测中 ' + progress.done + '/' + progress.total : '开始批量检测' }}
    </button>

    <!-- 结果 -->
    <view v-if="resultList.length > 0" class="card result-section">
      <view class="section-title">检测结果汇总</view>
      <view class="summary-card">
        <view class="summary-item">
          <text class="summary-num">{{ totalCount }}</text>
          <text class="summary-label">总检测数</text>
        </view>
        <view class="summary-item">
          <text class="summary-num success">{{ successCount }}</text>
          <text class="summary-label">成功</text>
        </view>
        <view class="summary-item">
          <text class="summary-num error">{{ failCount }}</text>
          <text class="summary-label">失败</text>
        </view>
      </view>

      <!-- 病害统计 -->
      <view v-if="countEntries.length" class="count-pills">
        <CountPill v-for="item in countEntries" :key="item.name" :name="item.name" :count="item.count" />
      </view>

      <view class="result-list">
        <view v-for="(item, index) in resultList" :key="index" class="result-card">
          <view class="result-header">
            <text class="result-name">图片 {{ index + 1 }}</text>
            <RiskBadge v-if="item.success" :level="item.level" />
            <view v-else class="level-tag fail-tag">失败</view>
          </view>
          <view v-if="item.success" class="result-content">
            <text class="detect-text">{{ item.detect_text }}</text>
            <view class="action-row">
              <button class="btn btn-ghost action-btn" @click="viewReport(index)">查看完整报告</button>
              <button class="btn btn-primary action-btn" @click="saveToFavorites(index)">收藏方案</button>
            </view>
          </view>
          <view v-else class="result-content">
            <text class="error-text">{{ item.error }}</text>
          </view>
        </view>
      </view>
    </view>

    <!-- 完整报告弹窗 -->
    <view v-if="showReport" class="report-mask" @click="showReport = false">
      <view class="report-dialog" @click.stop>
        <view class="dialog-header">
          <text class="dialog-title">🧑‍⚕️ AI 诊断报告</text>
          <text class="dialog-close" @click="showReport = false">✕</text>
        </view>
        <scroll-view scroll-y class="dialog-body">
          <text class="dialog-text">{{ currentReport }}</text>
        </scroll-view>
        <view class="dialog-footer">
          <button class="btn btn-gold dialog-btn" @click="saveReportFromDialog">⭐ 收藏</button>
          <button class="btn btn-ghost dialog-btn" @click="showReport = false">关闭</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import CountPill from '@/components/CountPill/CountPill.vue'
import RiskBadge from '@/components/RiskBadge/RiskBadge.vue'
import { batchDetect, addFavorite } from '@/services/api/index.js'
import { toast } from '@/utils/feedback.js'

const maxCount = 9
const imageList = ref([])
const confThreshold = ref(0.25)
const detecting = ref(false)
const resultList = ref([])
const progress = ref({ done: 0, total: 0 })
const showReport = ref(false)
const currentReport = ref('')
const currentReportIndex = ref(-1)

const totalCount = computed(() => resultList.value.length)
const successCount = computed(() => resultList.value.filter((item) => item.success).length)
const failCount = computed(() => resultList.value.filter((item) => !item.success).length)
const countEntries = computed(() => {
  const map = {}
  resultList.value.forEach((item) => {
    if (item.success && item.counts) {
      Object.entries(item.counts).forEach(([name, count]) => {
        map[name] = (map[name] || 0) + count
      })
    }
  })
  return Object.entries(map).map(([name, count]) => ({ name, count }))
})

const chooseImage = () => {
  const remainCount = maxCount - imageList.value.length
  uni.chooseImage({
    count: remainCount,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: (res) => {
      imageList.value = [...imageList.value, ...res.tempFilePaths]
    },
  })
}

const removeImage = (index) => {
  imageList.value.splice(index, 1)
  if (resultList.value.length > index) resultList.value.splice(index, 1)
}

const onConfChange = (e) => {
  confThreshold.value = e.detail.value / 100
}

const startBatchDetect = async () => {
  if (imageList.value.length === 0 || detecting.value) return
  detecting.value = true
  resultList.value = []
  progress.value = { done: 0, total: imageList.value.length }
  try {
    const results = await batchDetect(imageList.value, confThreshold.value, (done, total) => {
      progress.value = { done, total }
    })
    resultList.value = results
    toast('检测完成', 'success')
  } catch (e) {
    toast('批量检测失败')
  } finally {
    detecting.value = false
  }
}

const viewReport = (index) => {
  const item = resultList.value[index]
  if (!item || !item.success) return
  currentReportIndex.value = index
  currentReport.value = item.report
  showReport.value = true
}

const saveToFavorites = async (index) => {
  const item = resultList.value[index]
  if (!item || !item.success) return
  try {
    await addFavorite('玉米病害防治方案', item.report)
    toast('收藏成功', 'success')
  } catch (e) { /* ignore */ }
}

const saveReportFromDialog = async () => {
  if (currentReportIndex.value < 0) return
  await saveToFavorites(currentReportIndex.value)
  showReport.value = false
}
</script>

<style lang="scss" scoped>
.batch-page {
  padding-bottom: 60rpx;
}

.image-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}
.image-item,
.add-btn {
  width: calc((100% - 32rpx) / 3);
  height: 200rpx;
  border-radius: $radius-md;
  position: relative;
  overflow: hidden;
}
.img-preview {
  width: 100%;
  height: 100%;
}
.delete-icon {
  position: absolute;
  top: 10rpx;
  right: 10rpx;
  width: 44rpx;
  height: 44rpx;
  line-height: 40rpx;
  text-align: center;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.55);
  color: #fff;
  font-size: 32rpx;
  z-index: 2;
}
.result-tag {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  text-align: center;
  font-size: 22rpx;
  padding: 4rpx 0;
  color: #fff;
}
.add-btn {
  border: 3rpx dashed $border-color;
  background: $bg-soft;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
}
.add-icon {
  font-size: 52rpx;
  color: $text-muted;
}
.add-text {
  font-size: $font-sm;
  color: $text-muted;
}
.tip-text {
  font-size: $font-sm;
  color: $text-muted;
  margin-top: 16rpx;
  text-align: right;
}

.conf-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12rpx;
}
.conf-label {
  font-size: $font-base;
  font-weight: 600;
  color: $text-primary;
}
.conf-value {
  font-size: $font-md;
  color: $brand;
  font-weight: 800;
}

.detect-btn {
  height: 96rpx;
  font-size: $font-lg;
  font-weight: 700;
  margin: 8rpx 0 24rpx;
}

/* 汇总 */
.summary-card {
  display: flex;
  background: $bg-soft;
  border-radius: $radius-md;
  padding: 28rpx 0;
  margin-bottom: 20rpx;
}
.summary-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
}
.summary-num {
  font-size: $font-xl;
  font-weight: 800;
  color: $text-primary;
}
.summary-num.success { color: $brand; }
.summary-num.error { color: $danger; }
.summary-label {
  font-size: $font-sm;
  color: $text-muted;
}

.count-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
  margin-bottom: 24rpx;
}

.result-list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}
.result-card {
  border: 2rpx solid $border-light;
  border-radius: $radius-md;
  padding: 24rpx;
}
.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}
.result-name {
  font-size: $font-base;
  font-weight: 700;
  color: $text-primary;
}
.level-tag {
  padding: 4rpx 20rpx;
  border-radius: $radius-full;
  font-size: $font-sm;
  color: #fff;
}
.fail-tag {
  background: #A3B098;
}
.result-tag .risk-badge {
  padding: 2rpx 12rpx;
  font-size: 20rpx;
}
.result-tag .fail-badge {
  background: #A3B098;
  color: #fff;
  padding: 2rpx 12rpx;
  font-size: 20rpx;
}
.result-content {
  font-size: $font-base;
  color: $text-secondary;
  line-height: 1.7;
}
.detect-text {
  white-space: pre-wrap;
  margin-bottom: 16rpx;
}
.error-text {
  color: $danger;
}
.action-row {
  display: flex;
  gap: 16rpx;
}
.action-btn {
  flex: 1;
  height: 68rpx;
  font-size: $font-sm;
}

/* 报告弹窗 */
.report-mask {
  position: fixed;
  inset: 0;
  background: rgba(47, 59, 42, 0.5);
  z-index: 999;
  display: flex;
  align-items: flex-end;
}
.report-dialog {
  width: 100%;
  background: #fff;
  border-radius: 32rpx 32rpx 0 0;
  max-height: 75vh;
  display: flex;
  flex-direction: column;
  padding: 32rpx 32rpx calc(24rpx + env(safe-area-inset-bottom));
  box-sizing: border-box;
}
.dialog-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20rpx;
}
.dialog-title {
  font-size: $font-lg;
  font-weight: 800;
  color: $text-primary;
}
.dialog-close {
  font-size: $font-lg;
  color: $text-muted;
  padding: 8rpx;
}
.dialog-body {
  max-height: 50vh;
  flex: 1;
}
.dialog-text {
  font-size: $font-base;
  color: $text-secondary;
  line-height: 1.9;
  white-space: pre-wrap;
}
.dialog-footer {
  display: flex;
  gap: 20rpx;
  margin-top: 24rpx;
}
.dialog-btn {
  flex: 1;
  height: 80rpx;
  font-size: $font-base;
}
</style>
