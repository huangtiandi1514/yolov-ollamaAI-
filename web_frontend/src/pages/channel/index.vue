<template>
  <view class="channel-page">
    <view class="channel-head">
      <view>
        <text class="title">频道</text>
        <text class="subtitle">与农友保持联系</text>
      </view>
      <view class="add-btn" @click="toggleSearch">{{ showSearch ? '收起' : '＋ 添加好友' }}</view>
    </view>

    <!-- 搜索农友 -->
    <view v-if="showSearch" class="search-panel">
      <view class="search-box">
        <text>🔍</text>
        <input v-model="keyword" placeholder="搜索用户名或昵称" confirm-type="search" @confirm="search" />
        <text v-if="keyword" class="search-action" @click="search">搜索</text>
      </view>
      <view v-if="searched" class="user-results">
        <view v-for="item in results" :key="item.id" class="user-row">
          <image class="avatar-img" :src="avatarOf(item)" mode="aspectFill" @error="onAvatarError" />
          <view class="user-info">
            <text>{{ item.nickname }}</text>
            <text>@{{ item.username }}<text v-if="item.is_demo" class="demo-tag">练习农友</text></text>
          </view>
          <view class="friend-action" :class="item.friendship_status" @click="requestFriend(item)">{{ actionText(item) }}</view>
        </view>
        <text v-if="!results.length" class="empty-inline">没有找到匹配的农友</text>
      </view>
    </view>

    <view class="segment">
      <view :class="{ active: activeTab === 'messages' }" @click="activeTab = 'messages'">消息<text v-if="unreadTotal" class="badge">{{ unreadTotal }}</text></view>
      <view :class="{ active: activeTab === 'contacts' }" @click="activeTab = 'contacts'">联系人</view>
    </view>

    <!-- 消息 -->
    <template v-if="activeTab === 'messages'">
      <view v-if="requests.length" class="new-friends" @click="activeTab = 'contacts'">
        <view class="request-icon">👥</view>
        <text>新的朋友</text>
        <text class="request-num">{{ requests.length }} 个申请</text>
        <text>›</text>
      </view>

      <view
        v-for="item in conversations"
        :key="item.user.id"
        class="conversation"
        @click="openChat(item.user)"
        @longpress="clearChat(item)"
      >
        <view class="avatar-wrap">
          <image class="avatar-img large" :src="avatarOf(item.user)" mode="aspectFill" @error="onAvatarError" />
          <text v-if="item.unread_count" class="unread">{{ item.unread_count }}</text>
        </view>
        <view class="conversation-main">
          <text class="name">{{ item.user.nickname }}<text v-if="item.user.is_demo" class="demo-tag">练习</text></text>
          <text class="preview">{{ item.last_message ? item.last_message.content : '还没有聊天记录，打个招呼吧' }}</text>
        </view>
        <text class="time">{{ item.last_message ? shortTime(item.last_message.created_at) : '' }}</text>
      </view>

      <view v-if="!conversations.length && !loading" class="empty-state">
        <text class="empty-icon">🌽</text>
        <text>还没有好友消息</text>
        <text>去「联系人」添加农友，交流种植经验吧</text>
      </view>
      <view v-else-if="conversations.length" class="list-tip">长按会话可清空聊天记录</view>
    </template>

    <!-- 联系人 -->
    <template v-else>
      <view v-if="requests.length" class="request-card">
        <text class="section-title">新的朋友</text>
        <view v-for="item in requests" :key="item.id" class="user-row">
          <image class="avatar-img" :src="avatarOf(item.user)" mode="aspectFill" @error="onAvatarError" />
          <view class="user-info">
            <text>{{ item.user.nickname }}</text>
            <text>@{{ item.user.username }} 想添加你为好友</text>
          </view>
          <view class="accept-btn" @click="accept(item.id)">接受</view>
          <view class="reject-btn" @click="reject(item.id)">拒绝</view>
        </view>
      </view>

      <!-- 推荐练习农友 -->
      <view v-if="suggestions.length" class="suggest-card">
        <text class="section-title">推荐练习农友 · {{ suggestions.length }}</text>
        <text class="suggest-sub">一键添加后即可聊天，适合熟悉频道功能</text>
        <view v-for="item in suggestions" :key="item.id" class="user-row">
          <image class="avatar-img" :src="avatarOf(item)" mode="aspectFill" @error="onAvatarError" />
          <view class="user-info">
            <text>{{ item.nickname }}</text>
            <text>{{ item.bio || '农业爱好者' }}</text>
          </view>
          <view class="friend-action added" v-if="item.added">已添加</view>
          <view class="friend-action" v-else @click="requestFriend(item, true)">添加</view>
        </view>
      </view>

      <text class="section-title contacts-title">我的好友 · {{ friends.length }}</text>
      <view v-for="item in friends" :key="item.id" class="contact" @click="openChat(item)" @longpress="removeFriendConfirm(item)">
        <image class="avatar-img" :src="avatarOf(item)" mode="aspectFill" @error="onAvatarError" />
        <view class="contact-text">
          <text>{{ item.nickname }}<text v-if="item.is_demo" class="demo-tag">练习</text></text>
          <text v-if="item.bio">{{ item.bio }}</text>
        </view>
        <text>›</text>
      </view>
      <view v-if="!friends.length && !loading" class="empty-state">
        <text class="empty-icon">👋</text>
        <text>还没有好友</text>
        <text>点击右上角添加农友</text>
      </view>
      <view v-else-if="friends.length" class="list-tip">长按好友可删除好友</view>
    </template>
  </view>
</template>

<script>
import {
  acceptFriendRequest,
  clearConversation,
  getConversations,
  getFriendRequests,
  getFriends,
  getSuggestions,
  rejectFriendRequest,
  removeFriend,
  searchUsers,
  sendFriendRequest,
} from '@/api/channel'
import { resolveUrl } from '@/utils/format'

export default {
  data() {
    return {
      activeTab: 'messages',
      showSearch: false,
      keyword: '',
      results: [],
      searched: false,
      requests: [],
      friends: [],
      conversations: [],
      suggestions: [],
      loading: false,
    }
  },
  computed: {
    unreadTotal() {
      return this.conversations.reduce((sum, item) => sum + (item.unread_count || 0), 0)
    },
  },
  onShow() {
    this.loadData()
  },
  onPullDownRefresh() {
    this.loadData(true)
  },
  methods: {
    requireLogin() {
      if (uni.getStorageSync('token')) return true
      uni.navigateTo({ url: '/pages/login/login' })
      return false
    },
    avatarOf(user) {
      const url = resolveUrl(user && user.avatar)
      return url || '/static/default-avatar.png'
    },
    onAvatarError(e) {
      e.target.src = '/static/default-avatar.png'
    },
    async loadData(stopRefresh) {
      if (!this.requireLogin()) return
      this.loading = true
      try {
        const [conversations, friends, requests, suggestions] = await Promise.all([
          getConversations(),
          getFriends(),
          getFriendRequests(),
          getSuggestions({ limit: 8 }),
        ])
        this.conversations = conversations || []
        this.friends = friends || []
        this.requests = (requests && requests.incoming) || []
        this.suggestions = suggestions || []
      } catch (e) {
      } finally {
        this.loading = false
        if (stopRefresh) uni.stopPullDownRefresh()
      }
    },
    toggleSearch() {
      this.showSearch = !this.showSearch
      if (!this.showSearch) {
        this.keyword = ''
        this.results = []
        this.searched = false
      }
    },
    async search() {
      if (!this.requireLogin()) return
      this.searched = true
      try {
        this.results = await searchUsers({ keyword: this.keyword })
      } catch (e) {}
    },
    actionText(item) {
      if (item.friendship_status === 'accepted') return '已是好友'
      if (item.friendship_status === 'pending') return item.is_requester ? '已申请' : '待接受'
      return '添加'
    },
    async requestFriend(item, fromSuggest) {
      if (!this.requireLogin()) return
      if (item.friendship_status === 'accepted' || item.friendship_status === 'pending') return
      try {
        await sendFriendRequest(item.id)
        uni.showToast({ title: '好友申请已发送', icon: 'none' })
        if (fromSuggest) item.added = true
        this.loadData()
      } catch (e) {}
    },
    async accept(id) {
      try {
        await acceptFriendRequest(id)
        uni.showToast({ title: '已添加为好友', icon: 'success' })
        this.loadData()
      } catch (e) {}
    },
    async reject(id) {
      try {
        await rejectFriendRequest(id)
        uni.showToast({ title: '已拒绝', icon: 'none' })
        this.loadData()
      } catch (e) {}
    },
    openChat(friend) {
      const avatar = encodeURIComponent(this.avatarOf(friend))
      uni.navigateTo({
        url: '/pages/channel/chat?id=' + friend.id + '&name=' + encodeURIComponent(friend.nickname || '农友') +
          '&demo=' + (friend.is_demo ? 1 : 0) + '&avatar=' + avatar,
      })
    },
    clearChat(item) {
      uni.showModal({
        title: '清空聊天记录',
        content: '确定清空与「' + item.user.nickname + '」的聊天记录吗？好友关系会保留。',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await clearConversation(item.user.id)
            uni.showToast({ title: '已清空', icon: 'success' })
            this.loadData()
          } catch (e) {}
        },
      })
    },
    removeFriendConfirm(friend) {
      uni.showModal({
        title: '删除好友',
        content: '确定删除好友「' + friend.nickname + '」吗？',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await removeFriend(friend.id)
            uni.showToast({ title: '已删除好友', icon: 'none' })
            this.loadData()
          } catch (e) {}
        },
      })
    },
    initials(user) {
      const name = (user && (user.nickname || user.username)) || '农'
      return name.slice(0, 1)
    },
    shortTime(value) {
      if (!value) return ''
      const d = new Date(String(value).replace(/-/g, '/'))
      if (isNaN(d.getTime())) return ''
      const now = new Date()
      const sameDay = d.toDateString() === now.toDateString()
      const pad = (n) => (n < 10 ? '0' + n : '' + n)
      if (sameDay) return pad(d.getHours()) + ':' + pad(d.getMinutes())
      const yesterday = new Date(now.getTime() - 86400000)
      if (d.toDateString() === yesterday.toDateString()) return '昨天'
      return pad(d.getMonth() + 1) + '-' + pad(d.getDate())
    },
  },
}
</script>

<style lang="scss" scoped>
.channel-page {
  min-height: 100vh;
  padding-bottom: 40rpx;
  background: #f2f6f2;
}

.channel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 26rpx 28rpx 16rpx;

  .title {
    display: block;
    font-size: 38rpx;
    font-weight: 800;
    color: #123b1f;
  }

  .subtitle {
    display: block;
    margin-top: 6rpx;
    color: #7d8d82;
    font-size: 23rpx;
  }

  .add-btn {
    padding: 10rpx 22rpx;
    border-radius: 999rpx;
    background: #fff;
    color: #15803d;
    font-size: 24rpx;
    font-weight: 600;
    box-shadow: 0 2rpx 10rpx rgba(24, 72, 39, 0.08);
  }
}

.search-panel {
  margin: 0 24rpx 16rpx;
  padding: 18rpx;
  background: #fff;
  border-radius: 18rpx;

  .search-box {
    display: flex;
    align-items: center;
    gap: 14rpx;
    padding: 6rpx 20rpx;
    border-radius: 14rpx;
    background: #f1f4f1;

    input {
      flex: 1;
      height: 64rpx;
      font-size: 26rpx;
    }

    .search-action {
      color: #16a34a;
      font-size: 25rpx;
      font-weight: 600;
    }
  }

  .user-results {
    margin-top: 10rpx;
  }
}

.segment {
  display: flex;
  gap: 16rpx;
  margin: 0 24rpx 16rpx;
  padding: 8rpx;
  background: #e6ece7;
  border-radius: 16rpx;

  view {
    flex: 1;
    text-align: center;
    padding: 15rpx;
    font-size: 26rpx;
    color: #65776b;
    border-radius: 10rpx;

    &.active {
      background: #fff;
      color: #16803d;
      font-weight: 700;
      box-shadow: 0 2rpx 10rpx rgba(24, 72, 39, 0.08);
    }
  }

  .badge {
    margin-left: 8rpx;
    padding: 1rpx 9rpx;
    border-radius: 20rpx;
    background: #ef4444;
    color: #fff;
    font-size: 19rpx;
  }
}

.avatar-img {
  width: 76rpx;
  height: 76rpx;
  flex: none;
  border-radius: 50%;
  background: #e3ece5;

  &.large {
    width: 88rpx;
    height: 88rpx;
  }
}

.avatar-wrap {
  position: relative;
  flex: none;

  .unread {
    position: absolute;
    top: -8rpx;
    right: -8rpx;
    min-width: 30rpx;
    height: 30rpx;
    padding: 0 6rpx;
    line-height: 30rpx;
    text-align: center;
    border-radius: 999rpx;
    background: #ef4444;
    color: #fff;
    font-size: 18rpx;
  }
}

.demo-tag {
  margin-left: 10rpx;
  padding: 2rpx 10rpx;
  border-radius: 8rpx;
  background: #dcfce7;
  color: #15803d;
  font-size: 18rpx;
}

.new-friends,
.conversation,
.contact,
.user-row {
  display: flex;
  align-items: center;
  background: #fff;
}

.new-friends {
  margin: 0 24rpx 16rpx;
  padding: 22rpx;
  border-radius: 18rpx;
  gap: 16rpx;
  font-size: 27rpx;

  .request-icon {
    font-size: 34rpx;
  }

  .request-num {
    flex: 1;
    color: #e77817;
    font-size: 22rpx;
    text-align: right;
  }
}

.conversation {
  margin: 0 24rpx 14rpx;
  padding: 20rpx 24rpx;
  border-radius: 18rpx;

  .conversation-main {
    flex: 1;
    min-width: 0;
    margin-left: 18rpx;

    .name,
    .preview {
      display: block;
    }

    .name {
      font-size: 29rpx;
      font-weight: 650;
      color: #22361f;
    }

    .preview {
      margin-top: 8rpx;
      color: #8a978e;
      font-size: 23rpx;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
  }

  .time {
    align-self: flex-start;
    color: #a2ada5;
    font-size: 20rpx;
  }
}

.request-card,
.suggest-card {
  margin: 0 24rpx 18rpx;
  padding: 18rpx 18rpx 6rpx;
  background: #fff;
  border-radius: 18rpx;
}

.section-title {
  display: block;
  padding: 8rpx 0 14rpx;
  font-size: 26rpx;
  font-weight: 700;
  color: #22361f;
}

.suggest-sub {
  display: block;
  margin: -6rpx 0 12rpx;
  color: #93a096;
  font-size: 21rpx;
}

.user-row {
  padding: 14rpx 0;
  border-bottom: 1rpx solid #eff2ef;

  .user-info {
    flex: 1;
    min-width: 0;
    margin-left: 16rpx;

    text {
      display: block;
      font-size: 27rpx;

      &:last-child {
        margin-top: 6rpx;
        font-size: 21rpx;
        color: #8a978e;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
    }
  }

  .friend-action,
  .accept-btn,
  .reject-btn {
    padding: 10rpx 18rpx;
    border-radius: 12rpx;
    background: #16a34a;
    color: #fff;
    font-size: 22rpx;

    &.accepted,
    &.pending,
    &.added {
      background: #edf1ed;
      color: #849187;
    }
  }

  .reject-btn {
    margin-left: 12rpx;
    background: #f4f5f4;
    color: #8a978e;
  }
}

.contacts-title {
  margin: 12rpx 26rpx 4rpx;
}

.contact {
  margin: 0 24rpx 12rpx;
  padding: 18rpx 24rpx;
  border-radius: 18rpx;

  .contact-text {
    flex: 1;
    margin-left: 18rpx;
    min-width: 0;

    text {
      display: block;
      font-size: 27rpx;

      &:last-child {
        margin-top: 6rpx;
        color: #94a098;
        font-size: 21rpx;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
    }
  }
}

.empty-state {
  padding: 110rpx 20rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #849187;
  font-size: 27rpx;

  .empty-icon {
    font-size: 68rpx;
    margin-bottom: 18rpx;
  }

  text:last-child {
    margin-top: 10rpx;
    font-size: 23rpx;
    color: #a5afa7;
  }
}

.empty-inline {
  display: block;
  padding: 24rpx 0 8rpx;
  text-align: center;
  color: #9aa69e;
  font-size: 23rpx;
}

.list-tip {
  padding: 12rpx 0 20rpx;
  text-align: center;
  color: #adb7b0;
  font-size: 20rpx;
}
</style>
