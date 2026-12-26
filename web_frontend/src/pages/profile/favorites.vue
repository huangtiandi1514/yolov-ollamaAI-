<template>
  <view class="fav-page">
    <view class="tabs" v-if="mode === 'posts'">
      <view class="tab" :class="{ active: tab === 'all' }" @click="switchTab('all')">全部</view>
      <view class="tab" :class="{ active: tab === 'mine' }" @click="switchTab('mine')">我的</view>
    </view>

    <view class="list">
      <PostCard v-for="p in list" :key="p.id" :item="p" />
      <StateBox v-if="loading" type="loading" />
      <StateBox v-else-if="!list.length" type="empty" :text="emptyText" />
      <view v-else-if="finished && list.length" class="load-tip">— 没有更多了 —</view>
      <view v-else class="load-tip">上拉加载更多</view>
    </view>
  </view>
</template>

<script>
import { getMyFavorites, getMyPosts } from '@/api/user'
import PostCard from '@/components/PostCard.vue'
import StateBox from '@/components/StateBox.vue'

export default {
  components: { PostCard, StateBox },
  data() {
    return {
      mode: 'favorites', // favorites / posts
      tab: 'all',
      list: [],
      page: 1,
      pageSize: 10,
      loading: false,
      finished: false,
    }
  },
  computed: {
    emptyText() {
      if (this.mode === 'posts') return this.tab === 'mine' ? '你还没有发布帖子' : '暂无帖子'
      return '还没有收藏任何帖子'
    },
  },
  onLoad(options) {
    if (options.mode === 'posts') {
      this.mode = 'posts'
      uni.setNavigationBarTitle({ title: '我的帖子' })
    } else {
      uni.setNavigationBarTitle({ title: '我的收藏' })
    }
    this.loadData(true)
  },
  onPullDownRefresh() {
    this.loadData(true)
  },
  onReachBottom() {
    this.loadMore()
  },
  methods: {
    switchTab(t) {
      if (this.tab === t) return
      this.tab = t
      this.loadData(true)
    },
    async loadData(reset) {
      if (reset) {
        this.page = 1
        this.finished = false
        this.loading = true
      }
      try {
        let data
        if (this.mode === 'posts' && this.tab === 'mine') {
          data = await getMyPosts({ page: this.page, page_size: this.pageSize })
        } else {
          data = await getMyFavorites({ page: this.page, page_size: this.pageSize })
        }
        const items = data.list || []
        this.list = reset ? items : this.list.concat(items)
        this.finished = !data.has_more
        this.page = (data.page || this.page) + 1
      } catch (e) {
      } finally {
        this.loading = false
        uni.stopPullDownRefresh()
      }
    },
    loadMore() {
      if (this.loading || this.finished) return
      this.loadData(false)
    },
  },
}
</script>

<style lang="scss" scoped>
.fav-page {
  padding-bottom: 40rpx;
}

.tabs {
  display: flex;
  background: #fff;
  padding: 16rpx 24rpx;

  .tab {
    margin-right: 32rpx;
    font-size: 30rpx;
    color: #6f8175;
    padding-bottom: 8rpx;

    &.active {
      color: #16a34a;
      font-weight: 700;
      border-bottom: 4rpx solid #16a34a;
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
