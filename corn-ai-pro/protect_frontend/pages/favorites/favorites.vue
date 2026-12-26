<template>
  <view class="page page-pad favorites-page">
    <EmptyState
      v-if="!loading && favoritesList.length === 0"
      icon="📭"
      text="暂无收藏的防治方案"
      desc="检测病害后，点击「收藏方案」即可保存到这里"
      buttonText="去检测"
      @action="goDetect"
    />

    <view v-else class="favorites-list">
      <view v-for="(item, index) in favoritesList" :key="index" class="card favorite-card">
        <view class="card-header">
          <view class="title-wrap">
            <text class="card-title">{{ item.title }}</text>
            <text class="card-time">{{ item.add_time }}</text>
          </view>
        </view>

        <view class="content-box">
          <text class="content-text" :class="{ expanded: expanded[index] }">{{ item.content }}</text>
          <view class="content-actions">
            <text class="toggle-text" @click="toggleExpand(index)">
              {{ expanded[index] ? '收起' : '展开' }}
            </text>
            <text class="copy-text" @click="copyContent(item.content)">复制</text>
          </view>
        </view>

        <view class="card-footer">
          <button class="btn btn-danger-ghost delete-btn" @click="handleDelete(index)">🗑️ 删除</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import EmptyState from '@/components/EmptyState/EmptyState.vue'
import { getFavorites, deleteFavorite } from '@/services/api/index.js'
import { toast, showModal } from '@/utils/feedback.js'

const favoritesList = ref([])
const expanded = ref({})
const loading = ref(false)

const loadFavorites = async () => {
  loading.value = true
  try {
    favoritesList.value = await getFavorites()
  } catch (e) {
    toast('加载失败')
  } finally {
    loading.value = false
  }
}

const toggleExpand = (index) => {
  expanded.value = { ...expanded.value, [index]: !expanded.value[index] }
}

const copyContent = (content) => {
  uni.setClipboardData({ data: content, success: () => toast('已复制') })
}

const handleDelete = async (index) => {
  const confirm = await showModal({
    title: '删除确认',
    content: '确定要删除这条收藏方案吗？',
  })
  if (!confirm) return
  try {
    await deleteFavorite(index)
    toast('删除成功', 'success')
    loadFavorites()
  } catch (e) {
    toast('删除失败')
  }
}

const goDetect = () => {
  uni.switchTab({ url: '/pages/index/index' })
}

onMounted(loadFavorites)
</script>

<style lang="scss" scoped>
.favorites-page {
  padding-bottom: 40rpx;
}
.favorites-list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}
.card-header {
  margin-bottom: 16rpx;
}
.title-wrap {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.card-title {
  font-size: $font-md;
  font-weight: 700;
  color: $text-primary;
  flex: 1;
  margin-right: 16rpx;
}
.card-time {
  font-size: $font-sm;
  color: $text-muted;
  flex-shrink: 0;
}
.content-box {
  background: $bg-soft;
  border-radius: $radius-md;
  padding: 20rpx;
  margin-bottom: 20rpx;
}
.content-text {
  font-size: $font-base;
  color: $text-secondary;
  line-height: 1.8;
  white-space: pre-wrap;
  display: -webkit-box;
  -webkit-line-clamp: 5;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.content-text.expanded {
  display: block;
  -webkit-line-clamp: unset;
}
.content-actions {
  display: flex;
  justify-content: flex-end;
  gap: 24rpx;
  margin-top: 12rpx;
}
.toggle-text,
.copy-text {
  font-size: $font-sm;
  color: $brand;
  font-weight: 600;
}
.card-footer {
  display: flex;
  justify-content: flex-end;
}
.delete-btn {
  height: 60rpx;
  padding: 0 32rpx;
  font-size: $font-sm;
}
</style>
