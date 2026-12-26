<template>
  <view class="admin-comments">
    <view v-if="!isAdminUser" class="forbidden">
      <view class="forbidden-icon">🔒</view>
      <view class="forbidden-text">无权限访问</view>
    </view>
    <template v-else>
      <view class="search-bar">
        <view class="search-box">
          <input
            class="search-input"
            v-model="keyword"
            placeholder="搜索评论内容"
            confirm-type="search"
            @confirm="onSearch"
          />
          <view class="search-btn" @click="onSearch">搜索</view>
        </view>
      </view>

      <view class="list">
        <view v-for="c in list" :key="c.id" class="comment-item card">
          <view class="comment-head">
            <text class="nick">{{ c.user ? c.user.nickname : '匿名用户' }}</text>
            <text class="time">{{ formatTime(c.created_at) }}</text>
            <text class="reply-tag" v-if="c.parent_id">回复</text>
          </view>
          <view class="content">{{ c.content }}</view>
          <view class="post-info" @click="goPost(c)">所在帖子：{{ c.post_title }}</view>
          <view class="actions">
            <view class="action-btn danger" @click="removeComment(c)">删除</view>
          </view>
        </view>

        <StateBox v-if="loading" type="loading" />
        <StateBox v-else-if="!list.length" type="empty" text="暂无评论" />
        <view v-else-if="finished && list.length" class="load-tip">— 没有更多了 —</view>
        <view v-else class="load-tip">上拉加载更多</view>
      </view>
    </template>
  </view>
</template>

<script>
import { getAdminComments } from '@/api/admin'
import { deleteComment } from '@/api/posts'
import { formatTime } from '@/utils/format'
import { isAdmin } from '@/utils/auth'
import StateBox from '@/components/StateBox.vue'

export default {
  components: { StateBox },
  data() {
    return {
      isAdminUser: false,
      keyword: '',
      list: [],
      page: 1,
      pageSize: 10,
      loading: false,
      finished: false,
    }
  },
  onShow() {
    this.isAdminUser = isAdmin()
    if (this.isAdminUser) this.loadData(true)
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
        const data = await getAdminComments({
          page: this.page,
          page_size: this.pageSize,
          keyword: this.keyword,
        })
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
    onSearch() {
      this.loadData(true)
    },
    goPost(c) {
      uni.navigateTo({ url: '/pages/community/detail?id=' + c.post_id })
    },
    removeComment(c) {
      uni.showModal({
        title: '提示',
        content: '确定删除这条评论吗？',
        confirmColor: '#dd524d',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await deleteComment(c.id)
            this.list = this.list.filter((x) => x.id !== c.id)
            uni.showToast({ title: '已删除', icon: 'success' })
          } catch (e) {}
        },
      })
    },
  },
}
</script>

<style lang="scss" scoped>
.admin-comments {
  padding-bottom: 40rpx;
}

.forbidden {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 200rpx;

  .forbidden-icon {
    font-size: 100rpx;
  }

  .forbidden-text {
    margin-top: 24rpx;
    font-size: 32rpx;
    color: #24332a;
  }
}

.search-bar {
  background: #fff;
  padding: 20rpx 24rpx;

  .search-box {
    display: flex;
    align-items: center;
    background: #f3f6f3;
    border-radius: 40rpx;
    padding: 12rpx 24rpx;

    .search-input {
      flex: 1;
      font-size: 26rpx;
    }

    .search-btn {
      color: #16a34a;
      font-size: 26rpx;
      font-weight: 600;
      margin-left: 12rpx;
    }
  }
}

.list {
  padding: 20rpx 24rpx 0;

  .comment-item {
    .comment-head {
      display: flex;
      align-items: center;

      .nick {
        font-size: 28rpx;
        font-weight: 600;
        color: #123b1f;
      }

      .time {
        margin-left: 16rpx;
        font-size: 22rpx;
        color: #b0bab2;
      }

      .reply-tag {
        margin-left: 12rpx;
        font-size: 20rpx;
        color: #7e57c2;
        background: #ede7f6;
        padding: 2rpx 12rpx;
        border-radius: 8rpx;
      }
    }

    .content {
      margin-top: 10rpx;
      font-size: 28rpx;
      color: #2c3e2d;
      white-space: pre-wrap;
    }

    .post-info {
      margin-top: 12rpx;
      font-size: 24rpx;
      color: #16a34a;
    }

    .actions {
      margin-top: 12rpx;
      display: flex;
      justify-content: flex-end;

      .action-btn {
        font-size: 24rpx;
        color: #dd524d;
        border: 2rpx solid #dd524d;
        border-radius: 30rpx;
        padding: 8rpx 28rpx;
      }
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
