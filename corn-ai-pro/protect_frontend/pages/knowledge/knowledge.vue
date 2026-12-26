<template>
  <view class="page page-pad kb-page">
    <!-- 搜索 -->
    <view class="search-box">
      <text class="search-icon">🔍</text>
      <input
        class="search-input"
        v-model="keyword"
        placeholder="搜索病害名称 / 症状 / 用药"
        confirm-type="search"
        @confirm="loadList"
      />
    </view>

    <!-- 分类 chips -->
    <scroll-view scroll-x class="cat-scroll" :show-scrollbar="false">
      <view class="cat-list">
        <view
          class="cat-chip"
          :class="{ active: activeCat === '' }"
          @click="switchCat('')"
        >全部</view>
        <view
          v-for="cat in categories"
          :key="cat"
          class="cat-chip"
          :class="{ active: activeCat === cat }"
          @click="switchCat(cat)"
        >{{ cat }}</view>
      </view>
    </scroll-view>

    <EmptyState
      v-if="!loading && list.length === 0"
      icon="📚"
      text="没有匹配的知识条目"
      desc="换个关键词或分类试试"
    />

    <view v-else class="kb-list">
      <view
        v-for="item in list"
        :key="item.id"
        class="card kb-card"
        @click="goDetail(item.id)"
      >
        <view class="kb-icon">{{ item.icon }}</view>
        <view class="kb-main">
          <view class="kb-head">
            <text class="kb-name">{{ item.name }}</text>
            <view class="kb-cat">{{ item.category }}</view>
          </view>
          <text class="kb-symptoms">{{ item.symptoms }}</text>
          <view class="kb-foot">
            <text class="kb-more">查看详情 ›</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import EmptyState from '@/components/EmptyState/EmptyState.vue'
import { getKnowledge } from '@/services/api/index.js'
import { toast } from '@/utils/feedback.js'

const list = ref([])
const categories = ref([])
const activeCat = ref('')
const keyword = ref('')
const loading = ref(false)

const loadList = async () => {
  loading.value = true
  try {
    const data = await getKnowledge({ category: activeCat.value, keyword: keyword.value })
    list.value = data.list
    if (data.categories && categories.value.length === 0) {
      categories.value = data.categories
    }
  } catch (e) {
    toast('知识库加载失败')
  } finally {
    loading.value = false
  }
}

const switchCat = (cat) => {
  activeCat.value = cat
  loadList()
}

const goDetail = (id) => {
  uni.navigateTo({ url: '/pages/knowledge/detail?id=' + id })
}

onLoad((options) => {
  if (options && options.keyword) {
    keyword.value = decodeURIComponent(options.keyword)
  }
})

onMounted(loadList)
</script>

<style lang="scss" scoped>
.kb-page {
  padding-bottom: 60rpx;
}
.search-box {
  display: flex;
  align-items: center;
  gap: 12rpx;
  background: #fff;
  border-radius: $radius-full;
  padding: 0 28rpx;
  height: 76rpx;
  margin-bottom: 20rpx;
  box-shadow: $shadow-sm;
}
.search-icon {
  font-size: 26rpx;
}
.search-input {
  flex: 1;
  font-size: $font-base;
  color: $text-primary;
}
.cat-scroll {
  white-space: nowrap;
  margin-bottom: 24rpx;
}
.cat-list {
  display: inline-flex;
  gap: 14rpx;
  padding: 4rpx;
}
.cat-chip {
  padding: 12rpx 28rpx;
  background: #fff;
  border-radius: $radius-full;
  font-size: $font-sm;
  color: $text-secondary;
  box-shadow: $shadow-sm;
  border: 2rpx solid transparent;
}
.cat-chip.active {
  background: $brand;
  color: #fff;
  font-weight: 600;
}
.kb-list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}
.kb-card {
  display: flex;
  gap: 20rpx;
  padding: 26rpx;
}
.kb-icon {
  width: 88rpx;
  height: 88rpx;
  border-radius: 22rpx;
  background: $brand-soft;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 44rpx;
  flex-shrink: 0;
}
.kb-main {
  flex: 1;
  min-width: 0;
}
.kb-head {
  display: flex;
  align-items: center;
  gap: 12rpx;
  margin-bottom: 8rpx;
}
.kb-name {
  font-size: $font-md;
  font-weight: 700;
  color: $text-primary;
}
.kb-cat {
  font-size: $font-xs;
  color: $brand-dark;
  background: $brand-soft;
  padding: 2rpx 14rpx;
  border-radius: $radius-full;
}
.kb-symptoms {
  font-size: $font-sm;
  color: $text-secondary;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.kb-foot {
  margin-top: 10rpx;
  display: flex;
  justify-content: flex-end;
}
.kb-more {
  font-size: $font-sm;
  color: $brand;
  font-weight: 600;
}
</style>
