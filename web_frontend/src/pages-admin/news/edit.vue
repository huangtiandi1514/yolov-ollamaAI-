<template>
  <view class="edit-page">
    <view v-if="!isAdminUser" class="forbidden">
      <view class="forbidden-icon">🔒</view>
      <view class="forbidden-text">无权限访问</view>
    </view>
    <template v-else>
      <view class="card">
        <view class="form-item">
          <text class="label">标题 *</text>
          <input class="input" v-model="form.title" placeholder="请输入新闻标题" maxlength="128" />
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
          <text class="label">来源</text>
          <input class="input" v-model="form.source" placeholder="来源名称" />
        </view>
        <view class="form-item">
          <text class="label">作者</text>
          <input class="input" v-model="form.author" placeholder="作者名称" />
        </view>
        <view class="form-item">
          <text class="label">封面</text>
          <view class="cover-row">
            <image v-if="form.cover" class="cover-preview" :src="resolveUrl(form.cover)" mode="aspectFill" />
            <view class="cover-btn" @click="chooseCover">{{ form.cover ? '更换封面' : '上传封面' }}</view>
          </view>
        </view>
        <view class="form-item">
          <text class="label">摘要</text>
          <textarea class="textarea" v-model="form.summary" placeholder="请输入摘要" maxlength="500" />
        </view>
        <view class="form-item">
          <text class="label">正文 *</text>
          <textarea class="textarea content" v-model="form.content" placeholder="请输入正文内容" />
        </view>
      </view>

      <view class="submit-wrap">
        <button class="btn-primary submit-btn" :disabled="saving" @click="save">
          {{ saving ? '保存中...' : '保 存' }}
        </button>
      </view>
    </template>
  </view>
</template>

<script>
import { createNews, getNewsDetail, updateNews } from '@/api/news'
import { uploadImage } from '@/api/posts'
import { resolveUrl } from '@/utils/format'
import { isAdmin } from '@/utils/auth'

const CATEGORIES = ['农业政策', '种植技术', '农业科技', '玉米', '水稻', '小麦', '蔬菜', '病虫害']

export default {
  data() {
    return {
      isAdminUser: false,
      id: '',
      categories: CATEGORIES,
      form: {
        title: '',
        summary: '',
        content: '',
        cover: '',
        category: '农业政策',
        source: '农业信息平台',
        author: '平台编辑',
      },
      saving: false,
    }
  },
  onLoad(options) {
    this.isAdminUser = isAdmin()
    this.id = options.id || ''
    if (this.id) {
      uni.setNavigationBarTitle({ title: '编辑新闻' })
      this.loadDetail()
    } else {
      uni.setNavigationBarTitle({ title: '新增新闻' })
    }
  },
  methods: {
    resolveUrl,
    async loadDetail() {
      try {
        const data = await getNewsDetail(this.id)
        this.form = {
          title: data.title || '',
          summary: data.summary || '',
          content: data.content || '',
          cover: data.cover || '',
          category: data.category || '农业政策',
          source: data.source || '',
          author: data.author || '',
        }
      } catch (e) {}
    },
    onCategoryChange(e) {
      this.form.category = this.categories[Number(e.detail.value)]
    },
    chooseCover() {
      uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType: ['album', 'camera'],
        success: (res) => {
          uni.showLoading({ title: '上传中...', mask: true })
          uploadImage(res.tempFilePaths[0])
            .then((data) => {
              this.form.cover = data.url
              uni.hideLoading()
            })
            .catch(() => uni.hideLoading())
        },
      })
    },
    async save() {
      if (!this.form.title.trim()) {
        uni.showToast({ title: '请输入标题', icon: 'none' })
        return
      }
      if (!this.form.content.trim()) {
        uni.showToast({ title: '请输入正文', icon: 'none' })
        return
      }
      this.saving = true
      try {
        const payload = {
          title: this.form.title.trim(),
          summary: this.form.summary.trim(),
          content: this.form.content,
          cover: this.form.cover,
          category: this.form.category,
          source: this.form.source.trim(),
          author: this.form.author.trim(),
        }
        if (this.id) {
          await updateNews(this.id, payload)
        } else {
          await createNews(payload)
        }
        uni.showToast({ title: '保存成功', icon: 'success' })
        setTimeout(() => uni.navigateBack(), 700)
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

.form-item {
  margin-bottom: 24rpx;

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
    height: 180rpx;

    &.content {
      height: 480rpx;
    }
  }

  .picker-value {
    background: #f5f7f3;
    border-radius: 14rpx;
    padding: 20rpx;
    font-size: 28rpx;
    display: flex;
    justify-content: space-between;

    .arrow {
      color: #b0bab2;
    }
  }

  .cover-row {
    display: flex;
    align-items: center;

    .cover-preview {
      width: 200rpx;
      height: 120rpx;
      border-radius: 12rpx;
      background: #dcfce7;
      margin-right: 20rpx;
    }

    .cover-btn {
      padding: 14rpx 36rpx;
      border: 2rpx solid #16a34a;
      color: #16a34a;
      border-radius: 40rpx;
      font-size: 26rpx;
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
