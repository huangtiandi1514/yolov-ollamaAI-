<template>
  <view class="community-page">
    <!-- 搜索 -->
    <view class="search-bar">
      <view class="search-box">
        <text class="search-icon">🔍</text>
        <input
          class="search-input"
          v-model="keyword"
          placeholder="搜索帖子…"
          confirm-type="search"
          @confirm="onSearch"
        />
        <view v-if="keyword" class="clear" @click="clearSearch">✕</view>
      </view>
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
      <PostCard v-for="p in list" :key="p.id" :item="p" />
      <StateBox v-if="loading" type="loading" />
      <StateBox v-else-if="!list.length" type="empty" text="暂无帖子，来发布第一帖吧" />
      <view v-else-if="finished && list.length" class="load-tip">— 没有更多了 —</view>
      <view v-else class="load-tip">上拉加载更多</view>
    </view>

    <!-- 发布按钮 -->
    <view class="fab" @click="goPublish">
      <text class="fab-icon">＋</text>
      <text class="fab-text">发布</text>
    </view>
  </view>
</template>

<script>
import { getPosts } from '@/api/posts'
import PostCard from '@/components/PostCard.vue'
import StateBox from '@/components/StateBox.vue'

const CATEGORIES = ['推荐', '最新', '热门', '种植技术', '病虫害', '农机', '农产品', '经验交流']

export default {
  components: { PostCard, StateBox },
  data() {
    return {
      categories: CATEGORIES,
      category: '推荐',
      keyword: '',
      list: [],
      page: 1,
      pageSize: 10,
      loading: false,
      finished: false,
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
        const data = await getPosts({
          page: this.page,
          page_size: this.pageSize,
          keyword: this.keyword,
          category: this.category,
          sort: this.sortValue,
        })
        const items = data.list || []
        this.list = reset ? items : this.list.concat(items)
        this.finished = !data.has_more
        this.page = (data.page || this.page) + 1
      } catch (e) {
        // 已由 request 层提示
      } finally {
        this.loading = false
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
    goPublish() {
      const token = uni.getStorageSync('token')
      if (!token) {
        uni.showToast({ title: '请先登录', icon: 'none' })
        uni.navigateTo({ url: '/pages/login/login' })
        return
      }
      uni.navigateTo({ url: '/pages/community/publish' })
    },
  },
  computed: {
    sortValue() {
      if (this.category === '热门') return 'hot'
      return 'latest'
    },
  },
}
</script>

<style lang="scss" scoped>
.community-page {
  padding-bottom: 140rpx;
}

.search-bar {
  padding: 20rpx 24rpx;
  background: #fff;

  .search-box {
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

.fab {
  position: fixed;
  right: 32rpx;
  bottom: 120rpx;
  background: #16a34a;
  color: #fff;
  border-radius: 44rpx;
  padding: 18rpx 36rpx;
  display: flex;
  align-items: center;
  box-shadow: 0 8rpx 24rpx rgba(47, 158, 68, 0.4);
  z-index: 10;

  .fab-icon {
    font-size: 36rpx;
    margin-right: 8rpx;
  }

  .fab-text {
    font-size: 28rpx;
    font-weight: 600;
  }
}
</style>
