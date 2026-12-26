# 后端接口文档

统一响应格式：`{ "code": 200, "msg": "success", "data": {...} }`
- `code = 200` 表示成功；其余为业务错误码，配合 HTTP 状态码使用。

服务地址默认：`http://<电脑局域网IP>:5001`，所有接口前缀 `/api`。运行 `protect_backend/run.py` 启动玉米病害服务；若运行组合入口，机器人接口额外使用 `/api/robot` 前缀。

## 系统

### GET /api/health
健康检查（前端启动时用于验证连通性与模型状态）。

**响应 data**
| 字段 | 类型 | 说明 |
| --- | --- | --- |
| status | string | ok |
| model | boolean | YOLO 模型是否加载 |
| ollama | boolean | Ollama 大模型是否可用 |
| time | string | 服务器时间 |

### GET /api/evaluate
运行验证集评估模型精度（耗时 1-3 分钟）。

**响应 data**
| 字段 | 类型 | 说明 |
| --- | --- | --- |
| map50 | number | mAP@0.5 |
| map50_95 | number | mAP@0.5:0.95 |

## 检测

### POST /api/detect
单图检测 + AI 诊断报告（multipart/form-data）。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| image | file | 玉米叶片图片（必填） |
| conf | number | 置信度阈值，默认 0.25，范围 0.05~0.95 |

**响应 data**
| 字段 | 类型 | 说明 |
| --- | --- | --- |
| detect_text | string | 检测结果文案 |
| counts | object | 各类病害检出数量 |
| total | number | 总检出数量 |
| level | string | 健康 / 正常 / 轻度 / 中度 / 重度 |
| risk | number | 风险指数 0-100 |
| report | string | AI 诊断报告 |

### POST /api/detect/image
返回检测标注图（JPEG 二进制），参数同上。

### POST /api/batch-detect
批量检测（multipart/form-data，字段名 `images`，可多张）。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| images | file[] | 多张图片（必填） |
| conf | number | 置信度阈值 |

**响应 data**
| 字段 | 类型 | 说明 |
| --- | --- | --- |
| summary | array | 每张图片的完整检测结果 |
| total_counts | object | 全部图片的病害汇总 |

## AI 对话

### POST /api/chat
| 参数 | 类型 | 说明 |
| --- | --- | --- |
| message | string | 用户提问（必填，≤2000 字） |
| history | array | 历史消息 [{role, content}] |

**响应 data**：`{ reply: string }`

## 语音

### POST /api/speech-to-text
音频转文字（multipart/form-data，字段名 `audio`）。

**响应 data**：`{ text: string }`

### POST /api/text-to-speech
文字转语音。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| text | string | 待合成文本（必填） |

**响应 data**：`{ url: string }`（`/static/audio/xxx.mp3`）

## 记录与收藏

### GET /api/records
检测记录列表，**响应 data** 为数组。

### GET /api/favorites
收藏方案列表。

### POST /api/favorites/add
| 参数 | 类型 | 说明 |
| --- | --- | --- |
| title | string | 标题（必填） |
| content | string | 内容（必填，≤20000 字） |

### POST /api/favorites/delete
| 参数 | 类型 | 说明 |
| --- | --- | --- |
| index | number | 要删除的收藏下标 |

## 地图

### GET /api/nearby-hospital
搜索附近农业站点。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| lng | number | 经度，默认 113.2781 |
| lat | number | 纬度，默认 23.2056 |

**响应 data**：`{ count, list: [{ name, address, longitude, latitude, distance }] }`
> 高德密钥失效时自动返回模拟数据兜底。

### POST /api/ai/navigate
AI 智能导航。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| start_lng | number | 起点经度 |
| start_lat | number | 起点纬度 |
| end_name | string | 目的地关键词（必填） |
| way | string | driving / walking / riding |

**响应 data**：`{ distance, duration, distance_num, duration_num, end_name, end_address, end_lng, end_lat, steps, route }`


## 数据大屏 / 知识库（国赛新增）

### GET /api/stats/dashboard
数据大屏聚合指标。

**响应 data**
| 字段 | 类型 | 说明 |
| --- | --- | --- |
| total_detects | number | 累计检测次数 |
| today_detects | number | 今日检测次数 |
| total_favorites | number | 收藏方案数 |
| supported_diseases | number | 支持的病害种类数 |
| daily_trend | array | 近 7 日检测趋势 [{date, count}] |
| level_dist | object | 等级分布 {健康, 正常, 轻度, 中度, 重度} |
| top_diseases | array | 病害检出排行 [{name, count}] |

### GET /api/knowledge
病害知识库列表。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| category | string | 分类过滤（叶部病害/茎部病害/穗部病害/虫害） |
| keyword | string | 关键词搜索 |

**响应 data**：`{ count, categories, list: [{ id, name, category, icon, symptoms }] }`

### GET /api/knowledge/<id>
知识条目详情（symptoms/cause/condition/prevent/drugs/tips）。
