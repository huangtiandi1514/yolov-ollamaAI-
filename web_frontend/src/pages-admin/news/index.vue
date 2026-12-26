<template>
  <view class="admin-news">
    <view v-if="!isAdminUser" class="forbidden">
      <view class="forbidden-icon">🔒</view>
      <view class="forbidden-text">无权限访问</view>
    </view>
    <template v-else>
      <view class="toolbar">
        <view class="search-box">
          <input
            class="search-input"
            v-model="keyword"
            placeholder="搜索新闻标题 / 摘要"
            confirm-type="search"
            @confirm="onSearch"
          />
          <view class="search-btn" @click="onSearch">搜索</view>
        </view>
        <view class="add-btn" @click="goEdit()">＋ 新增新闻</view>
      </view>

      <view class="list">
        <view v-for="n in list" :key="n.id" class="news-item card">
          <image v-if="n.cover" class="cover" :src="resolveUrl(n.cover)" mode="aspectFill" />
          <view class="info">
            <view class="title">{{ n.title }}</view>
            <view class="sub">{{ n.category }} · {{ n.source }} · 阅读 {{ n.view_count || 0 }}</view>
          </view>
          <view class="actions">
            <view class="action-btn" @click="goEdit(n)">编辑</view>
            <view class="action-btn danger" @click="removeNews(n)">删除</view>
          </view>
        </view>

        <StateBox v-if="loading" type="loading" />
        <StateBox v-else-if="!list.length" type="empty" text="暂无新闻" />
        <view v-else-if="finished && list.length" class="load-tip">— 没有更多了 —</view>
        <view v-else class="load-tip">上拉加载更多</view>
      </view>
    </template>
  </view>
</template>

<script>
import { deleteNews, getNews } from '@/api/news'
import { resolveUrl } from '@/utils/format'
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
    resolveUrl,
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
    goEdit(n) {
      const url = n ? '/pages-admin/news/edit?id=' + n.id : '/pages-admin/news/edit'
      uni.navigateTo({ url })
    },
    removeNews(n) {
      uni.showModal({
        title: '提示',
        content: '确定删除新闻《' + n.title + '》吗？',
        confirmColor: '#dd524d',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await deleteNews(n.id)
            this.list = this.list.filter((x) => x.id !== n.id)
            uni.showToast({ title: '已删除', icon: 'success' })
          } catch (e) {}
        },
      })
    },
  },
}
</script>

<style lang="scss" scoped>
.admin-news {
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

.toolbar {
  background: #fff;
  padding: 20rpx 24rpx;
  display: flex;
  align-items: center;

  .search-box {
    flex: 1;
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

  .add-btn {
    margin-left: 20rpx;
    background: #16a34a;
    color: #fff;
    border-radius: 40rpx;
    padding: 12rpx 28rpx;
    font-size: 26rpx;
    font-weight: 600;
  }
}

.list {
  padding: 20rpx 24rpx 0;

  .news-item {
    display: flex;
    align-items: center;

    .cover {
      width: 140rpx;
      height: 100rpx;
      border-radius: 12rpx;
      background: #dcfce7;
      flex-shrink: 0;
    }

    .info {
      flex: 1;
      margin-left: 20rpx;
      min-width: 0;

      .title {
        font-size: 28rpx;
        font-weight: 600;
        color: #123b1f;
        display: -webkit-box;
        -webkit-box-orient: vertical;
        -webkit-line-clamp: 2;
        overflow: hidden;
      }

      .sub {
        margin-top: 6rpx;
        font-size: 22rpx;
        color: #9aa89c;
      }
    }

    .actions {
      display: flex;
      flex-direction: column;

      .action-btn {
        font-size: 22rpx;
        color: #16a34a;
        padding: 6rpx 0;
        text-align: right;

        &.danger {
          color: #dd524d;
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
