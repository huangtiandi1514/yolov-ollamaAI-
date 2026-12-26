<template>
  <view class="edit-page">
    <view class="card">
      <view class="avatar-row">
        <image class="avatar" :src="avatarUrl" mode="aspectFill" @error="onAvatarError" />
        <view class="avatar-btn" @click="chooseAvatar">更换头像</view>
      </view>

      <view class="form-item">
        <text class="label">用户名</text>
        <input class="input disabled" v-model="form.username" disabled />
      </view>
      <view class="form-item">
        <text class="label">昵称</text>
        <input class="input" v-model="form.nickname" placeholder="请输入昵称" maxlength="32" />
      </view>
      <view class="form-item">
        <text class="label">邮箱</text>
        <input class="input" v-model="form.email" placeholder="请输入邮箱" />
      </view>
      <view class="form-item">
        <text class="label">手机号</text>
        <input class="input" v-model="form.phone" placeholder="请输入手机号" />
      </view>
      <view class="form-item">
        <text class="label">个人简介</text>
        <textarea class="textarea" v-model="form.bio" placeholder="介绍一下自己…" maxlength="200" />
      </view>
    </view>

    <view class="submit-wrap">
      <button class="btn-primary submit-btn" :disabled="saving" @click="save">{{ saving ? '保存中...' : '保存' }}</button>
    </view>
  </view>
</template>

<script>
import { getProfile, updateProfile } from '@/api/user'
import { uploadAvatar } from '@/api/posts'
import { resolveUrl } from '@/utils/format'
import { useUserStore } from '@/stores/user'

export default {
  data() {
    return {
      form: {
        username: '',
        nickname: '',
        email: '',
        phone: '',
        bio: '',
        avatar: '',
      },
      saving: false,
    }
  },
  computed: {
    userStore() {
      return useUserStore()
    },
    avatarUrl() {
      return resolveUrl(this.form.avatar) || '/static/default-avatar.png'
    },
  },
  onLoad() {
    this.loadProfile()
  },
  methods: {
    onAvatarError(e) {
      e.target.src = '/static/default-avatar.png'
    },
    async loadProfile() {
      try {
        const data = await getProfile()
        this.form = {
          username: data.username || '',
          nickname: data.nickname || '',
          email: data.email || '',
          phone: data.phone || '',
          bio: data.bio || '',
          avatar: data.avatar || '',
        }
      } catch (e) {}
    },
    chooseAvatar() {
      uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType: ['album', 'camera'],
        success: (res) => {
          const filePath = res.tempFilePaths[0]
          uni.showLoading({ title: '上传中...', mask: true })
          uploadAvatar(filePath)
            .then((data) => {
              this.form.avatar = data.url
              uni.hideLoading()
              uni.showToast({ title: '头像已更新', icon: 'success' })
            })
            .catch(() => uni.hideLoading())
        },
      })
    },
    async save() {
      if (!this.form.nickname.trim()) {
        uni.showToast({ title: '昵称不能为空', icon: 'none' })
        return
      }
      this.saving = true
      try {
        const data = await updateProfile({
          nickname: this.form.nickname.trim(),
          email: this.form.email.trim(),
          phone: this.form.phone.trim(),
          bio: this.form.bio.trim(),
          avatar: this.form.avatar,
        })
        this.userStore.userInfo = data
        uni.setStorageSync('userInfo', data)
        uni.showToast({ title: '保存成功', icon: 'success' })
        setTimeout(() => uni.navigateBack(), 800)
      } catch (e) {
      } finally {
        this.saving = false
      }
    },
  },
}
</script>

<style lang="scss" scoped>
.edit-page {
  padding: 24rpx;

  .avatar-row {
    display: flex;
    align-items: center;
    padding-bottom: 24rpx;
    border-bottom: 1rpx solid #f0f2ef;

    .avatar {
      width: 140rpx;
      height: 140rpx;
      border-radius: 50%;
      background: #dcfce7;
    }

    .avatar-btn {
      margin-left: 32rpx;
      padding: 14rpx 40rpx;
      border: 2rpx solid #16a34a;
      color: #16a34a;
      border-radius: 40rpx;
      font-size: 26rpx;
    }
  }

  .form-item {
    margin-top: 24rpx;

    .label {
      display: block;
      font-size: 26rpx;
      color: #55645a;
      font-weight: 600;
      margin-bottom: 12rpx;
    }

    .input {
      background: #f5f7f3;
      border-radius: 14rpx;
      padding: 20rpx;
      font-size: 28rpx;

      &.disabled {
        color: #9aa89c;
      }
    }

    .textarea {
      background: #f5f7f3;
      border-radius: 14rpx;
      padding: 20rpx;
      font-size: 28rpx;
      width: 100%;
      height: 200rpx;
    }
  }
}

.submit-wrap {
  margin-top: 40rpx;
  padding: 0 10rpx 40rpx;

  .submit-btn {
    width: 100%;
  }
}
</style>
