import { get } from './request'

// 农田监测站点列表（搜索 / 筛选 / 分页；数据来自后端聚合 PhenoCam）
export const getCameras = (params) => get('/api/cameras', params)
// 地图模式：筛选后站点的真实坐标
export const getCameraMap = (params) => get('/api/cameras/map', params)
// 站点详情（含最新影像）
export const getCameraDetail = (id, params) => get('/api/cameras/' + encodeURIComponent(id), params)
// 站点最新影像
export const getCameraImages = (id, params) => get('/api/cameras/' + encodeURIComponent(id) + '/images', params)
// 站点历史影像（days=7/30/90 或 start/end）
export const getCameraHistory = (id, params) => get('/api/cameras/' + encodeURIComponent(id) + '/history', params)
