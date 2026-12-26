<template>
  <view class="chat-page">
    <view v-if="isDemo" class="demo-hint">
      <text>🌱 {{ name }} 是练习农友，会自动回复，方便你熟悉频道聊天</text>
    </view>

    <scroll-view
      class="messages"
      scroll-y
      :scroll-into-view="scrollTarget"
      :scroll-with-animation="true"
      @scroll="onScroll"
    >
      <StateBox v-if="loading && !messages.length" type="loading" />
      <view v-else-if="error && !messages.length" class="chat-empty">
        <text class="empty-icon">⚠️</text>
        <text>加载失败，请重试</text>
        <view class="retry-btn" @click="loadMessages()">点击重试</view>
      </view>
      <view v-else-if="!messages.length" class="chat-empty">
        <text class="empty-icon">💬</text>
        <text>还没有聊天记录</text>
        <text class="empty-sub">从下面挑一句常用语，或直接输入消息开始聊天</text>
      </view>

      <template v-for="group in groups" :key="group.date">
        <view class="date-sep"><text>{{ group.label }}</text></view>
        <view
          v-for="item in group.items"
          :id="'msg-' + item.id"
          :key="item.id"
          class="message-row"
          :class="{ mine: item.is_mine }"
        >
          <image
            v-if="!item.is_mine"
            class="msg-avatar"
            :src="avatarUrl"
            mode="aspectFill"
            @error="onAvatarError"
          />
          <view class="msg-body">
            <view class="bubble">{{ item.content }}</view>
            <view class="msg-meta">
              <text class="message-time">{{ clock(item.created_at) }}</text>
              <text v-if="item.is_mine" class="read-state" :class="{ read: item.is_read }">{{ item.is_read ? '已读' : '未读' }}</text>
            </view>
          </view>
        </view>
      </template>
      <view id="bottom-anchor" class="bottom-anchor"></view>
    </scroll-view>

    <view class="quick-row">
      <scroll-view scroll-x class="quick-scroll">
        <view class="quick-list">
          <view v-for="(q, i) in quickReplies" :key="i" class="quick-chip" @click="useQuick(q)">{{ q }}</view>
        </view>
      </scroll-view>
    </view>

    <view class="composer">
      <input
        v-model="draft"
        :focus="focusInput"
        maxlength="500"
        confirm-type="send"
        placeholder="输入消息…"
        @confirm="send"
      />
      <view class="send-btn" :class="{ enabled: draft.trim() }" @click="send">发送</view>
    </view>
  </view>
</template>

<script>
import { getMessages, sendMessage } from '@/api/channel'
import StateBox from '@/components/StateBox.vue'

export default {
  components: { StateBox },
  data() {
    return {
      friendId: '',
      name: '农友',
      avatarUrl: '/static/default-avatar.png',
      isDemo: false,
      messages: [],
      draft: '',
      loading: true,
      error: false,
      scrollTarget: 'bottom-anchor',
      focusInput: false,
      atBottom: true,
      timer: null,
      quickReplies: [
        '你好，我是种玉米的，交个朋友',
        '请问你那边墒情怎么样？',
        '这个阶段主要注意什么？',
        '谢谢分享，学到了！',
        '我明天去地里看看再说',
      ],
    }
  },
  computed: {
    groups() {
      const out = []
      const today = this.dateKey(new Date())
      const yesterday = this.dateKey(new Date(Date.now() - 86400000))
      this.messages.forEach((m) => {
        const key = String(m.created_at || '').slice(0, 10)
        let group = out[out.length - 1]
        if (!group || group.date !== key) {
          let label = key
          if (key === today) label = '今天'
          else if (key === yesterday) label = '昨天'
          group = { date: key, label: label, items: [] }
          out.push(group)
        }
        group.items.push(m)
      })
      return out
    },
  },
  onLoad(query) {
    this.friendId = query.id
    this.name = decodeURIComponent(query.name || '农友')
    this.isDemo = query.demo === '1'
    if (query.avatar) {
      const decoded = decodeURIComponent(query.avatar)
      this.avatarUrl = decoded || '/static/default-avatar.png'
    }
    uni.setNavigationBarTitle({ title: this.name })
    this.loadMessages()
    this.timer = setInterval(() => this.pollMessages(), 5000)
  },
  onUnload() {
    if (this.timer) clearInterval(this.timer)
  },
  onHide() {
    if (this.timer) clearInterval(this.timer)
    this.timer = null
  },
  onShow() {
    if (!this.timer) {
      this.pollMessages()
      this.timer = setInterval(() => this.pollMessages(), 5000)
    }
  },
  methods: {
    dateKey(d) {
      const pad = (n) => (n < 10 ? '0' + n : '' + n)
      return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate())
    },
    clock(value) {
      return value ? String(value).slice(11, 16) : ''
    },
    onAvatarError(e) {
      e.target.src = '/static/default-avatar.png'
    },
    onScroll(e) {
      const detail = e.detail || {}
      this.atBottom = detail.scrollHeight - detail.scrollTop - detail.clientHeight < 60
    },
    async loadMessages(silent) {
      if (!silent) {
        this.loading = true
        this.error = false
      }
      try {
        const list = await getMessages(this.friendId)
        this.messages = list || []
        if (!silent) this.$nextTick(() => this.scrollToBottom())
      } catch (e) {
        if (!silent) this.error = true
      } finally {
        this.loading = false
      }
    },
    async pollMessages() {
      try {
        const list = await getMessages(this.friendId)
        const next = list || []
        const before = this.messages.length
        const beforeLast = before ? this.messages[before - 1].id : 0
        const afterLast = next.length ? next[next.length - 1].id : 0
        this.messages = next
        if (next.length > before || afterLast !== beforeLast) {
          const last = next[next.length - 1]
          // 自己在底部、或最后一条是自己发的 → 自动滚到最新
          if (this.atBottom || (last && last.is_mine)) {
            this.$nextTick(() => this.scrollToBottom())
          }
        }
      } catch (e) {}
    },
    scrollToBottom() {
      this.scrollTarget = ''
      this.$nextTick(() => {
        this.scrollTarget = 'bottom-anchor'
      })
    },
    useQuick(text) {
      this.draft = text
      this.focusInput = true
    },
    async send() {
      const content = this.draft.trim()
      if (!content) {
        uni.showToast({ title: '请输入消息内容', icon: 'none' })
        return
      }
      this.draft = ''
      try {
        const message = await sendMessage(this.friendId, content)
        this.messages.push(message)
        this.atBottom = true
        this.$nextTick(() => this.scrollToBottom())
        if (this.isDemo) {
          // 练习农友会在 1.5-3.5 秒后自动回复
          setTimeout(() => this.pollMessages(), 2200)
          setTimeout(() => this.pollMessages(), 4200)
        }
      } catch (e) {
        this.draft = content
      }
    },
  },
}
</script>

<style lang="scss" scoped>
.chat-page {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f2f6f2;
}

.demo-hint {
  padding: 12rpx 24rpx;
  background: #eafaf0;
  color: #15803d;
  font-size: 21rpx;
  text-align: center;
  border-bottom: 1rpx solid #dcece1;
}

.messages {
  flex: 1;
  padding: 20rpx 24rpx 20rpx;
  box-sizing: border-box;
}

.date-sep {
  margin: 22rpx 0 18rpx;
  text-align: center;

  text {
    display: inline-block;
    padding: 6rpx 20rpx;
    border-radius: 999rpx;
    background: #e2e9e3;
    color: #91a096;
    font-size: 20rpx;
  }
}

.message-row {
  display: flex;
  align-items: flex-start;
  margin-bottom: 24rpx;

  .msg-avatar {
    width: 68rpx;
    height: 68rpx;
    flex: none;
    border-radius: 50%;
    background: #e3ece5;
  }

  .msg-body {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    max-width: 74%;
    margin-left: 14rpx;
  }

  .bubble {
    padding: 17rpx 21rpx;
    border-radius: 18rpx;
    border-top-left-radius: 6rpx;
    background: #fff;
    color: #25392d;
    font-size: 28rpx;
    line-height: 1.5;
    word-break: break-all;
    box-shadow: 0 2rpx 7rpx rgba(20, 63, 31, 0.05);
  }

  .msg-meta {
    display: flex;
    align-items: center;
    gap: 10rpx;
    margin-top: 6rpx;
  }

  .message-time {
    color: #abb5ad;
    font-size: 19rpx;
  }

  .read-state {
    color: #b6c0b8;
    font-size: 19rpx;

    &.read {
      color: #16a34a;
    }
  }

  &.mine {
    justify-content: flex-end;

    .msg-body {
      align-items: flex-end;
      margin-left: 0;
    }

    .bubble {
      background: linear-gradient(135deg, #22c55e, #16a34a);
      color: #fff;
      border-top-left-radius: 18rpx;
      border-top-right-radius: 6rpx;
    }
  }
}

.bottom-anchor {
  height: 8rpx;
}

.chat-empty {
  padding: 140rpx 40rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #849187;
  font-size: 27rpx;

  .empty-icon {
    font-size: 68rpx;
    margin-bottom: 18rpx;
  }

  .empty-sub {
    margin-top: 12rpx;
    font-size: 22rpx;
    color: #a5afa7;
    text-align: center;
    line-height: 1.7;
  }

  .retry-btn {
    margin-top: 22rpx;
    padding: 10rpx 34rpx;
    border-radius: 999rpx;
    border: 2rpx solid #16a34a;
    color: #16a34a;
    font-size: 24rpx;
  }
}

.quick-row {
  background: #f2f6f2;
  padding: 8rpx 0 4rpx;

  .quick-scroll {
    white-space: nowrap;
  }

  .quick-list {
    display: inline-flex;
    padding: 0 20rpx;

    .quick-chip {
      margin-right: 12rpx;
      padding: 10rpx 22rpx;
      border-radius: 999rpx;
      background: #fff;
      color: #4e6b57;
      font-size: 22rpx;
      white-space: nowrap;
      box-shadow: 0 2rpx 8rpx rgba(24, 72, 39, 0.05);
    }
  }
}

.composer {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 12rpx 22rpx calc(12rpx + env(safe-area-inset-bottom));
  background: #fff;
  border-top: 1rpx solid #e4eae5;

  input {
    flex: 1;
    height: 68rpx;
    padding: 0 20rpx;
    box-sizing: border-box;
    border-radius: 14rpx;
    background: #f1f4f1;
    font-size: 27rpx;
  }

  .send-btn {
    padding: 16rpx 24rpx;
    border-radius: 14rpx;
    background: #dce4de;
    color: #99a49c;
    font-size: 25rpx;

    &.enabled {
      background: #16a34a;
      color: #fff;
      font-weight: 700;
    }
  }
}
</style>
