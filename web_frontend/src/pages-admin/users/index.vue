<template>
  <view class="admin-users">
    <view v-if="!isAdminUser" class="forbidden">
      <view class="forbidden-icon">🔒</view>
      <view class="forbidden-text">无权限访问</view>
    </view>
    <template v-else>
      <!-- 搜索 -->
      <view class="search-bar">
        <view class="search-box">
          <input
            class="search-input"
            v-model="keyword"
            placeholder="搜索用户名 / 昵称 / 邮箱"
            confirm-type="search"
            @confirm="onSearch"
          />
          <view class="search-btn" @click="onSearch">搜索</view>
        </view>
      </view>

      <view class="list">
        <view v-for="u in list" :key="u.id" class="user-item card">
          <image class="avatar" :src="resolveUrl(u.avatar) || '/static/default-avatar.png'" mode="aspectFill" @error="onAvatarError" />
          <view class="info">
            <view class="name-row">
              <text class="name">{{ u.nickname || u.username }}</text>
              <text class="role-badge" :class="u.role === 'admin' ? 'admin' : 'user'">
                {{ u.role === 'admin' ? '管理员' : '用户' }}
              </text>
              <text class="status-badge" :class="u.status === 'active' ? 'active' : 'disabled'">
                {{ u.status === 'active' ? '正常' : '禁用' }}
              </text>
            </view>
            <view class="sub">@{{ u.username }} · ID:{{ u.id }}</view>
            <view class="sub">注册于 {{ formatTime(u.created_at) }}</view>
          </view>
          <view class="actions">
            <view class="action-btn" @click="toggleRole(u)">{{ u.role === 'admin' ? '取消管理' : '设为管理' }}</view>
            <view class="action-btn" :class="u.status === 'active' ? 'danger' : 'ok'" @click="toggleStatus(u)">
              {{ u.status === 'active' ? '禁用' : '启用' }}
            </view>
            <view class="action-btn danger" @click="removeUser(u)">删除</view>
          </view>
        </view>

        <StateBox v-if="loading" type="loading" />
        <StateBox v-else-if="!list.length" type="empty" text="暂无用户" />
        <view v-else-if="finished && list.length" class="load-tip">— 没有更多了 —</view>
        <view v-else class="load-tip">上拉加载更多</view>
      </view>
    </template>
  </view>
</template>

<script>
import { deleteAdminUser, getAdminUsers, updateAdminUser } from '@/api/admin'
import { formatTime, resolveUrl } from '@/utils/format'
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
    resolveUrl,
    onAvatarError(e) {
      e.target.src = '/static/default-avatar.png'
    },
    async loadData(reset) {
      if (reset) {
        this.page = 1
        this.finished = false
        this.loading = true
      }
      try {
        const data = await getAdminUsers({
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
    async toggleRole(u) {
      const nextRole = u.role === 'admin' ? 'user' : 'admin'
      uni.showModal({
        title: '提示',
        content: '确定' + (nextRole === 'admin' ? '将 TA 设为管理员' : '取消 TA 的管理员权限') + '吗？',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await updateAdminUser(u.id, { role: nextRole })
            u.role = nextRole
            uni.showToast({ title: '已更新', icon: 'success' })
          } catch (e) {}
        },
      })
    },
    async toggleStatus(u) {
      const next = u.status === 'active' ? 'disabled' : 'active'
      uni.showModal({
        title: '提示',
        content: next === 'disabled' ? '确定禁用该账号吗？' : '确定启用该账号吗？',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await updateAdminUser(u.id, { status: next })
            u.status = next
            uni.showToast({ title: '已更新', icon: 'success' })
          } catch (e) {}
        },
      })
    },
    removeUser(u) {
      uni.showModal({
        title: '危险操作',
        content: '删除用户将同时删除其发布的帖子和评论，确定删除 ' + u.username + ' 吗？',
        confirmColor: '#dd524d',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await deleteAdminUser(u.id)
            this.list = this.list.filter((x) => x.id !== u.id)
            uni.showToast({ title: '已删除', icon: 'success' })
          } catch (e) {}
        },
      })
    },
  },
}
</script>

<style lang="scss" scoped>
.admin-users {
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

  .user-item {
    display: flex;
    align-items: center;

    .avatar {
      width: 80rpx;
      height: 80rpx;
      border-radius: 50%;
      background: #dcfce7;
      flex-shrink: 0;
    }

    .info {
      flex: 1;
      margin-left: 20rpx;
      min-width: 0;

      .name-row {
        display: flex;
        align-items: center;
        flex-wrap: wrap;

        .name {
          font-size: 30rpx;
          font-weight: 600;
          color: #123b1f;
          margin-right: 12rpx;
        }

        .role-badge {
          font-size: 20rpx;
          padding: 2rpx 12rpx;
          border-radius: 8rpx;
          margin-right: 8rpx;

          &.admin {
            color: #7e57c2;
            background: #ede7f6;
          }

          &.user {
            color: #16a34a;
            background: #dcfce7;
          }
        }

        .status-badge {
          font-size: 20rpx;
          padding: 2rpx 12rpx;
          border-radius: 8rpx;

          &.active {
            color: #16a34a;
            background: #dcfce7;
          }

          &.disabled {
            color: #dd524d;
            background: #fdecea;
          }
        }
      }

      .sub {
        font-size: 22rpx;
        color: #9aa89c;
        margin-top: 4rpx;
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

        &.ok {
          color: #16a34a;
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
