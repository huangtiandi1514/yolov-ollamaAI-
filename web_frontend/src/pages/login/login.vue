<template>
  <view class="login-page">
    <view class="logo-area">
      <view class="logo-circle">🌾</view>
      <view class="app-name">农业信息综合服务平台</view>
      <view class="app-slogan">汇聚农业资讯 · 分享种植经验 · 农友在线交流</view>
    </view>

    <view class="form-card">
      <view class="form-item">
        <text class="label">用户名</text>
        <view class="input-wrap">
          <text class="input-icon">👤</text>
          <input class="input" v-model="form.username" placeholder="请输入用户名或邮箱" />
        </view>
      </view>
      <view class="form-item">
        <text class="label">密码</text>
        <view class="input-wrap">
          <text class="input-icon">🔒</text>
          <input class="input" v-model="form.password" placeholder="请输入密码" password />
        </view>
      </view>
      <button class="btn-primary login-btn" :disabled="submitting" @click="doLogin">
        {{ submitting ? '登录中...' : '登 录' }}
      </button>

      <view class="quick-login">
        <view class="quick-tip">快速填充演示账号：</view>
        <view class="quick-btns">
          <view class="quick-btn" @click="fillAccount('huangtiandi', '123456')">普通用户</view>
          <view class="quick-btn" @click="fillAccount('admin', 'admin123456')">管理员</view>
        </view>
      </view>

      <view class="go-register">
        还没有账号？
        <text class="link" @click="goRegister">立即注册</text>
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
        password: '',
      },
      submitting: false,
    }
  },
  methods: {
    fillAccount(username, password) {
      this.form.username = username
      this.form.password = password
    },
    async doLogin() {
      if (!this.form.username.trim() || !this.form.password) {
        uni.showToast({ title: '请输入用户名和密码', icon: 'none' })
        return
      }
      this.submitting = true
      try {
        const store = useUserStore()
        await store.login({
          username: this.form.username.trim(),
          password: this.form.password,
        })
        uni.showToast({ title: '登录成功', icon: 'success' })
        setTimeout(() => uni.navigateBack(), 600)
      } catch (e) {
      } finally {
        this.submitting = false
      }
    },
    goRegister() {
      uni.redirectTo({ url: '/pages/register/register' })
    },
  },
}
</script>

<style lang="scss" scoped>
.login-page {
  min-height: 100vh;
  padding: 90rpx 44rpx 60rpx;
  background: linear-gradient(175deg, #e9f8ee 0%, #f4f6f4 45%, #f4f6f4 100%);

  .logo-area {
    text-align: center;
    margin-bottom: 60rpx;

    .logo-circle {
      width: 150rpx;
      height: 150rpx;
      border-radius: 50%;
      margin: 0 auto;
      background: linear-gradient(135deg, #bbf7d0, #86efac);
      box-shadow: 0 16rpx 40rpx rgba(22, 163, 74, 0.3);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 80rpx;
    }

    .app-name {
      margin-top: 28rpx;
      font-size: 40rpx;
      font-weight: 800;
      color: #123b1f;
    }

    .app-slogan {
      margin-top: 12rpx;
      font-size: 24rpx;
      color: #6f8175;
    }
  }

  .form-card {
    background: #ffffff;
    border-radius: 32rpx;
    padding: 44rpx 36rpx;
    box-shadow: 0 12rpx 40rpx rgba(18, 59, 31, 0.08);

    .form-item {
      margin-bottom: 28rpx;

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

    .login-btn {
      width: 100%;
      margin-top: 12rpx;
    }

    .quick-login {
      margin-top: 32rpx;

      .quick-tip {
        font-size: 24rpx;
        color: #9aa5a0;
        margin-bottom: 14rpx;
      }

      .quick-btns {
        display: flex;

        .quick-btn {
          margin-right: 20rpx;
          padding: 12rpx 32rpx;
          border: 2rpx solid #16a34a;
          color: #16a34a;
          border-radius: 999rpx;
          font-size: 26rpx;
          font-weight: 600;
          background: #f0fdf4;
        }
      }
    }

    .go-register {
      margin-top: 32rpx;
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
