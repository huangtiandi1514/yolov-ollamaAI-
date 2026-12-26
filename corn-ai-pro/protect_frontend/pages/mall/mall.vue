<template>
  <view class="page mall-page">
    <!-- 搜索栏 -->
    <view class="search-bar">
      <view class="search-box">
        <text class="search-icon">🔍</text>
        <input
          class="search-input"
          v-model="keyword"
          placeholder="搜索玉米病害·农药·农资"
          confirm-type="search"
          @confirm="handleSearch"
        />
      </view>
      <view class="search-btn" @click="handleSearch">搜索</view>
    </view>

    <!-- 京东农资专区 -->
    <view class="jd-channel" @click="goToJDAgricultural">
      <view class="jd-icon">🏪</view>
      <view class="jd-info">
        <text class="jd-title">京东农资 · 正品保障</text>
        <text class="jd-desc">官方直连，安心选购</text>
      </view>
      <text class="jd-arrow">›</text>
    </view>

    <!-- 对症购药 -->
    <view class="section">
      <view class="section-title">玉米病害 · 对症购药</view>
      <view class="drug-grid">
        <view
          v-for="(item, index) in drugCategory"
          :key="index"
          class="drug-card"
          @click="goToJD(item.keyword)"
        >
          <view class="drug-icon">{{ item.icon }}</view>
          <view class="drug-name">{{ item.name }}</view>
          <view class="drug-effect">{{ item.effect }}</view>
          <view class="go-buy">去京东购买 ›</view>
        </view>
      </view>
    </view>

    <!-- 常用农资 -->
    <view class="section">
      <view class="section-title">常用农资推荐</view>
      <view class="tool-card">
        <view
          v-for="(item, index) in toolList"
          :key="index"
          class="tool-item"
          @click="goToJD(item.keyword)"
        >
          <view class="tool-icon">{{ item.icon }}</view>
          <view class="tool-info">
            <view class="tool-name">{{ item.name }}</view>
            <view class="tool-desc">{{ item.desc }}</view>
          </view>
          <text class="tool-arrow">›</text>
        </view>
      </view>
    </view>

    <view class="footer-tip">点击商品将跳转京东官方平台选购</view>
  </view>
</template>

<script setup>
import { ref } from 'vue'

const keyword = ref('')

const drugCategory = ref([
  { name: '玉米大斑病', icon: '🍂', effect: '叶部长梭形大病斑', keyword: '玉米大斑病 戊唑醇 苯醚甲环唑 杀菌剂' },
  { name: '玉米小斑病', icon: '🍃', effect: '叶片小圆斑坏死', keyword: '玉米小斑病 百菌清 代森锰锌 农药' },
  { name: '玉米锈病', icon: '🌾', effect: '叶片黄褐色锈粉', keyword: '玉米锈病 三唑酮 戊唑醇 三唑类杀菌剂' },
  { name: '玉米茎腐病', icon: '🌱', effect: '茎基腐烂倒伏', keyword: '玉米茎腐病 恶霉灵 噻呋酰胺 灌根药剂' },
  { name: '玉米纹枯病', icon: '🌿', effect: '茎秆云纹状病斑', keyword: '玉米纹枯病 井冈霉素 噻呋酰胺 农药' },
  { name: '玉米黑粉病', icon: '🖤', effect: '瘤状黑粉孢子', keyword: '玉米黑粉病 三唑酮 福美双 拌种杀菌剂' },
  { name: '玉米蚜虫', icon: '🐛', effect: '吸汁叶片卷曲', keyword: '玉米蚜虫 吡虫啉 噻虫嗪 杀虫剂' },
  { name: '玉米螟虫', icon: '🐞', effect: '钻心蛀茎危害', keyword: '玉米螟 氯虫苯甲酰胺 甲维盐 杀虫剂' },
])

const toolList = ref([
  { icon: '🌱', name: '玉米专用复合肥', desc: '缓释高产型氮磷钾肥料', keyword: '玉米专用复合肥 缓释肥 高产' },
  { icon: '💧', name: '叶面肥 芸苔素', desc: '增产抗逆 调节生长', keyword: '玉米叶面肥 芸苔素内酯 增产' },
  { icon: '🌾', name: '玉米除草剂', desc: '苗后安全型 禾阔双除', keyword: '玉米苗后除草剂 烟嘧磺隆 莠去津' },
  { icon: '🧪', name: '拌种剂 种衣剂', desc: '防虫防病 出苗整齐', keyword: '玉米拌种剂 噻虫嗪 咯菌腈 种衣剂' },
])

const enrichKeyword = (originalKey) => {
  if (!originalKey || !originalKey.trim()) return originalKey
  const key = originalKey.trim()
  const terms = ['农药', '肥料', '除草剂', '拌种剂', '种衣剂', '叶面肥', '杀菌剂', '杀虫剂']
  const hasTerm = terms.some((t) => key.includes(t))
  if (hasTerm) return `${key} 农资 正品保障`
  if (key.includes('病') || key.includes('虫')) return `${key} 防治 特效药 农资`
  return key
}

const handleSearch = () => {
  if (!keyword.value.trim()) {
    uni.showToast({ title: '请输入搜索内容', icon: 'none' })
    return
  }
  goToJD(keyword.value)
}

const goToJDAgricultural = () => {
  goToJD('京东农资 正品保障')
}

const goToJD = (originalKey) => {
  const keyword = enrichKeyword(originalKey)
  const searchKey = encodeURIComponent(keyword)
  const mobileUrl = `https://search.m.jd.com/Search?keyword=${searchKey}&enc=utf-8`
  // #ifdef H5
  window.open(mobileUrl, '_blank')
  return
  // #endif
  // #ifdef APP-PLUS
  const jdParams = {
    category: 'jump',
    des: 'productList',
    keyWord: keyword,
    from: 'search',
  }
  const jdAppUrl = `openApp.jdMobile://virtual?params=${encodeURIComponent(JSON.stringify(jdParams))}`
  // Android 上显式指定京东包名，避免系统把自定义 scheme 交给浏览器吞掉。
  // #ifdef APP-ANDROID
  try {
    const main = plus.android.runtimeMainActivity()
    const Intent = plus.android.importClass('android.content.Intent')
    const Uri = plus.android.importClass('android.net.Uri')
    const intent = new Intent(Intent.ACTION_VIEW, Uri.parse(jdAppUrl))
    intent.setPackage('com.jingdong.app.mall')
    main.startActivity(intent)
    return
  } catch (err) {
    // 未安装京东或系统未注册对应页面时，继续尝试通用 scheme 和网页回退。
  }
  // #endif
  plus.runtime.openURL(jdAppUrl, () => {
    // 京东未安装或系统拒绝唤起时，退回手机网页搜索。
    plus.runtime.openURL(mobileUrl, () => showCopyLink(mobileUrl))
  })
  return
  // #endif
  // #ifndef APP-PLUS
  showCopyLink(mobileUrl)
  // #endif
}

const showCopyLink = (url) => {
  uni.showModal({
    title: '打开京东搜索',
    content: '无法自动打开京东，请复制搜索链接后在手机浏览器或京东 APP 中打开。',
    confirmText: '复制链接',
    success: (res) => {
      if (res.confirm) {
        uni.setClipboardData({
          data: url,
          success: () => uni.showToast({ title: '搜索链接已复制', icon: 'success' }),
        })
      }
    },
  })
}
</script>

<style lang="scss" scoped>
.mall-page {
  padding-bottom: 60rpx;
}

/* 搜索栏 */
.search-bar {
  position: sticky;
  top: 0;
  z-index: 100;
  padding: 20rpx 30rpx;
  background: $gradient-header;
  display: flex;
  gap: 20rpx;
  align-items: center;
  box-shadow: $shadow-md;
}
.search-box {
  flex: 1;
  height: 72rpx;
  background: #fff;
  border-radius: $radius-full;
  display: flex;
  align-items: center;
  gap: 12rpx;
  padding: 0 28rpx;
}
.search-icon {
  font-size: 26rpx;
}
.search-input {
  flex: 1;
  font-size: $font-base;
  color: $text-primary;
}
.search-btn {
  padding: 0 32rpx;
  height: 72rpx;
  line-height: 72rpx;
  background: #fff;
  color: $brand-dark;
  font-weight: 700;
  border-radius: $radius-full;
  font-size: $font-base;
  box-shadow: $shadow-sm;
}

/* 京东入口 */
.jd-channel {
  margin: 24rpx 24rpx 0;
  padding: 26rpx 28rpx;
  background: linear-gradient(135deg, #F3F0DC, #EFEBCF);
  border-radius: $radius-md;
  display: flex;
  align-items: center;
  gap: 20rpx;
  border: 2rpx solid rgba(154, 154, 69, 0.25);
  box-shadow: $shadow-sm;
}
.jd-icon {
  font-size: 44rpx;
}
.jd-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}
.jd-title {
  font-size: $font-md;
  color: #8A6D2E;
  font-weight: 700;
}
.jd-desc {
  font-size: $font-sm;
  color: #9A7B2F;
}
.jd-arrow {
  font-size: $font-lg;
  color: #9A9A45;
}

/* 区块 */
.section {
  margin: 30rpx 24rpx 0;
}
.section-title {
  font-size: $font-lg;
  font-weight: 700;
  color: $text-primary;
  margin-bottom: 20rpx;
  padding-left: 16rpx;
  border-left: 8rpx solid $brand;
}

/* 药品网格 */
.drug-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20rpx;
}
.drug-card {
  background: #fff;
  border-radius: $radius-md;
  padding: 28rpx 22rpx 20rpx;
  box-shadow: $shadow-sm;
  display: flex;
  flex-direction: column;
  border: 2rpx solid transparent;
  transition: all 0.2s ease;
}
.drug-card:active {
  transform: scale(0.96);
  border-color: rgba(108, 132, 80, 0.3);
}
.drug-icon {
  font-size: 60rpx;
  margin-bottom: 8rpx;
}
.drug-name {
  font-size: $font-base;
  font-weight: 700;
  color: $text-primary;
  margin-bottom: 6rpx;
}
.drug-effect {
  font-size: $font-sm;
  color: $text-muted;
  margin-bottom: 14rpx;
  line-height: 1.4;
  flex: 1;
}
.go-buy {
  font-size: $font-sm;
  color: $gold;
  font-weight: 700;
  border-top: 2rpx dashed #E3DEB0;
  padding-top: 14rpx;
  margin-top: 4rpx;
}

/* 农资列表 */
.tool-card {
  background: #fff;
  border-radius: $radius-md;
  overflow: hidden;
  box-shadow: $shadow-sm;
}
.tool-item {
  display: flex;
  align-items: center;
  gap: 24rpx;
  padding: 28rpx 24rpx;
  border-bottom: 2rpx solid $border-light;
}
.tool-item:last-child {
  border-bottom: none;
}
.tool-item:active {
  background: $bg-soft;
}
.tool-icon {
  width: 88rpx;
  height: 88rpx;
  line-height: 88rpx;
  text-align: center;
  font-size: 44rpx;
  background: $brand-soft;
  border-radius: 20rpx;
  flex-shrink: 0;
}
.tool-info {
  flex: 1;
}
.tool-name {
  font-size: $font-base;
  font-weight: 600;
  color: $text-primary;
  margin-bottom: 4rpx;
}
.tool-desc {
  font-size: $font-sm;
  color: $text-muted;
}
.tool-arrow {
  font-size: $font-lg;
  color: $text-muted;
}

.footer-tip {
  margin-top: 40rpx;
  text-align: center;
  font-size: $font-sm;
  color: $text-muted;
}
</style>
