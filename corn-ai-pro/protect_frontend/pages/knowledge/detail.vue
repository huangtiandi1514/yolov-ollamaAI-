<template>
  <view class="page page-pad kd-page" v-if="item">
    <!-- 头卡 -->
    <view class="head-card">
      <view class="head-icon">{{ item.icon }}</view>
      <view class="head-info">
        <text class="head-name">{{ item.name }}</text>
        <text class="head-cat">{{ item.category }}</text>
      </view>
    </view>

    <view class="card kd-section">
      <view class="kd-title">🧩 典型症状</view>
      <text class="kd-text">{{ item.symptoms }}</text>
    </view>

    <view class="card kd-section">
      <view class="kd-title">🦠 发病原因</view>
      <text class="kd-text">{{ item.cause }}</text>
    </view>

    <view class="card kd-section">
      <view class="kd-title">🌡️ 发生条件</view>
      <text class="kd-text">{{ item.condition }}</text>
    </view>

    <view class="card kd-section">
      <view class="kd-title">🛡️ 综合防治</view>
      <text class="kd-text">{{ item.prevent }}</text>
    </view>

    <view class="card kd-section">
      <view class="kd-title">💊 推荐用药</view>
      <view class="drug-tags">
        <text v-for="drug in drugList" :key="drug" class="drug-tag">{{ drug }}</text>
      </view>
    </view>

    <view class="card kd-section tips-card">
      <view class="kd-title">💡 农技提醒</view>
      <text class="kd-text">{{ item.tips }}</text>
    </view>

    <button class="btn btn-primary ask-btn" @click="askAi">🤖 问问 AI 专家</button>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getKnowledgeDetail } from '@/services/api/index.js'
import { toast, showLoading, hideLoading } from '@/utils/feedback.js'

const item = ref(null)

const drugList = computed(() => {
  if (!item.value?.drugs) return []
  return item.value.drugs.split(/[、,，]/).map((s) => s.trim()).filter(Boolean)
})

onLoad(async (options) => {
  const id = options && options.id
  if (!id) {
    toast('参数错误')
    return
  }
  showLoading('加载中...')
  try {
    item.value = await getKnowledgeDetail(id)
  } catch (e) {
    toast('加载失败')
  } finally {
    hideLoading()
  }
})

const askAi = () => {
  if (!item.value) return
  uni.switchTab({
    url: '/pages/chat/chat',
    success: () => {
      // 通过全局事件把问题带给聊天页
      uni.$emit('ai-prefill', '请问「' + item.value.name + '」该怎么防治？')
    },
  })
}
</script>

<style lang="scss" scoped>
.kd-page {
  padding-bottom: 60rpx;
}
.head-card {
  background: $gradient-primary;
  border-radius: $radius-lg;
  padding: 40rpx 32rpx;
  display: flex;
  align-items: center;
  gap: 24rpx;
  margin-bottom: 24rpx;
  box-shadow: $shadow-md;
}
.head-icon {
  width: 110rpx;
  height: 110rpx;
  border-radius: 28rpx;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 60rpx;
}
.head-info {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}
.head-name {
  font-size: $font-xl;
  font-weight: 800;
  color: #fff;
}
.head-cat {
  font-size: $font-sm;
  color: rgba(255, 255, 255, 0.8);
  background: rgba(255, 255, 255, 0.18);
  align-self: flex-start;
  padding: 4rpx 18rpx;
  border-radius: $radius-full;
}
.kd-section {
  margin-bottom: 20rpx;
}
.kd-title {
  font-size: $font-md;
  font-weight: 700;
  color: $text-primary;
  margin-bottom: 14rpx;
}
.kd-text {
  font-size: $font-base;
  color: $text-secondary;
  line-height: 1.85;
  white-space: pre-wrap;
}
.drug-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
}
.drug-tag {
  padding: 10rpx 22rpx;
  background: $brand-soft;
  color: $brand-dark;
  border-radius: $radius-full;
  font-size: $font-sm;
  border: 2rpx solid rgba(108, 132, 80, 0.15);
}
.tips-card {
  background: linear-gradient(135deg, #FFFDF2, #F6F3DC);
  border: 2rpx solid rgba(154, 154, 69, 0.25);
}
.ask-btn {
  height: 92rpx;
  font-size: $font-lg;
  font-weight: 700;
  margin-top: 12rpx;
}
</style>
