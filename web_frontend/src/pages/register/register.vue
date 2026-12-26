<template>
  <view class="register-page">
    <view class="logo-area">
      <view class="logo-circle">🌱</view>
      <view class="app-name">注册账号</view>
      <view class="app-slogan">加入农业信息综合服务平台</view>
    </view>

    <view class="form-card">
      <view class="form-item">
        <text class="label">用户名</text>
        <view class="input-wrap">
          <text class="input-icon">👤</text>
          <input class="input" v-model="form.username" placeholder="3-32 个字符" />
        </view>
      </view>
      <view class="form-item">
        <text class="label">昵称</text>
        <view class="input-wrap">
          <text class="input-icon">🏷️</text>
          <input class="input" v-model="form.nickname" placeholder="请输入昵称" />
        </view>
      </view>
      <view class="form-item">
        <text class="label">密码</text>
        <view class="input-wrap">
          <text class="input-icon">🔒</text>
          <input class="input" v-model="form.password" placeholder="至少 6 位" password />
        </view>
      </view>
      <view class="form-item">
        <text class="label">确认密码</text>
        <view class="input-wrap">
          <text class="input-icon">🔐</text>
          <input class="input" v-model="form.confirm_password" placeholder="请再次输入密码" password />
        </view>
      </view>
      <view class="form-item">
        <text class="label">邮箱</text>
        <view class="input-wrap">
          <text class="input-icon">✉️</text>
          <input class="input" v-model="form.email" placeholder="选填" />
        </view>
      </view>
      <button class="btn-primary register-btn" :disabled="submitting" @click="doRegister">
        {{ submitting ? '注册中...' : '注 册' }}
      </button>

      <view class="go-login">
        已有账号？
        <text class="link" @click="goLogin">直接登录</text>
      </view>
    </view>
  </view>
</template>

<script>
import { useUserStore } from '@/stores/user'

export default {
  data() {
    return {
      form: {
        username: '',
        nickname: '',
        password: '',
        confirm_password: '',
        email: '',
      },
      submitting: false,
    }
  },
  methods: {
    async doRegister() {
      const { username, nickname, password, confirm_password, email } = this.form
      if (!username.trim()) {
        uni.showToast({ title: '请输入用户名', icon: 'none' })
        return
      }
      if (!nickname.trim()) {
        uni.showToast({ title: '请输入昵称', icon: 'none' })
        return
      }
      if (!password) {
        uni.showToast({ title: '请输入密码', icon: 'none' })
        return
      }
      if (password.length < 6) {
        uni.showToast({ title: '密码至少 6 位', icon: 'none' })
        return
      }
      if (password !== confirm_password) {
        uni.showToast({ title: '两次密码不一致', icon: 'none' })
        return
      }
      this.submitting = true
      try {
        const store = useUserStore()
        await store.register({
          username: username.trim(),
          nickname: nickname.trim(),
          password,
          confirm_password,
          email: email.trim(),
        })
        uni.showToast({ title: '注册成功，已自动登录', icon: 'success' })
        setTimeout(() => uni.navigateBack(), 800)
      } catch (e) {
      } finally {
        this.submitting = false
      }
    },
    goLogin() {
      uni.redirectTo({ url: '/pages/login/login' })
    },
  },
}
</script>

<style lang="scss" scoped>
.register-page {
  min-height: 100vh;
  padding: 70rpx 44rpx 60rpx;
  background: linear-gradient(175deg, #e9f8ee 0%, #f4f6f4 45%, #f4f6f4 100%);

  .logo-area {
    text-align: center;
    margin-bottom: 44rpx;

    .logo-circle {
      width: 130rpx;
      height: 130rpx;
      border-radius: 50%;
      margin: 0 auto;
      background: linear-gradient(135deg, #bbf7d0, #86efac);
      box-shadow: 0 16rpx 40rpx rgba(22, 163, 74, 0.3);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 68rpx;
    }

    .app-name {
      margin-top: 24rpx;
      font-size: 38rpx;
      font-weight: 800;
      color: #123b1f;
    }

    .app-slogan {
      margin-top: 10rpx;
      font-size: 24rpx;
      color: #6f8175;
    }
  }

  .form-card {
    background: #ffffff;
    border-radius: 32rpx;
    padding: 40rpx 36rpx;
    box-shadow: 0 12rpx 40rpx rgba(18, 59, 31, 0.08);

    .form-item {
      margin-bottom: 24rpx;

      .label {
        display: block;
        font-size: 26rpx;
        color: #52625a;
        font-weight: 600;
        margin-bottom: 12rpx;
      }

      .input-wrap {
        display: flex;
        align-items: center;
        background: #f3f6f3;
        border-radius: 20rpx;
        padding: 4rpx 24rpx;

        .input-icon {
          margin-right: 14rpx;
          font-size: 28rpx;
        }

        .input {
          flex: 1;
          padding: 22rpx 0;
          font-size: 28rpx;
        }
      }
    }

    .register-btn {
      width: 100%;
      margin-top: 12rpx;
    }

    .go-login {
      margin-top: 28rpx;
      text-align: center;
      font-size: 26rpx;
      color: #7c8b80;

      .link {
        color: #16a34a;
        font-weight: 700;
      }
    }
  }
}
</style>
