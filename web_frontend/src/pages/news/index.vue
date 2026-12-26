<template>
  <view class="news-page">
    <!-- 搜索 -->
    <view class="search-bar">
      <view class="search-box">
        <text class="search-icon">🔍</text>
        <input
          class="search-input"
          v-model="keyword"
          placeholder="搜索农业资讯、种植技术、农产品…"
          confirm-type="search"
          @confirm="onSearch"
        />
        <view v-if="keyword" class="clear" @click="clearSearch">✕</view>
      </view>
      <view class="search-btn" @click="onSearch">搜索</view>
    </view>

    <!-- 分类 -->
    <scroll-view class="category-scroll" scroll-x>
      <view class="category-list">
        <view
          v-for="c in categories"
          :key="c"
          class="category-item"
          :class="{ active: category === c }"
          @click="selectCategory(c)"
        >
          {{ c }}
        </view>
      </view>
    </scroll-view>

    <!-- 列表 -->
    <view class="list">
      <NewsCard v-for="n in list" :key="n.id" :item="n" />
      <StateBox v-if="loading" type="loading" />
      <StateBox v-else-if="!list.length" type="empty" text="暂无相关资讯" />
      <view v-else-if="finished && list.length" class="load-tip">— 没有更多了 —</view>
      <view v-else class="load-tip">上拉加载更多</view>
    </view>
  </view>
</template>

<script>
import { getNews } from '@/api/news'
import NewsCard from '@/components/NewsCard.vue'
import StateBox from '@/components/StateBox.vue'

const CATEGORIES = ['全部', '农业政策', '种植技术', '农业科技', '玉米', '水稻', '小麦', '蔬菜', '病虫害']

export default {
  components: { NewsCard, StateBox },
  data() {
    return {
      categories: CATEGORIES,
      category: '全部',
      keyword: '',
      list: [],
      page: 1,
      pageSize: 10,
      total: 0,
      loading: false,
      finished: false,
      firstLoad: true,
    }
  },
  onLoad() {
    this.loadData(true)
  },
  onPullDownRefresh() {
    this.loadData(true)
  },
  onReachBottom() {
    this.loadMore()
  },
  methods: {
    async loadData(reset) {
      if (reset) {
        this.page = 1
        this.finished = false
        this.loading = true
      }
      try {
        const data = await getNews({
          page: this.page,
          page_size: this.pageSize,
          keyword: this.keyword,
          category: this.category === '全部' ? '' : this.category,
        })
        const items = data.list || []
        this.total = data.total || 0
        this.list = reset ? items : this.list.concat(items)
        this.finished = !data.has_more
        this.page = (data.page || this.page) + 1
      } catch (e) {
        if (!this.list.length) {
          this.finished = false
        }
      } finally {
        this.loading = false
        this.firstLoad = false
        uni.stopPullDownRefresh()
      }
    },
    loadMore() {
      if (this.loading || this.finished) return
      this.loadData(false)
    },
    onSearch() {
      this.loadData(true)
    },
    clearSearch() {
      this.keyword = ''
      this.loadData(true)
    },
    selectCategory(c) {
      if (this.category === c) return
      this.category = c
      this.loadData(true)
    },
  },
}
</script>

<style lang="scss" scoped>
.news-page {
  padding-bottom: 30rpx;
}

.search-bar {
  display: flex;
  align-items: center;
  padding: 20rpx 24rpx;
  background: #fff;

  .search-box {
    flex: 1;
    display: flex;
    align-items: center;
    background: #f3f6f3;
    border-radius: 40rpx;
    padding: 14rpx 24rpx;

    .search-icon {
      margin-right: 12rpx;
    }

    .search-input {
      flex: 1;
      font-size: 26rpx;
    }

    .clear {
      color: #b0bab2;
      padding: 0 8rpx;
    }
  }

  .search-btn {
    margin-left: 20rpx;
    color: #16a34a;
    font-size: 28rpx;
    font-weight: 600;
  }
}

.category-scroll {
  white-space: nowrap;
  background: #fff;
  padding-bottom: 16rpx;

  .category-list {
    display: inline-flex;
    padding: 0 24rpx;

    .category-item {
      padding: 10rpx 28rpx;
      margin-right: 16rpx;
      border-radius: 32rpx;
      font-size: 26rpx;
      color: #55645a;
      background: #f3f6f3;
      white-space: nowrap;

      &.active {
        background: #16a34a;
        color: #fff;
        font-weight: 600;
      }
    }
  }
}

.list {
  padding: 20rpx 24rpx 0;
}

.load-tip {
  text-align: center;
  color: #b0bab2;
  font-size: 24rpx;
  padding: 24rpx 0;
}
</style>
