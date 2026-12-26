<template>
  <view class="chat-page">
    <!-- 消息列表 -->
    <scroll-view
      class="message-list"
      scroll-y
      :scroll-into-view="scrollToId"
      scroll-with-animation
      :style="{ height: listHeight + 'px' }"
    >
      <!-- 快捷提问（对话刚开始时） -->
      <view v-if="showQuick" class="quick-wrap">
        <view class="quick-title">💡 你可以这样问：</view>
        <view class="quick-list">
          <view
            v-for="(q, i) in QUICK_QUESTIONS"
            :key="i"
            class="quick-item"
            @click="sendQuick(q)"
          >
            <text>{{ q }}</text>
          </view>
        </view>
      </view>

      <view
        v-for="(item, index) in messageList"
        :key="index"
        :id="'msg-' + index"
        :class="['message-row', item.role === 'user' ? 'row-user' : 'row-ai']"
      >
        <view v-if="item.role !== 'user'" class="avatar ai-avatar">AI</view>
        <view class="bubble-wrap">
          <view :class="['bubble', item.role === 'user' ? 'bubble-user' : 'bubble-ai']">
            <text class="bubble-text">{{ item.content }}</text>
          </view>
          <view v-if="item.role !== 'user' && item.content" class="bubble-actions">
            <text class="copy-btn" @click="copyText(item.content)">复制</text>
          </view>
        </view>
        <view v-if="item.role === 'user'" class="avatar user-avatar">我</view>
      </view>

      <!-- AI 思考中 -->
      <view v-if="loading" class="message-row row-ai">
        <view class="avatar ai-avatar">AI</view>
        <view class="bubble bubble-ai thinking-bubble">
          <text class="thinking-text">正在思考</text>
          <view class="loading-dots">
            <view class="dot" v-for="i in 3" :key="i"></view>
          </view>
        </view>
      </view>
    </scroll-view>

    <!-- 底部输入栏 -->
    <view class="input-bar">
      <view
        class="voice-btn"
        :class="{ recording: isRecording }"
        @click="toggleRecord"
      >
        <text>{{ isRecording ? '⏹' : '🎤' }}</text>
      </view>
      <input
        v-model="inputText"
        class="input-box"
        :placeholder="isRecording ? '正在录音，再点麦克风结束' : '输入问题，或点击麦克风说中文'"
        confirm-type="send"
        @confirm="sendMessage()"
      />
      <button
        class="send-btn"
        :disabled="!inputText.trim() || loading"
        @click="sendMessage()"
      >
        发送
      </button>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { aiChat, speechToText } from '@/services/api/index.js'
import { QUICK_QUESTIONS } from '@/constants/disease.js'
import { toast, showLoading, hideLoading } from '@/utils/feedback.js'
import { toText } from '@/utils/format.js'

const messageList = ref([
  {
    role: 'assistant',
    content: '您好，我是玉米病害专家助手 🌽\n关于玉米种植、病害识别、防治方案等问题都可以问我~',
  },
])
const inputText = ref('')
const loading = ref(false)
const scrollToId = ref('')
const isRecording = ref(false)
const listHeight = ref(600)

let recorderManager = null

const showQuick = computed(() => messageList.value.length <= 1)

// 计算消息区高度（适配安全区）
const calcHeight = () => {
  try {
    const info = uni.getSystemInfoSync()
    const windowHeight = info.windowHeight || 600
    listHeight.value = windowHeight - 56 - 120
  } catch (e) {
    listHeight.value = 560
  }
}

const scrollToBottom = () => {
  nextTick(() => {
    const lastIndex = messageList.value.length - 1
    scrollToId.value = 'msg-' + lastIndex
  })
}

const sendMessage = async (textOverride) => {
  const text = (textOverride || inputText.value || '').trim()
  if (!text) {
    toast('请输入内容')
    return
  }
  messageList.value.push({ role: 'user', content: text })
  inputText.value = ''
  loading.value = true
  scrollToBottom()

  try {
    const reply = await aiChat(text)
    const safeReply = toText(reply && reply.reply)
    messageList.value.push({
      role: 'assistant',
      content: safeReply || '抱歉，我暂时无法回答这个问题。',
    })
  } catch (err) {
    messageList.value.push({
      role: 'assistant',
      content: '网络连接失败，请稍后重试。',
    })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

const sendQuick = (q) => {
  if (loading.value) return
  sendMessage(q)
}

const copyText = (text) => {
  uni.setClipboardData({
    data: text,
    success: () => toast('已复制'),
  })
}

// ---------- 语音 ----------
const startRecord = () => {
  if (!recorderManager) {
    toast('当前平台不支持语音输入')
    return
  }
  try {
    recorderManager.start({ duration: 60000, format: 'mp3' })
    isRecording.value = true
    toast('开始录音，再点麦克风结束')
  } catch (err) {
    isRecording.value = false
    toast('无法开始录音，请检查麦克风权限')
  }
}

const stopRecord = () => {
  if (!recorderManager || !isRecording.value) return
  isRecording.value = false
  try {
    recorderManager.stop()
  } catch (err) {
    toast('录音停止失败，请重试')
  }
}

const toggleRecord = () => {
  if (isRecording.value) stopRecord()
  else startRecord()
}

const initVoice = () => {
  // #ifndef H5
  recorderManager = uni.getRecorderManager()
  recorderManager.onStop(async (res) => {
    try {
      showLoading('识别中...')
      const data = await speechToText(res.tempFilePath)
      const text = toText(data && data.text).trim()
      if (!text) {
        toast('没有识别到语音，请说普通话后重试')
        return
      }
      inputText.value = text
    } catch (err) {
      toast(err?.msg || err?.message || '中文语音识别失败，请检查网络和麦克风权限')
    } finally {
      hideLoading()
    }
  })
  recorderManager.onError(() => {
    isRecording.value = false
    toast('录音失败，请在系统设置中允许麦克风权限')
  })
  // #endif
}

onMounted(() => {
  calcHeight()
  initVoice()
})

onUnmounted(() => {})
</script>

<style lang="scss" scoped>
.chat-page {
  display: flex;
  flex-direction: column;
  background: $bg-page;
  height: 100vh;
  box-sizing: border-box;
}

/* ========== 消息列表 ========== */
.message-list {
  flex: 1;
  padding: 24rpx;
  box-sizing: border-box;
}
.message-row {
  display: flex;
  align-items: flex-start;
  margin-bottom: 28rpx;
}
.row-user {
  justify-content: flex-end;
}
.row-ai {
  justify-content: flex-start;
}

.avatar {
  width: 72rpx;
  height: 72rpx;
  border-radius: 24rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26rpx;
  font-weight: 700;
  flex-shrink: 0;
}
.ai-avatar {
  background: $gradient-primary;
  color: #fff;
  margin-right: 16rpx;
  box-shadow: $shadow-sm;
}
.user-avatar {
  background: $brand-deep;
  color: #fff;
  margin-left: 16rpx;
}

.bubble-wrap {
  max-width: 72%;
  display: flex;
  flex-direction: column;
}
.bubble {
  border-radius: 24rpx;
  padding: 20rpx 26rpx;
  font-size: $font-base;
  line-height: 1.7;
  word-break: break-all;
}
.bubble-ai {
  background: #fff;
  color: $text-primary;
  border-top-left-radius: 8rpx;
  box-shadow: $shadow-sm;
}
.bubble-user {
  background: $gradient-primary;
  color: #fff;
  border-top-right-radius: 8rpx;
  box-shadow: $shadow-sm;
}
.bubble-text {
  white-space: pre-wrap;
}
.bubble-actions {
  margin-top: 8rpx;
  padding-left: 12rpx;
}
.copy-btn {
  font-size: 20rpx;
  color: $text-muted;
  background: #fff;
  padding: 4rpx 18rpx;
  border-radius: $radius-full;
  box-shadow: $shadow-sm;
}
.copy-btn:active {
  opacity: 0.6;
}

/* 思考中 */
.thinking-bubble {
  display: flex;
  align-items: center;
  gap: 12rpx;
}
.thinking-text {
  font-size: $font-sm;
  color: $text-muted;
}
.loading-dots {
  display: flex;
  gap: 8rpx;
}
.dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
  background: $brand;
  animation: dotBounce 1.2s ease-in-out infinite;
}
.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes dotBounce {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.35; }
  30% { transform: translateY(-10rpx); opacity: 1; }
}

/* ========== 快捷提问 ========== */
.quick-wrap {
  margin-bottom: 28rpx;
}
.quick-title {
  font-size: $font-sm;
  color: $text-muted;
  margin-bottom: 16rpx;
}
.quick-list {
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
}
.quick-item {
  padding: 16rpx 26rpx;
  background: #fff;
  border: 2rpx solid rgba(108, 132, 80, 0.2);
  border-radius: $radius-full;
  font-size: $font-sm;
  color: $brand-dark;
  box-shadow: $shadow-sm;
  transition: transform 0.15s ease;
}
.quick-item:active {
  transform: scale(0.95);
  background: $brand-soft;
}

/* ========== 底部输入栏 ========== */
.input-bar {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 16rpx 24rpx;
  padding-bottom: calc(16rpx + env(safe-area-inset-bottom));
  background: #fff;
  border-top: 2rpx solid $border-light;
  box-shadow: 0 -6rpx 24rpx rgba(55, 71, 42, 0.05);
}
.voice-btn {
  width: 76rpx;
  height: 76rpx;
  border-radius: 50%;
  background: $brand-soft;
  color: $brand;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 34rpx;
  flex-shrink: 0;
  transition: all 0.2s ease;
}
.voice-btn:active {
  transform: scale(0.9);
}
.voice-btn.recording {
  background: $danger;
  color: #fff;
  animation: pulse 1.2s ease-in-out infinite;
}
@keyframes pulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(192, 80, 77, 0.4); }
  50% { box-shadow: 0 0 0 18rpx rgba(192, 80, 77, 0); }
}
.input-box {
  flex: 1;
  height: 76rpx;
  padding: 0 28rpx;
  background: $bg-page;
  border-radius: $radius-full;
  font-size: $font-base;
  border: 2rpx solid transparent;
  color: $text-primary;
  transition: all 0.25s ease;
}
.input-box:focus {
  background: #fff;
  border-color: $brand;
  box-shadow: 0 0 0 6rpx rgba(108, 132, 80, 0.08);
}
.send-btn {
  width: 128rpx;
  height: 76rpx;
  line-height: 76rpx;
  background: $gradient-primary;
  color: #fff;
  border-radius: $radius-full;
  font-size: $font-base;
  font-weight: 600;
  border: none;
  padding: 0;
  flex-shrink: 0;
  box-shadow: $shadow-sm;
}
.send-btn:active {
  transform: scale(0.94);
}
.send-btn[disabled] {
  opacity: 0.4;
  transform: none;
  box-shadow: none;
}
</style>
