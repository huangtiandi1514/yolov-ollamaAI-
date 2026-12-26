<template>
  <view class="history-page">
    <view class="list">
      <view v-for="h in list" :key="h.id" class="history-item card" @click="goContent(h)">
        <view class="history-head">
          <text class="type-tag" :class="h.content_type === 'news' ? 'news' : 'post'">
            {{ h.content_type === 'news' ? '资讯' : '帖子' }}
          </text>
          <text class="time">{{ formatTime(h.created_at) }}</text>
          <text class="del" @click.stop="removeItem(h)">删除</text>
        </view>
        <view class="history-title">{{ h.content ? h.content.title : '(内容已删除)' }}</view>
        <view class="history-summary" v-if="h.content">
          {{ h.content_type === 'news' ? h.content.summary : h.content.content }}
        </view>
      </view>

      <StateBox v-if="loading" type="loading" />
      <StateBox v-else-if="!list.length" type="empty" text="暂无浏览记录" />
      <view v-else-if="finished && list.length" class="load-tip">— 没有更多了 —</view>
      <view v-else class="load-tip">上拉加载更多</view>
    </view>
  </view>
</template>

<script>
import { deleteHistory, getMyHistory } from '@/api/user'
import { formatTime } from '@/utils/format'
import StateBox from '@/components/StateBox.vue'

export default {
  components: { StateBox },
  data() {
    return {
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
    formatTime,
    async loadData(reset) {
      if (reset) {
        this.page = 1
        this.finished = false
        this.loading = true
      }
      try {
        const data = await getMyHistory({ page: this.page, page_size: this.pageSize })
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
    goContent(h) {
      if (!h.content) return
      if (h.content_type === 'news') {
        uni.navigateTo({ url: '/pages/news/detail?id=' + h.content_id })
      } else {
        uni.navigateTo({ url: '/pages/community/detail?id=' + h.content_id })
      }
    },
    removeItem(h) {
      uni.showModal({
        title: '提示',
        content: '确定删除这条浏览记录吗？',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await deleteHistory(h.id)
            this.list = this.list.filter((x) => x.id !== h.id)
            uni.showToast({ title: '已删除', icon: 'success' })
          } catch (e) {}
        },
      })
    },
  },
}
</script>

<style lang="scss" scoped>
.history-page {
  padding: 24rpx;

  .history-item {
    .history-head {
      display: flex;
      align-items: center;

      .type-tag {
        font-size: 22rpx;
        padding: 4rpx 14rpx;
        border-radius: 8rpx;

        &.news {
          color: #16a34a;
          background: #dcfce7;
        }

        &.post {
          color: #7e57c2;
          background: #ede7f6;
        }
      }

      .time {
        margin-left: 16rpx;
        font-size: 22rpx;
        color: #b0bab2;
        flex: 1;
      }

      .del {
        font-size: 22rpx;
        color: #dd524d;
      }
    }

    .history-title {
      margin-top: 12rpx;
      font-size: 30rpx;
      font-weight: 600;
      color: #123b1f;
    }

    .history-summary {
      margin-top: 8rpx;
      font-size: 26rpx;
      color: #6f8175;
      display: -webkit-box;
      -webkit-box-orient: vertical;
      -webkit-line-clamp: 2;
      overflow: hidden;
    }
  }
}

.load-tip {
  text-align: center;
  color: #b0bab2;
  font-size: 24rpx;
  padding: 24rpx 0;
}
</style>
