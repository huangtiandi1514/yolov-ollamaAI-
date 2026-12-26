<template>
  <view class="map-page">
    <map
      id="hospitalMap"
      class="map"
      :latitude="currentLat"
      :longitude="currentLng"
      :scale="mapScale"
      :markers="markers"
      :polyline="polyline"
      :show-location="false"
      :enable-traffic="false"
      :enable-building="false"
      :enable-rotate="false"
      :enable-overlooking="false"
      :enable-satellite="false"
      :show-compass="false"
      :skeleton="true"
      @markertap="onMarkerTap"
    />

    <!-- 顶部标题栏 -->
    <view class="top-bar">
      <view class="top-bar-left">
        <text class="title">🌾 附近农业站点</text>
      </view>
      <view class="top-bar-right">
        <text class="refresh-btn" @click="refreshLocation">⟳</text>
      </view>
    </view>

    <!-- 顶部医院卡片列表 -->
    <scroll-view
      v-if="hospitalList.length && !isNavigating"
      scroll-x
      class="hospital-scroll-top"
      :show-scrollbar="false"
    >
      <view
        v-for="(item, index) in hospitalList"
        :key="index"
        class="hospital-card"
        :class="{ active: index === activeIndex }"
        @click="selectHospital(item, index)"
      >
        <view class="card-rank" :class="getRankClass(index)">
          <text class="rank-number">{{ index + 1 }}</text>
        </view>
        <view class="card-content">
          <view class="card-header">
            <view class="hospital-name-wrapper">
              <text class="hospital-name">{{ item.name }}</text>
              <view class="hospital-tag" v-if="index === 0">推荐</view>
              <view class="hospital-tag distance-tag" v-if="item.distance && item.distance < 500">最近</view>
            </view>
            <view class="hospital-distance">
              <text class="distance-icon">📍</text>
              <text class="distance-text">{{ formatDistance(item.distance) }}</text>
            </view>
          </view>
          <view class="card-body">
            <view class="hospital-address-wrapper">
              <text class="address-icon">🏠</text>
              <text class="hospital-address">{{ item.address }}</text>
            </view>
            <button class="nav-mini-btn" @click.stop="startNavigate(item)">导航</button>
          </view>
        </view>
      </view>
    </scroll-view>

    <!-- 导航顶部提示 -->
    <view class="nav-top-tip" v-if="isNavigating && routeInfo">
      <view class="nav-tip-content">
        <text class="nav-tip-icon">🚗</text>
        <text class="nav-tip-text">前往 {{ routeInfo.end_name }}</text>
      </view>
      <view class="nav-tip-right">
        <text class="nav-tip-distance">{{ routeInfo.distance }}</text>
        <button class="exit-nav-btn" @click="exitNavigate">退出</button>
      </view>
    </view>

    <!-- 导航步骤提示 -->
    <view class="step-tip" v-if="isNavigating && currentNavStep">
      <view class="step-tip-content">
        <text class="step-icon">➡️</text>
        <view class="step-desc">
          <view class="step-instruct">{{ currentNavStep.instruction }}</view>
          <view class="step-dis">剩余 {{ formatDistance(currentNavStep.distance) }}</view>
        </view>
      </view>
    </view>

    <!-- 搜索定位栏 -->
    <view class="loc-bar" v-if="!isNavigating">
      <view class="loc-search">
        <text class="loc-icon">🔍</text>
        <input
          v-model="locKeyword"
          class="loc-input"
          placeholder="搜索地点定位，如：广州从化"
          confirm-type="search"
          @confirm="locateByKeyword"
        />
      </view>
      <view class="loc-btn" @click="locateByKeyword">定位</view>
    </view>

    <!-- AI 导航按钮 -->
    <view class="ai-btn" @click="showPanel = true" v-if="!showPanel && !isNavigating">
      <text class="ai-btn-icon">🤖</text>
      <text class="ai-btn-text">AI导航</text>
    </view>

    <!-- 遮罩 -->
    <view class="mask" v-if="showPanel && !isNavigating" @click="showPanel = false"></view>

    <!-- 导航面板 -->
    <view class="nav-panel" v-if="showPanel && !isNavigating">
      <view class="panel-header">
        <text class="panel-title">AI 智能导航</text>
        <text class="close-btn" @click="showPanel = false">✕</text>
      </view>

      <view class="input-box">
        <input
          v-model="destination"
          class="input"
          placeholder="请输入目的地"
          confirm-type="search"
          @confirm="sendNavigate()"
        />
        <button class="send-btn" @click="sendNavigate()" :loading="loadingNav">导航</button>
      </view>

      <view class="way-list">
        <view class="way-item" :class="{ active: navWay === 'driving' }" @click="navWay = 'driving'">
          <text class="way-icon">🚗</text>
          <text>驾车</text>
        </view>
        <view class="way-item" :class="{ active: navWay === 'walking' }" @click="navWay = 'walking'">
          <text class="way-icon">🚶</text>
          <text>步行</text>
        </view>
        <view class="way-item" :class="{ active: navWay === 'riding' }" @click="navWay = 'riding'">
          <text class="way-icon">🚴</text>
          <text>骑行</text>
        </view>
      </view>

      <scroll-view scroll-y class="route-box" v-if="routeInfo">
        <view class="summary">
          <view class="summary-item">
            <text class="summary-label">全程</text>
            <text class="summary-value">{{ routeInfo.distance }}</text>
          </view>
          <view class="summary-item">
            <text class="summary-label">预计</text>
            <text class="summary-value">{{ routeInfo.duration }}</text>
          </view>
        </view>
        <view class="step" v-for="(step, index) in routeInfo.steps" :key="index">
          <view class="step-index">{{ index + 1 }}</view>
          <view class="step-content">
            <view class="step-text">{{ step.instruction }}</view>
            <view class="step-distance">{{ formatDistance(step.distance) }}</view>
          </view>
        </view>
        <view class="native-box">
          <button class="native-btn amap" @click="openNativeMap('amap')">
            <text class="native-icon">🗺️</text>
            高德导航
          </button>
          <button class="native-btn bmap" @click="openNativeMap('bmap')">
            <text class="native-icon">🗺️</text>
            百度导航
          </button>
        </view>
      </scroll-view>
    </view>

    <!-- 加载遮罩 -->
    <view class="loading-mask" v-if="loading">
      <view class="loading-box">
        <view class="loading-spinner"></view>
        <text class="loading-text">正在加载附近农业站点...</text>
      </view>
    </view>

    <!-- 空状态 -->
    <view class="empty" v-if="!loading && hospitalList.length === 0">
      <text class="empty-icon">🏥</text>
      <text class="empty-text">暂未找到附近农业站点</text>
      <button class="empty-btn" @click="refreshLocation">重新加载</button>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, watch } from 'vue'
import { getNearbyHospitals, aiNavigate, textToSpeech, searchPlace } from '@/services/api/index.js'
import config from '@/config/index.js'
import { toast, showLoading, hideLoading } from '@/utils/feedback.js'
import { formatDistance } from '@/utils/format.js'

// ====================== 图标路径配置 ======================
const MARKER_ICON = {
  user: '/static/marker.png',
  hospital: '/static/marker.png',
  dest: '/static/marker.png',
}

// 核心状态
const currentLat = ref(23.2056)
const currentLng = ref(113.2781)
const mapScale = ref(15)
const markers = ref([])
const polyline = ref([])
const hospitalList = ref([])
const loading = ref(true)
const activeIndex = ref(-1)
const showPanel = ref(false)
const destination = ref('')
const loadingNav = ref(false)
const navWay = ref('driving')
const locKeyword = ref('')
const routeInfo = ref(null)
const isNavigating = ref(false)
const currentStepIdx = ref(0)

let mapContext = null
let audioCtx = null
let isSearching = false
let lastSearchPos = { lat: 0, lng: 0 }
const SEARCH_THRESHOLD = 500

// ====================== 用户定位标记 ======================
const userMarker = {
  id: 0,
  latitude: 23.2056,
  longitude: 113.2781,
  iconPath: MARKER_ICON.user,
  width: 44,
  height: 44,
  anchor: { x: 0.5, y: 1 },
  callout: {
    content: '我的位置',
    color: '#6C8450',
    fontSize: 12,
    borderRadius: 6,
    bgColor: '#fff',
    padding: 6,
    display: 'ALWAYS',
  },
}
let poiMarkers = []

// ========== 工具函数 ==========
const throttle = (fn, delay = 1000) => {
  let last = 0
  return (...args) => {
    const now = Date.now()
    if (now - last >= delay) {
      last = now
      fn(...args)
    }
  }
}

const calcDistance = (lat1, lng1, lat2, lng2) => {
  const rad = (d) => (d * Math.PI) / 180
  const a = rad(lat1) - rad(lat2)
  const b = rad(lng1) - rad(lng2)
  const s =
    2 *
    Math.asin(
      Math.sqrt(
        Math.sin(a / 2) ** 2 + Math.cos(rad(lat1)) * Math.cos(rad(lat2)) * Math.sin(b / 2) ** 2
      )
    )
  return Math.round(s * 6378137)
}

const currentNavStep = computed(() => routeInfo.value?.steps?.[currentStepIdx.value] || null)

// ========== 排名样式 ==========
const getRankClass = (index) => {
  if (index === 0) return 'rank-gold'
  if (index === 1) return 'rank-silver'
  if (index === 2) return 'rank-bronze'
  return 'rank-default'
}

let locationHandler = throttle(onLocationChange, 1000)

// ========== 生命周期 ==========
onMounted(() => {
  mapContext = uni.createMapContext('hospitalMap')
  markers.value = [userMarker]
  audioCtx = uni.createInnerAudioContext()
  initLocation()
})

onUnmounted(() => {
  uni.offLocationChange(locationHandler)
  uni.stopLocationUpdate()
  audioCtx?.destroy()
})

watch(isNavigating, (isNav) => {
  if (isNav) {
    locationHandler = throttle(onLocationChange, 2000)
    poiMarkers = []
    markers.value = [{ ...userMarker, latitude: currentLat.value, longitude: currentLng.value }]
    mapScale.value = 17
  } else {
    locationHandler = throttle(onLocationChange, 1000)
    polyline.value = []
    routeInfo.value = ''
    destination.value = ''
    mapScale.value = 15
    getHospitalList()
  }
})

// ========== 定位与站点 ==========
const initLocation = () => {
  uni.getLocation({
    type: 'gcj02',
    success: (res) => {
      updateUserPos(res.latitude, res.longitude)
      getHospitalList()
    },
    fail: getHospitalList,
  })
  uni.startLocationUpdate({
    success: () => uni.onLocationChange(locationHandler),
    fail: () => toast('定位未开启，使用默认坐标'),
  })
}

function onLocationChange(res) {
  const { latitude, longitude } = res
  updateUserPos(latitude, longitude)
  if (!isNavigating.value) {
    const dis = calcDistance(lastSearchPos.lat, lastSearchPos.lng, latitude, longitude)
    if (dis >= SEARCH_THRESHOLD && !isSearching) getHospitalList()
  } else {
    checkNavStep(latitude, longitude)
  }
}

const updateUserPos = (lat, lng) => {
  currentLat.value = lat
  currentLng.value = lng
  userMarker.latitude = lat
  userMarker.longitude = lng
  markers.value = isNavigating.value ? [userMarker] : [userMarker, ...poiMarkers]
  if (isNavigating.value) mapContext.moveToLocation({ latitude: lat, longitude: lng, animation: false })
}

const goBack = () => {
  const pages = getCurrentPages()
  if (pages.length > 1) {
    uni.navigateBack()
  } else {
    uni.switchTab({ url: '/pages/dashboard/dashboard' })
  }
}

const refreshLocation = () => {
  showLoading('定位中...')
  uni.getLocation({
    type: 'gcj02',
    success: (res) => {
      updateUserPos(res.latitude, res.longitude)
      getHospitalList()
      hideLoading()
      toast('定位成功', 'success')
    },
    fail: () => {
      hideLoading()
      toast('定位失败')
    },
  })
}

// 关键词搜索定位（无 GPS 环境下可用）
const locateByKeyword = async () => {
  const kw = (locKeyword.value || '').trim()
  if (!kw) {
    toast('请输入要搜索的地点')
    return
  }
  showLoading('搜索中...')
  try {
    const place = await searchPlace(kw, currentLng.value, currentLat.value)
    updateUserPos(place.latitude, place.longitude)
    getHospitalList()
    mapContext.moveToLocation({ latitude: place.latitude, longitude: place.longitude, animation: true })
    toast('已定位到：' + place.name, 'success')
  } catch (e) {
    toast((e && e.msg) || '未找到该地点')
  } finally {
    hideLoading()
  }
}

const getHospitalList = async () => {
  if (isSearching) return
  isSearching = true
  lastSearchPos = { lat: currentLat.value, lng: currentLng.value }
  try {
    const res = await getNearbyHospitals(currentLng.value, currentLat.value)
    if (Array.isArray(res.list)) {
      hospitalList.value = res.list
      poiMarkers = res.list.map((item, idx) => ({
        id: idx + 1,
        latitude: item.latitude,
        longitude: item.longitude,
        iconPath: MARKER_ICON.hospital,
        width: 40,
        height: 40,
        anchor: { x: 0.5, y: 1 },
        callout: { content: item.name, display: 'BYCLICK', fontSize: 12 },
      }))
      markers.value = [userMarker, ...poiMarkers]
    }
  } catch {
    toast('站点加载失败')
  } finally {
    loading.value = false
    isSearching = false
  }
}

// ========== 交互逻辑 ==========
const onMarkerTap = (e) => {
  const mid = e.detail.markerId
  if (mid === 0) return
  const idx = mid - 1
  activeIndex.value = idx
  const item = hospitalList.value[idx]
  uni.showActionSheet({
    itemList: ['查看详情', '导航前往'],
    success: (tap) =>
      tap.tapIndex === 0
        ? uni.showModal({
            title: item.name,
            content: `地址：${item.address}\n距离：${formatDistance(item.distance)}`,
            showCancel: false,
          })
        : startNavigate(item),
  })
}

const selectHospital = (item, index) => {
  activeIndex.value = index
  mapContext.moveToLocation({ latitude: item.latitude, longitude: item.longitude })
}

const startNavigate = (item) => {
  destination.value = item.name
  showPanel.value = false
  sendNavigate(() => enterNavMode())
}

// ========== 导航核心 ==========
const sendNavigate = async (callback) => {
  const target = (destination.value || '').trim()
  if (!target) {
    toast('请输入目的地')
    return
  }
  if (loadingNav.value) return
  loadingNav.value = true
  try {
    const data = await aiNavigate({
      start_lng: currentLng.value,
      start_lat: currentLat.value,
      end_name: target,
      way: navWay.value,
    })
    routeInfo.value = data
    const points = data.route.map((p) => ({ longitude: p[0], latitude: p[1] }))
    polyline.value = [
      { points, color: '#6C8450', width: 8, borderWidth: 2, arrowLine: true },
    ]

    const destMarker = {
      id: 9999,
      latitude: data.end_lat,
      longitude: data.end_lng,
      iconPath: MARKER_ICON.dest,
      width: 48,
      height: 48,
      anchor: { x: 0.5, y: 1 },
      callout: {
        content: data.end_name,
        display: 'ALWAYS',
        fontSize: 13,
        bgColor: '#6C8450',
        color: '#fff',
        padding: 8,
        borderRadius: 8,
      },
    }
    markers.value = [
      { ...userMarker, latitude: currentLat.value, longitude: currentLng.value },
      destMarker,
    ]
    // 视图定位：H5 下 includePoints 会异常缩放到世界视图，改用 scale + center
    mapScale.value = 16
    // #ifdef H5
    setTimeout(() => {
      try {
        mapContext.moveToLocation({ latitude: currentLat.value, longitude: currentLng.value, animation: true })
      } catch (e) { /* ignore */ }
    }, 300)
    // #endif
    // #ifndef H5
    setTimeout(
      () => mapContext.includePoints({ points, padding: [120, 40, 240, 40], animation: true }),
      300
    )
    // #endif
    callback?.()
  } catch (err) {
    toast((err && err.msg) || '路线规划失败')
  } finally {
    loadingNav.value = false
  }
}

const enterNavMode = () => {
  isNavigating.value = true
  currentStepIdx.value = 0
  speakTTS(currentNavStep.value.instruction)
}

const exitNavigate = () => {
  isNavigating.value = false
  currentStepIdx.value = 0
  toast('已退出导航')
}

const checkNavStep = (lat, lng) => {
  if (!routeInfo.value?.steps || currentStepIdx.value >= routeInfo.value.steps.length - 1) return
  const idx = Math.min(currentStepIdx.value + 1, routeInfo.value.route.length - 1)
  const [pLng, pLat] = routeInfo.value.route[idx]
  if (calcDistance(lat, lng, pLat, pLng) < 50) {
    currentStepIdx.value++
    speakTTS(currentNavStep.value.instruction)
  }
}

const speakTTS = async (text) => {
  if (!text) return
  try {
    const res = await textToSpeech(text)
    if (res && res.url && audioCtx) {
      audioCtx.stop()
      audioCtx.src = config.BASE_URL + res.url
      audioCtx.play()
    }
  } catch (e) {
    console.log('语音播报失败', e)
  }
}

const openNativeMap = (type) => {
  if (!routeInfo.value) return
  const { end_lat, end_lng, end_name } = routeInfo.value
  if (type === 'amap') {
    uni.openLocation({
      latitude: Number(end_lat),
      longitude: Number(end_lng),
      name: end_name,
      scale: 18,
      fail: () => toast('未安装高德地图'),
    })
  } else {
    // #ifdef APP-PLUS
    try {
      plus.runtime.openURL(
        `baidumap://map/direction?destination=latlng:${end_lat},${end_lng}|name:${encodeURIComponent(end_name)}&mode=${navWay.value}`,
        () => toast('未安装百度地图')
      )
    } catch (e) {
      toast('未安装百度地图')
    }
    // #endif
    // #ifndef APP-PLUS
    uni.showModal({
      title: '百度导航',
      content: '百度地图导航仅在 App 端可用，请使用高德导航。',
      showCancel: false,
    })
    // #endif
  }
}
</script>

<style lang="scss" scoped>
.map-page {
  width: 100vw;
  height: 100vh;
  position: relative;
  overflow: hidden;
}
.map {
  width: 100%;
  height: 100%;
}

/* ========== 顶部标题栏 ========== */
.top-bar {
  position: absolute;
  top: calc(var(--status-bar-height, 20px) + 12rpx);
  left: 24rpx;
  right: 24rpx;
  height: 88rpx;
  background: rgba(255, 255, 255, 0.96);
  backdrop-filter: blur(12px);
  border-radius: 44rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28rpx;
  box-shadow: 0 8rpx 32rpx rgba(55, 71, 42, 0.18);
  z-index: 20;
}
.top-bar-left {
  display: flex;
  align-items: center;
  gap: 12rpx;
}
.title {
  font-size: 17px;
  font-weight: 700;
  color: #2F3B2A;
}
.top-bar-right .refresh-btn {
  font-size: 26px;
  color: #6C8450;
  font-weight: 700;
  padding: 4rpx 12rpx;
}

/* ========== 顶部医院卡片 ========== */
.hospital-scroll-top {
  position: absolute;
  top: calc(var(--status-bar-height, 20px) + 120rpx);
  left: 0;
  right: 0;
  height: 170px;
  white-space: nowrap;
  z-index: 15;
  padding: 0 16rpx;
  box-sizing: border-box;
}
.hospital-card {
  display: inline-flex;
  width: 320px;
  margin-right: 16rpx;
  background: #ffffff;
  border-radius: 20rpx;
  padding: 16rpx 18rpx;
  box-shadow: 0 6rpx 24rpx rgba(55, 71, 42, 0.12);
  border: 2rpx solid transparent;
  transition: all 0.2s ease;
  vertical-align: top;
}
.hospital-card.active {
  border-color: #6C8450;
  background: #F1F6EC;
}
.card-rank {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 12px;
  flex-shrink: 0;
}
.rank-number {
  font-size: 16px;
  font-weight: 800;
  color: #fff;
}
.rank-gold { background: linear-gradient(135deg, #B3B35A, #9A9A45); }
.rank-silver { background: linear-gradient(135deg, #cbd5e1, #94a3b8); }
.rank-bronze { background: linear-gradient(135deg, #D9A9A0, #8A6D2E); }
.rank-default { background: #e5e7eb; }
.rank-default .rank-number { color: #7A8873; }

.card-content {
  flex: 1;
  min-width: 0;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}
.hospital-name-wrapper {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
}
.hospital-name {
  font-size: 15px;
  font-weight: 700;
  color: #2F3B2A;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.hospital-tag {
  flex-shrink: 0;
  font-size: 10px;
  color: #fff;
  background: linear-gradient(135deg, #8FA873, #4C6138);
  padding: 2px 8px;
  border-radius: 10px;
}
.hospital-tag.distance-tag {
  background: linear-gradient(135deg, #B3B35A, #9A9A45);
}
.hospital-distance {
  display: flex;
  align-items: center;
  gap: 2px;
  flex-shrink: 0;
}
.distance-text {
  font-size: 12px;
  color: #6C8450;
  font-weight: 600;
}
.card-body {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 10px;
}
.hospital-address-wrapper {
  display: flex;
  align-items: center;
  gap: 4px;
  min-width: 0;
  flex: 1;
}
.hospital-address {
  font-size: 12px;
  color: #7A8873;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.nav-mini-btn {
  flex-shrink: 0;
  margin: 0;
  margin-left: 10px;
  height: 30px;
  line-height: 30px;
  padding: 0 16px;
  background: linear-gradient(135deg, #8FA873, #4C6138);
  color: #fff;
  font-size: 12px;
  border-radius: 15px;
  border: none;
}

/* ========== 导航提示 ========== */
.nav-top-tip {
  position: absolute;
  top: calc(var(--status-bar-height, 20px) + 12rpx);
  left: 24rpx;
  right: 24rpx;
  height: 88rpx;
  background: rgba(255, 255, 255, 0.97);
  border-radius: 44rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24rpx;
  box-shadow: 0 8rpx 32rpx rgba(55, 71, 42, 0.2);
  z-index: 30;
}
.nav-tip-content {
  display: flex;
  align-items: center;
  gap: 12rpx;
  flex: 1;
  min-width: 0;
}
.nav-tip-text {
  font-size: 15px;
  font-weight: 600;
  color: #2F3B2A;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.nav-tip-right {
  display: flex;
  align-items: center;
  gap: 16rpx;
  flex-shrink: 0;
}
.nav-tip-distance {
  font-size: 14px;
  font-weight: 700;
  color: #6C8450;
}
.exit-nav-btn {
  height: 56rpx;
  line-height: 56rpx;
  margin: 0;
  padding: 0 24rpx;
  background: #F6E3E1;
  color: #A94441;
  font-size: 13px;
  border-radius: 28rpx;
  border: none;
}

.step-tip {
  position: absolute;
  left: 24rpx;
  right: 24rpx;
  bottom: calc(200px + env(safe-area-inset-bottom));
  background: rgba(255, 255, 255, 0.97);
  border-radius: 20rpx;
  padding: 16rpx 20rpx;
  box-shadow: 0 8rpx 32rpx rgba(55, 71, 42, 0.18);
  z-index: 30;
}
.step-tip-content {
  display: flex;
  align-items: center;
  gap: 14rpx;
}
.step-icon {
  font-size: 20px;
}
.step-desc {
  flex: 1;
}
.step-instruct {
  font-size: 14px;
  color: #2F3B2A;
  font-weight: 600;
  line-height: 1.4;
}
.step-dis {
  font-size: 12px;
  color: #7A8873;
  margin-top: 2px;
}

/* ========== 搜索定位栏 ========== */
.loc-bar {
  position: absolute;
  left: 24rpx;
  right: 24rpx;
  bottom: calc(210px + env(safe-area-inset-bottom));
  display: flex;
  gap: 16rpx;
  z-index: 26;
}
.loc-search {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 10rpx;
  background: rgba(255, 255, 255, 0.97);
  border-radius: 44rpx;
  padding: 0 24rpx;
  height: 80rpx;
  box-shadow: 0 8rpx 28rpx rgba(55, 71, 42, 0.18);
}
.loc-icon {
  font-size: 26rpx;
}
.loc-input {
  flex: 1;
  font-size: 15px;
  color: #2F3B2A;
}
.loc-btn {
  height: 80rpx;
  padding: 0 32rpx;
  line-height: 80rpx;
  background: linear-gradient(135deg, #8FA873, #6C8450);
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  border-radius: 44rpx;
  box-shadow: 0 8rpx 28rpx rgba(108, 132, 80, 0.35);
  flex-shrink: 0;
}

/* ========== AI 导航按钮 ========== */
.ai-btn {
  position: absolute;
  right: 28rpx;
  bottom: calc(120px + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4rpx;
  padding: 20rpx 24rpx;
  background: rgba(255, 255, 255, 0.96);
  border-radius: 24rpx;
  box-shadow: 0 8rpx 32rpx rgba(55, 71, 42, 0.2);
  z-index: 25;
}
.ai-btn-icon {
  font-size: 24px;
}
.ai-btn-text {
  font-size: 11px;
  color: #6C8450;
  font-weight: 600;
}

/* ========== 导航面板 ========== */
.mask {
  position: fixed;
  inset: 0;
  background: rgba(47, 59, 42, 0.4);
  z-index: 40;
}
.nav-panel {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  background: #ffffff;
  border-radius: 28rpx 28rpx 0 0;
  z-index: 50;
  max-height: 75vh;
  display: flex;
  flex-direction: column;
  padding-bottom: 20px;
  animation: slideUp 0.25s ease;
}
.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px 8px;
}
.panel-title {
  font-size: 18px;
  font-weight: 700;
  color: #2F3B2A;
}
.close-btn {
  font-size: 20px;
  color: #A3B098;
  padding: 4px 8px;
}
.input-box {
  padding: 12px 20px;
  display: flex;
  gap: 12px;
  align-items: center;
}
.input {
  flex: 1;
  height: 44px;
  padding: 0 16px;
  background: #EFF4EB;
  border-radius: 22px;
  font-size: 15px;
  border: none;
}
.send-btn {
  flex-shrink: 0;
  height: 44px;
  padding: 0 24px;
  background: linear-gradient(135deg, #8FA873, #4C6138);
  color: #fff;
  border-radius: 22px;
  font-size: 15px;
  font-weight: 600;
  border: none;
}
.way-list {
  display: flex;
  gap: 12px;
  padding: 12px 20px;
  border-bottom: 1px solid #f0f4f1;
}
.way-item {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px 0;
  border-radius: 22px;
  font-size: 14px;
  background: #EFF4EB;
  color: #7A8873;
  transition: all 0.2s ease;
}
.way-item.active {
  background: linear-gradient(135deg, #8FA873, #4C6138);
  color: #fff;
  box-shadow: 0 4px 16px rgba(108, 132, 80, 0.3);
}
.way-icon {
  font-size: 18px;
}
.route-box {
  flex: 1;
  padding: 0 20px 20px;
  max-height: 300px;
}
.summary {
  display: flex;
  gap: 32px;
  padding: 16px 0;
  border-bottom: 1px solid #f0f4f1;
}
.summary-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.summary-label {
  font-size: 12px;
  color: #A3B098;
}
.summary-value {
  font-size: 16px;
  font-weight: 700;
  color: #6C8450;
}
.step {
  display: flex;
  gap: 14px;
  padding: 14px 0;
  border-bottom: 1px solid #F6F9F2;
}
.step-index {
  width: 28px;
  height: 28px;
  line-height: 28px;
  text-align: center;
  background: #6C8450;
  color: #fff;
  border-radius: 50%;
  font-size: 13px;
  flex-shrink: 0;
  margin-top: 2px;
}
.step-content {
  flex: 1;
}
.step-text {
  font-size: 14px;
  color: #2F3B2A;
  line-height: 1.5;
}
.step-distance {
  font-size: 12px;
  color: #A3B098;
  margin-top: 2px;
}
.native-box {
  display: flex;
  gap: 12px;
  padding: 16px 0 8px;
}
.native-btn {
  flex: 1;
  height: 44px;
  border-radius: 22px;
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}
.native-btn.amap {
  background: linear-gradient(135deg, #1890ff, #40a9ff);
}
.native-btn.bmap {
  background: linear-gradient(135deg, #29b6f6, #4fc3f7);
}
.native-icon {
  font-size: 16px;
}

/* ========== 加载 / 空状态 ========== */
.loading-mask {
  position: fixed;
  inset: 0;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(4px);
  z-index: 60;
  display: flex;
  align-items: center;
  justify-content: center;
}
.loading-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}
.loading-spinner {
  width: 48px;
  height: 48px;
  border: 4px solid #E2EADB;
  border-top-color: #6C8450;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}
.loading-text {
  font-size: 15px;
  color: #7A8873;
}
.empty {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  z-index: 9;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}
.empty-icon {
  font-size: 48px;
}
.empty-text {
  font-size: 16px;
  color: #A3B098;
}
.empty-btn {
  padding: 10px 28px;
  background: #6C8450;
  color: #fff;
  border-radius: 22px;
  font-size: 14px;
  border: none;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
@keyframes slideUp {
  from { transform: translateY(100%); }
  to { transform: translateY(0); }
}

@supports (padding: max(0px)) {
  .nav-panel {
    padding-bottom: max(20px, env(safe-area-inset-bottom));
  }
}

/* ========== 超小屏手机适配 ========== */
@media screen and (max-width: 360px) {
  .hospital-card {
    width: 250px;
    padding: 10px 12px;
  }
  .hospital-name {
    font-size: 13px;
  }
  .nav-tip-distance {
    font-size: 12px;
  }
  .loc-btn {
    padding: 0 24rpx;
  }
}

/* ========== 横屏 / 平板：浮层限宽居中 ========== */
@media screen and (min-width: 768px) {
  .top-bar,
  .hospital-scroll-top,
  .nav-top-tip,
  .step-tip,
  .loc-bar {
    max-width: 720px;
    margin-left: auto;
    margin-right: auto;
  }
}

</style>
