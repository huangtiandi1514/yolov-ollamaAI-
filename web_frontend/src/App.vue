<script>
export default {
  onLaunch() {
    console.log('农业信息综合服务平台启动')
  },
  onShow() {},
  onHide() {},
}
</script>

<style lang="scss">
/* ===== 全局基础 ===== */
page {
  background-color: #f4f6f4;
  color: #24332a;
  font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica,
    'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
  font-size: 28rpx;
  line-height: 1.6;
}

view,
text,
input,
textarea,
button,
image {
  box-sizing: border-box;
}

/* ===== uni-app H5 输入框高度修正 ===== */
uni-input {
  height: auto !important;
}
uni-input .uni-input-wrapper,
uni-input .uni-input-input {
  height: auto !important;
  min-height: 1.4em;
}

/* ===== 通用容器 ===== */
.page-container {
  padding: 24rpx;
}

/* 现代圆角卡片 + 轻阴影 */
.card {
  background: #ffffff;
  border-radius: 24rpx;
  box-shadow: 0 4rpx 24rpx rgba(18, 59, 31, 0.06);
  padding: 24rpx;
  margin-bottom: 20rpx;
}

/* 区块标题 */
.section-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 32rpx 4rpx 20rpx;

  .title-left {
    display: flex;
    align-items: center;
    font-size: 32rpx;
    font-weight: 700;
    color: #123b1f;

    .bar {
      width: 8rpx;
      height: 32rpx;
      background: linear-gradient(180deg, #22c55e, #16a34a);
      border-radius: 4rpx;
      margin-right: 14rpx;
    }
  }

  .more {
    font-size: 26rpx;
    color: #7c8b80;
  }
}

/* ===== 按钮 ===== */
.btn-primary {
  background: linear-gradient(135deg, #22c55e, #16a34a);
  color: #fff;
  border-radius: 999rpx;
  font-size: 30rpx;
  font-weight: 600;
  border: none;
  box-shadow: 0 8rpx 20rpx rgba(22, 163, 74, 0.28);

  &::after {
    border: none;
  }

  &:active {
    opacity: 0.9;
    transform: translateY(1rpx);
  }
}

.btn-outline {
  background: #ffffff;
  color: #16a34a;
  border: 2rpx solid #16a34a;
  border-radius: 999rpx;
  font-size: 30rpx;
  font-weight: 600;

  &::after {
    border: none;
  }
}

/* ===== 状态/空态 ===== */
.state-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100rpx 40rpx;
  color: #7c8b80;
  font-size: 28rpx;

  .state-icon {
    font-size: 64rpx;
    margin-bottom: 20rpx;
  }
}

/* ===== 标签 ===== */
.tag {
  display: inline-flex;
  align-items: center;
  padding: 4rpx 18rpx;
  border-radius: 999rpx;
  font-size: 22rpx;
  font-weight: 600;
  color: #16a34a;
  background: #dcfce7;
}
</style>
