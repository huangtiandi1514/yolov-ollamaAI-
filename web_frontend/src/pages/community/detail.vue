<template>
  <view class="detail-page">
    <view v-if="loading" class="page-container">
      <StateBox type="loading" />
    </view>
    <view v-else-if="error" class="page-container">
      <StateBox type="error" text="加载失败，请重试" :retry="true" @retry="loadData" />
    </view>
    <template v-else-if="post.id">
      <!-- 帖子主体 -->
      <view class="card post-card">
        <view class="head">
          <image class="avatar" :src="authorAvatar" mode="aspectFill" @error="onAvatarError" />
          <view class="user-info">
            <text class="nickname">{{ post.user ? post.user.nickname : '匿名用户' }}</text>
            <text class="time">{{ time }}</text>
          </view>
          <text class="tag">{{ post.category }}</text>
        </view>
        <view class="title">{{ post.title }}</view>
        <view class="content">{{ post.content }}</view>
        <view class="images" v-if="post.images && post.images.length">
          <image
            v-for="(img, idx) in post.images"
            :key="idx"
            class="post-img"
            :class="{ single: post.images.length === 1 }"
            :src="resolveUrl(img)"
            mode="aspectFill"
            @click="previewImage(idx)"
          />
        </view>
        <view class="counts">
          <text>浏览 {{ post.view_count || 0 }}</text>
          <text>点赞 {{ post.like_count || 0 }}</text>
          <text>评论 {{ post.comment_count || 0 }}</text>
          <text>分享 {{ post.share_count || 0 }}</text>
        </view>
        <view v-if="canDeletePost" class="delete-post" @click="removePost">删除帖子</view>
      </view>

      <!-- 点赞 / 收藏 -->
      <view class="action-bar">
        <view class="action-item" :class="{ active: post.is_liked }" @click="toggleLike">
          <text class="action-icon">{{ post.is_liked ? '❤️' : '🤍' }}</text>
          <text>{{ post.is_liked ? '已点赞' : '点赞' }}</text>
        </view>
        <view class="action-item" :class="{ active: post.is_favorited }" @click="toggleFavorite">
          <text class="action-icon">{{ post.is_favorited ? '⭐' : '☆' }}</text>
          <text>{{ post.is_favorited ? '已收藏' : '收藏' }}</text>
        </view>
        <view class="action-item" @click="focusComment">
          <text class="action-icon">💬</text>
          <text>评论</text>
        </view>
      </view>

      <!-- 评论区 -->
      <view class="card comment-section">
        <view class="section-title">
          <view class="title-left"><view class="bar"></view>评论（{{ commentTotal }}）</view>
        </view>
        <view v-for="c in comments" :key="c.id" class="comment-item">
          <image class="comment-avatar" :src="commentAvatar(c)" mode="aspectFill" @error="onAvatarError" />
          <view class="comment-body">
            <view class="comment-head">
              <text class="comment-nick">{{ c.user ? c.user.nickname : '匿名用户' }}</text>
              <text class="comment-time">{{ formatTime(c.created_at) }}</text>
              <view v-if="canDeleteComment(c)" class="comment-del" @click="removeComment(c)">删除</view>
            </view>
            <view class="comment-content">{{ c.content }}</view>
            <view class="reply-btn" @click="startReply(c)">回复</view>
            <view v-if="c.replies && c.replies.length" class="replies">
              <view v-for="r in c.replies" :key="r.id" class="reply-item">
                <text class="reply-nick">{{ r.user ? r.user.nickname : '匿名用户' }}</text>
                <text class="reply-content">：{{ r.content }}</text>
                <text class="reply-time">{{ formatTime(r.created_at) }}</text>
                <view v-if="canDeleteComment(r)" class="comment-del" @click="removeComment(r)">删除</view>
              </view>
            </view>
          </view>
        </view>
        <StateBox v-if="commentLoading" type="loading" />
        <StateBox v-else-if="!comments.length" type="empty" text="暂无评论，来抢沙发" />
      </view>
    </template>

    <!-- 底部输入栏 -->
    <view class="comment-input-bar" :class="{ show: inputFocus || replyTo }">
      <view v-if="replyTo" class="reply-tip">
        回复 @{{ replyTo.nickname }}
        <text class="reply-cancel" @click="cancelReply">取消</text>
      </view>
      <view class="input-row">
        <input
          class="comment-input"
          v-model="commentText"
          :placeholder="replyTo ? '回复 ' + replyTo.nickname + '...' : '说点什么…'"
          confirm-type="send"
          @confirm="sendComment"
          @focus="inputFocus = true"
          @blur="inputFocus = false"
        />
        <view class="send-btn" @click="sendComment">发送</view>
      </view>
    </view>
  </view>
</template>

<script>
import {
  createComment,
  deleteComment,
  deletePost,
  favoritePost,
  getComments,
  getPostDetail,
  likePost,
  unfavoritePost,
  unlikePost,
} from '@/api/posts'
import { formatTime, relativeTime, resolveUrl } from '@/utils/format'
import StateBox from '@/components/StateBox.vue'

export default {
  components: { StateBox },
  data() {
    return {
      id: '',
      post: {},
      comments: [],
      commentTotal: 0,
      commentPage: 1,
      loading: true,
      error: false,
      commentLoading: false,
      commentText: '',
      replyTo: null,
      inputFocus: false,
      currentUser: uni.getStorageSync('userInfo') || null,
    }
  },
  computed: {
    authorAvatar() {
      const avatar = this.post.user ? this.post.user.avatar : ''
      return resolveUrl(avatar) || '/static/default-avatar.png'
    },
    time() {
      return relativeTime(this.post.created_at)
    },
    canDeletePost() {
      return this.currentUser && (this.currentUser.id === this.post.user_id || this.currentUser.role === 'admin')
    },
  },
  onLoad(options) {
    this.id = options.id
    this.loadData()
    this.loadComments()
  },
  methods: {
    resolveUrl,
    formatTime,
    onAvatarError(e) {
      e.target.src = '/static/default-avatar.png'
    },
    commentAvatar(c) {
      const avatar = c.user ? c.user.avatar : ''
      return resolveUrl(avatar) || '/static/default-avatar.png'
    },
    async loadData() {
      this.loading = true
      this.error = false
      try {
        this.post = await getPostDetail(this.id)
        // 更新当前用户信息（避免刚登录进来）
        this.currentUser = uni.getStorageSync('userInfo') || this.currentUser
      } catch (e) {
        this.error = true
      } finally {
        this.loading = false
      }
    },
    async loadComments() {
      this.commentLoading = true
      try {
        const data = await getComments(this.id, { page: 1, page_size: 50 })
        this.comments = data.list || []
        this.commentTotal = data.total || 0
      } catch (e) {
      } finally {
        this.commentLoading = false
      }
    },
    previewImage(idx) {
      const urls = (this.post.images || []).map((u) => resolveUrl(u))
      uni.previewImage({ current: idx, urls })
    },
    requireLogin() {
      if (!uni.getStorageSync('token')) {
        uni.showToast({ title: '请先登录', icon: 'none' })
        uni.navigateTo({ url: '/pages/login/login' })
        return false
      }
      return true
    },
    async toggleLike() {
      if (!this.requireLogin()) return
      try {
        if (this.post.is_liked) {
          const data = await unlikePost(this.id)
          this.post.is_liked = false
          this.post.like_count = data.like_count
        } else {
          const data = await likePost(this.id)
          this.post.is_liked = true
          this.post.like_count = data.like_count
        }
      } catch (e) {}
    },
    async toggleFavorite() {
      if (!this.requireLogin()) return
      try {
        if (this.post.is_favorited) {
          await unfavoritePost(this.id)
          this.post.is_favorited = false
        } else {
          await favoritePost(this.id)
          this.post.is_favorited = true
        }
      } catch (e) {}
    },
    focusComment() {
      if (!this.requireLogin()) return
      this.inputFocus = true
    },
    startReply(c) {
      if (!this.requireLogin()) return
      this.replyTo = {
        id: c.id,
        nickname: c.user ? c.user.nickname : '匿名用户',
      }
    },
    cancelReply() {
      this.replyTo = null
    },
    async sendComment() {
      if (!this.requireLogin()) return
      const content = this.commentText.trim()
      if (!content) {
        uni.showToast({ title: '请输入评论内容', icon: 'none' })
        return
      }
      try {
        const data = await createComment(this.id, {
          content,
          parent_id: this.replyTo ? this.replyTo.id : null,
        })
        this.commentText = ''
        this.replyTo = null
        this.post.comment_count = (this.post.comment_count || 0) + 1
        uni.showToast({ title: '评论成功', icon: 'success' })
        this.loadComments()
      } catch (e) {}
    },
    canDeleteComment(c) {
      return this.currentUser && (this.currentUser.id === c.user_id || this.currentUser.role === 'admin')
    },
    removeComment(c) {
      uni.showModal({
        title: '提示',
        content: '确定删除这条评论吗？',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await deleteComment(c.id)
            uni.showToast({ title: '已删除', icon: 'success' })
            this.loadComments()
            if (this.post.comment_count > 0) this.post.comment_count -= 1
          } catch (e) {}
        },
      })
    },
    removePost() {
      uni.showModal({
        title: '提示',
        content: '确定删除这篇帖子吗？',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await deletePost(this.id)
            uni.showToast({ title: '已删除', icon: 'success' })
            setTimeout(() => uni.navigateBack(), 600)
          } catch (e) {}
        },
      })
    },
  },
}
</script>

<style lang="scss" scoped>
.detail-page {
  padding-bottom: 160rpx;
}

.post-card {
  .head {
    display: flex;
    align-items: center;

    .avatar {
      width: 80rpx;
      height: 80rpx;
      border-radius: 50%;
      background: #dcfce7;
    }

    .user-info {
      flex: 1;
      margin-left: 16rpx;

      .nickname {
        font-size: 28rpx;
        font-weight: 600;
        display: block;
      }

      .time {
        font-size: 22rpx;
        color: #9aa89c;
      }
    }
  }

  .title {
    margin-top: 20rpx;
    font-size: 36rpx;
    font-weight: 700;
    color: #123b1f;
    line-height: 1.4;
  }

  .content {
    margin-top: 16rpx;
    font-size: 29rpx;
    color: #2c3e2d;
    line-height: 1.8;
    white-space: pre-wrap;
  }

  .images {
    margin-top: 20rpx;
    display: flex;
    flex-wrap: wrap;

    .post-img {
      width: 210rpx;
      height: 210rpx;
      border-radius: 12rpx;
      margin: 0 12rpx 12rpx 0;
      background: #dcfce7;

      &.single {
        width: 100%;
        height: 420rpx;
      }
    }
  }

  .counts {
    margin-top: 20rpx;
    padding-top: 20rpx;
    border-top: 1rpx solid #f0f2ef;
    display: flex;
    justify-content: space-between;
    font-size: 24rpx;
    color: #8a938c;
  }

  .delete-post {
    margin-top: 16rpx;
    color: #dd524d;
    font-size: 24rpx;
    text-align: right;
  }
}

.action-bar {
  display: flex;
  margin: 0 24rpx 20rpx;
  background: #fff;
  border-radius: 20rpx;
  padding: 20rpx 0;
  box-shadow: 0 4rpx 16rpx rgba(31, 71, 39, 0.06);

  .action-item {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    font-size: 24rpx;
    color: #6f8175;

    &.active {
      color: #16a34a;
    }

    .action-icon {
      font-size: 40rpx;
      margin-bottom: 6rpx;
    }
  }
}

.comment-section {
  .comment-item {
    display: flex;
    padding: 20rpx 0;
    border-bottom: 1rpx solid #f0f2ef;

    .comment-avatar {
      width: 64rpx;
      height: 64rpx;
      border-radius: 50%;
      background: #dcfce7;
      flex-shrink: 0;
    }

    .comment-body {
      flex: 1;
      margin-left: 16rpx;
      min-width: 0;

      .comment-head {
        display: flex;
        align-items: center;

        .comment-nick {
          font-size: 26rpx;
          font-weight: 600;
          color: #44534a;
        }

        .comment-time {
          margin-left: 16rpx;
          font-size: 22rpx;
          color: #b0bab2;
        }

        .comment-del {
          margin-left: auto;
          font-size: 22rpx;
          color: #dd524d;
        }
      }

      .comment-content {
        margin-top: 6rpx;
        font-size: 28rpx;
        color: #2c3e2d;
        line-height: 1.6;
        white-space: pre-wrap;
      }

      .reply-btn {
        margin-top: 6rpx;
        font-size: 22rpx;
        color: #16a34a;
      }

      .replies {
        margin-top: 12rpx;
        background: #f5f7f3;
        border-radius: 12rpx;
        padding: 14rpx;

        .reply-item {
          font-size: 26rpx;
          line-height: 1.6;
          padding: 4rpx 0;

          .reply-nick {
            color: #16a34a;
            font-weight: 600;
          }

          .reply-content {
            color: #2c3e2d;
          }

          .reply-time {
            font-size: 20rpx;
            color: #b0bab2;
            margin-left: 12rpx;
          }

          .comment-del {
            font-size: 20rpx;
            color: #dd524d;
            margin-left: 12rpx;
          }
        }
      }
    }
  }
}

.comment-input-bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  background: #fff;
  padding: 16rpx 24rpx calc(16rpx + env(safe-area-inset-bottom));
  box-shadow: 0 -4rpx 16rpx rgba(31, 71, 39, 0.08);

  .reply-tip {
    font-size: 24rpx;
    color: #16a34a;
    padding-bottom: 10rpx;

    .reply-cancel {
      margin-left: 16rpx;
      color: #9aa89c;
    }
  }

  .input-row {
    display: flex;
    align-items: center;

    .comment-input {
      flex: 1;
      background: #f3f6f3;
      border-radius: 40rpx;
      padding: 16rpx 28rpx;
      font-size: 28rpx;
    }

    .send-btn {
      margin-left: 16rpx;
      background: #16a34a;
      color: #fff;
      border-radius: 40rpx;
      padding: 14rpx 36rpx;
      font-size: 28rpx;
      font-weight: 600;
    }
  }
}
</style>
