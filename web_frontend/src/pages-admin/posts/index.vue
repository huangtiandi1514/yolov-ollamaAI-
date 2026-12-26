<template>
  <view class="admin-posts">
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
            placeholder="搜索帖子标题 / 内容"
            confirm-type="search"
            @confirm="onSearch"
          />
          <view class="search-btn" @click="onSearch">搜索</view>
        </view>
      </view>

      <view class="list">
        <view v-for="p in list" :key="p.id" class="post-item card">
          <view class="post-head">
            <text class="post-title" @click="goDetail(p)">{{ p.title }}</text>
            <text class="post-cat">{{ p.category }}</text>
          </view>
          <view class="post-content">{{ p.content }}</view>
          <view class="post-meta">
            <text>作者：{{ p.user ? p.user.nickname : '未知' }}</text>
            <text>浏览 {{ p.view_count || 0 }}</text>
            <text>点赞 {{ p.like_count || 0 }}</text>
            <text>评论 {{ p.comment_count || 0 }}</text>
            <text>{{ formatTime(p.created_at) }}</text>
          </view>
          <view class="post-actions">
            <view class="action-btn" @click="goDetail(p)">查看</view>
            <view class="action-btn danger" @click="removePost(p)">删除</view>
          </view>
        </view>

        <StateBox v-if="loading" type="loading" />
        <StateBox v-else-if="!list.length" type="empty" text="暂无帖子" />
        <view v-else-if="finished && list.length" class="load-tip">— 没有更多了 —</view>
        <view v-else class="load-tip">上拉加载更多</view>
      </view>
    </template>
  </view>
</template>

<script>
import { getAdminPosts } from '@/api/admin'
import { deletePost } from '@/api/posts'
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
        const data = await getAdminPosts({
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
    goDetail(p) {
      uni.navigateTo({ url: '/pages/community/detail?id=' + p.id })
    },
    removePost(p) {
      uni.showModal({
        title: '提示',
        content: '确定删除帖子《' + p.title + '》吗？其评论也将被删除。',
        confirmColor: '#dd524d',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await deletePost(p.id)
            this.list = this.list.filter((x) => x.id !== p.id)
            uni.showToast({ title: '已删除', icon: 'success' })
          } catch (e) {}
        },
      })
    },
  },
}
</script>

<style lang="scss" scoped>
.admin-posts {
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

  .post-item {
    .post-head {
      display: flex;
      align-items: center;

      .post-title {
        flex: 1;
        font-size: 30rpx;
        font-weight: 600;
        color: #123b1f;
      }

      .post-cat {
        font-size: 22rpx;
        color: #16a34a;
        background: #dcfce7;
        padding: 4rpx 14rpx;
        border-radius: 8rpx;
      }
    }

    .post-content {
      margin-top: 12rpx;
      font-size: 26rpx;
      color: #55645a;
      display: -webkit-box;
      -webkit-box-orient: vertical;
      -webkit-line-clamp: 2;
      overflow: hidden;
      white-space: pre-wrap;
    }

    .post-meta {
      margin-top: 12rpx;
      display: flex;
      flex-wrap: wrap;
      font-size: 22rpx;
      color: #9aa89c;

      text {
        margin-right: 20rpx;
      }
    }

    .post-actions {
      margin-top: 12rpx;
      display: flex;
      justify-content: flex-end;

      .action-btn {
        font-size: 24rpx;
        color: #16a34a;
        padding: 8rpx 24rpx;
        border: 2rpx solid #16a34a;
        border-radius: 30rpx;
        margin-left: 16rpx;

        &.danger {
          color: #dd524d;
          border-color: #dd524d;
        }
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
