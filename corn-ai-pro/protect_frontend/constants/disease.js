/**
 * 病害等级与 UI 映射
 * key: 服务端返回的等级（健康/正常/轻度/中度/重度）
 */
export const RISK_LEVELS = {
  健康: { key: 'healthy', label: '健康', color: '#6C8450', bg: '#E3EEDB', risk: 0, icon: '✅' },
  正常: { key: 'normal', label: '正常', color: '#6C8450', bg: '#E3EEDB', risk: 0, icon: '✅' },
  轻度: { key: 'light', label: '轻度', color: '#9A9A45', bg: '#EFEBCF', risk: 30, icon: '⚠️' },
  中度: { key: 'medium', label: '中度', color: '#C0853C', bg: '#F3E7D3', risk: 60, icon: '🚨' },
  重度: { key: 'heavy', label: '重度', color: '#C0504D', bg: '#F6E3E1', risk: 90, icon: '⛔' },
}

export const RISK_ORDER = ['健康', '正常', '轻度', '中度', '重度']

/** AI 问答快捷提问 */
export const QUICK_QUESTIONS = [
  '玉米叶片出现黄斑怎么办？',
  '如何预防玉米大斑病？',
  '玉米锈病用什么药？',
  '玉米什么时候追肥最好？',
]

/** 首页功能入口 */
export const HOME_ENTRIES = [
  { key: 'batch', icon: '🗂️', name: '批量检测', desc: '多图一次检测', color: '#6C8450', bg: '#E3EEDB' },
  { key: 'mall', icon: '🛒', name: '农资商城', desc: '对症购药直达', color: '#9A9A45', bg: '#EFEBCF' },
  { key: 'favorites', icon: '⭐', name: '收藏方案', desc: '防治方案收藏', color: '#5B8DB8', bg: '#E7EEF6' },
  { key: 'evaluate', icon: '📊', name: '模型评估', desc: '精度指标查看', color: '#4F8F86', bg: '#DCF0EC' },
]
