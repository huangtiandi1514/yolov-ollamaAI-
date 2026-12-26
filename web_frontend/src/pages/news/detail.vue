<template>
  <view class="detail-page">
    <view v-if="loading" class="page-container">
      <StateBox type="loading" />
    </view>
    <view v-else-if="error" class="page-container">
      <StateBox type="error" text="加载失败，请重试" :retry="true" @retry="loadData" />
    </view>
    <template v-else-if="detail.id">
      <image v-if="detail.cover" class="cover" :src="coverUrl" mode="aspectFill" />
      <view class="article">
        <view class="title">{{ detail.title }}</view>
        <view class="meta">
          <text class="source">{{ detail.source }}</text>
          <text>{{ detail.author }}</text>
          <text>{{ time }}</text>
          <text>阅读 {{ detail.view_count || 0 }}</text>
        </view>
        <view class="summary" v-if="detail.summary">{{ detail.summary }}</view>
        <view class="content">{{ detail.content }}</view>
        <view class="tag-row">
          <text class="tag"># {{ detail.category }}</text>
        </view>
      </view>

      <!-- 相关文章 -->
      <view class="related" v-if="detail.related && detail.related.length">
        <view class="section-title">
          <view class="title-left"><view class="bar"></view>相关文章</view>
        </view>
        <NewsCard v-for="n in detail.related" :key="n.id" :item="n" />
      </view>
    </template>
  </view>
</template>

<script>
import { getNewsDetail } from '@/api/news'
import { formatTime, resolveUrl } from '@/utils/format'
import NewsCard from '@/components/NewsCard.vue'
import StateBox from '@/components/StateBox.vue'

export default {
  components: { NewsCard, StateBox },
  data() {
    return {
      id: '',
      detail: {},
      loading: true,
      error: false,
    }
  },
  computed: {
    coverUrl() {
      return resolveUrl(this.detail.cover)
    },
    time() {
      return formatTime(this.detail.published_at)
    },
  },
  onLoad(options) {
    this.id = options.id
    this.loadData()
  },
  methods: {
    async loadData() {
      this.loading = true
      this.error = false
      try {
        this.detail = await getNewsDetail(this.id)
      } catch (e) {
        this.error = true
      } finally {
        this.loading = false
      }
    },
  },
}
</script>

<style lang="scss" scoped>
.detail-page {
  padding-bottom: 60rpx;
}

.cover {
  width: 100%;
  height: 400rpx;
  background: #dcfce7;
}

.article {
  background: #fff;
  padding: 32rpx;
  border-radius: 0 0 24rpx 24rpx;

  .title {
    font-size: 40rpx;
    font-weight: 700;
    color: #123b1f;
    line-height: 1.4;
  }

  .meta {
    margin-top: 20rpx;
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    font-size: 24rpx;
    color: #8a938c;

    text {
      margin-right: 24rpx;
    }

    .source {
      color: #16a34a;
    }
  }

  .summary {
    margin-top: 24rpx;
    padding: 20rpx;
    background: #e9f8ee;
    border-radius: 12rpx;
    font-size: 26rpx;
    color: #44534a;
    line-height: 1.7;
  }

  .content {
    margin-top: 28rpx;
    font-size: 30rpx;
    color: #2c3e2d;
    line-height: 1.9;
    white-space: pre-wrap;
  }

  .tag-row {
    margin-top: 32rpx;
  }
}

.related {
  padding: 0 24rpx;
}
</style>
