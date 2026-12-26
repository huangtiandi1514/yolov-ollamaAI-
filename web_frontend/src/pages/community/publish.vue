<template>
  <view class="publish-page">
    <view class="card form-card">
      <view class="form-item">
        <text class="label">标题</text>
        <input class="input" v-model="form.title" placeholder="请输入帖子标题" maxlength="128" />
      </view>
      <view class="form-item">
        <text class="label">分类</text>
        <picker :range="categories" @change="onCategoryChange">
          <view class="picker-value">
            {{ form.category }}
            <text class="arrow">▾</text>
          </view>
        </picker>
      </view>
      <view class="form-item">
        <text class="label">内容</text>
        <textarea
          class="textarea"
          v-model="form.content"
          placeholder="分享你的农业经验、问题或见解…"
          maxlength="5000"
        />
      </view>
      <view class="form-item">
        <text class="label">图片（最多 9 张）</text>
        <view class="upload-grid">
          <view class="upload-item" v-for="(img, idx) in form.images" :key="idx">
            <image class="upload-img" :src="resolveUrl(img)" mode="aspectFill" />
            <view class="remove" @click="removeImage(idx)">✕</view>
          </view>
          <view v-if="form.images.length < 9" class="upload-item add" @click="chooseImage">
            <text class="add-icon">＋</text>
            <text class="add-text">上传</text>
          </view>
        </view>
      </view>
    </view>

    <view class="submit-wrap">
      <button class="btn-primary submit-btn" :disabled="submitting" @click="submit">
        {{ submitting ? '发布中...' : '发布帖子' }}
      </button>
    </view>
  </view>
</template>

<script>
import { createPost, uploadImage } from '@/api/posts'
import { resolveUrl } from '@/utils/format'

const CATEGORIES = ['种植技术', '病虫害', '农机', '农产品', '经验交流']

export default {
  data() {
    return {
      categories: CATEGORIES,
      form: {
        title: '',
        content: '',
        category: '经验交流',
        images: [],
      },
      submitting: false,
    }
  },
  methods: {
    resolveUrl,
    onCategoryChange(e) {
      this.form.category = this.categories[Number(e.detail.value)]
    },
    chooseImage() {
      const remain = 9 - this.form.images.length
      uni.chooseImage({
        count: remain,
        sizeType: ['compressed'],
        sourceType: ['album', 'camera'],
        success: (res) => {
          const paths = res.tempFilePaths || []
          uni.showLoading({ title: '上传中...', mask: true })
          const tasks = paths.map((p) => uploadImage(p))
          Promise.all(tasks)
            .then((results) => {
              results.forEach((r) => {
                if (r && r.url) this.form.images.push(r.url)
              })
            })
            .catch(() => {})
            .finally(() => uni.hideLoading())
        },
      })
    },
    removeImage(idx) {
      this.form.images.splice(idx, 1)
    },
    async submit() {
      if (!this.form.title.trim()) {
        uni.showToast({ title: '请输入标题', icon: 'none' })
        return
      }
      if (!this.form.content.trim()) {
        uni.showToast({ title: '请输入内容', icon: 'none' })
        return
      }
      this.submitting = true
      try {
        const data = await createPost({
          title: this.form.title.trim(),
          content: this.form.content.trim(),
          category: this.form.category,
          images: this.form.images,
        })
        uni.showToast({ title: '发布成功', icon: 'success' })
        setTimeout(() => {
          uni.redirectTo({ url: '/pages/community/detail?id=' + data.id })
        }, 800)
      } catch (e) {
        // 已提示
      } finally {
        this.submitting = false
      }
    },
  },
}
</script>

<style lang="scss" scoped>
.publish-page {
  padding: 24rpx;
}

.form-card {
  .form-item {
    margin-bottom: 28rpx;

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
    }

    .textarea {
      background: #f5f7f3;
      border-radius: 14rpx;
      padding: 20rpx;
      font-size: 28rpx;
      width: 100%;
      height: 320rpx;
    }

    .picker-value {
      background: #f5f7f3;
      border-radius: 14rpx;
      padding: 20rpx;
      font-size: 28rpx;
      display: flex;
      justify-content: space-between;
      align-items: center;

      .arrow {
        color: #b0bab2;
      }
    }
  }

  .upload-grid {
    display: flex;
    flex-wrap: wrap;

    .upload-item {
      width: 200rpx;
      height: 200rpx;
      border-radius: 14rpx;
      margin: 0 16rpx 16rpx 0;
      position: relative;
      overflow: hidden;
      background: #f5f7f3;

      .upload-img {
        width: 100%;
        height: 100%;
      }

      .remove {
        position: absolute;
        top: 0;
        right: 0;
        width: 44rpx;
        height: 44rpx;
        background: rgba(0, 0, 0, 0.5);
        color: #fff;
        font-size: 24rpx;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 0 0 0 14rpx;
      }

      &.add {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        color: #16a34a;
        border: 2rpx dashed #16a34a;

        .add-icon {
          font-size: 56rpx;
        }

        .add-text {
          font-size: 24rpx;
        }
      }
    }
  }
}

.submit-wrap {
  margin-top: 20rpx;
  padding: 0 10rpx 40rpx;

  .submit-btn {
    width: 100%;
  }
}
</style>
