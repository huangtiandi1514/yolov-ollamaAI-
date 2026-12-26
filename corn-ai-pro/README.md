# 🌽 玉米卫士 · 玉米病害智能诊断系统（AI视觉国赛版）

在仓库根目录运行 `python corn-ai-pro/start.py` 可启动两个后端。请先安装两套后端依赖，详见 [启动说明](README_START.md)。

默认检测模型为仓库中的 `new_train_dynamic_enforce/weights/best.pt`，机器人使用 `protect_backend/robot_inspection/models/best.pt`。高德服务需在 `protect_backend/.env` 中设置 `AMAP_WEB_KEY`，打包时在 `protect_frontend/manifest.json` 中填入对应平台的地图密钥。真机调试前请修改 `protect_frontend/config/index.js` 中的局域网地址。

> 全新重构的国赛参赛作品：AI 图像识别 + 大模型诊断 + 数据大屏 + 病害百科 + 语音交互 + 地图导航 + 农资商城
> 「智慧农业」薄荷绿/橄榄视觉风格，前端 uni-app (Vue3) + 后端 Flask。

## 🏆 特色功能一览（国赛亮点）

| 类别 | 功能 | 说明 |
| --- | --- | --- |
| 🖥️ 数据大屏 | 首页仪表盘 | 累计/今日检测、近 7 日趋势图、病害等级分布、病害排行 TOP |
| 🎯 AI 置信度 | 识别概率可视化 | 每种病害显示识别置信度进度条（对标 Planta 诊断） |
| 📚 病害百科 | 知识库 | 8 类玉米病害/虫害，按类目检索、症状/成因/防治/用药详情 |
| 📤 分享报告 | 生成分享图 | Canvas 绘制诊断报告卡片，可保存相册/转发 |
| 🔍 病害检测 | 单图/批量 | YOLO 检测 + AI 诊断报告，支持置信度调节 |
| 🤖 AI 问答 | 本地大模型 | Ollama 本地部署（qwen2.5:3b），带快捷提问与语音输入 |
| 🎤 语音 | 识别/合成 | Whisper 语音转文字 + edge-tts 报告朗读 |
| 🗺️ 导航 | 站点/路线 | 高德 POI + 路径规划，AI 润色导航文案 |
| 🛒 商城 | 对症购药 | 按病害分类直达京东农资 |
| 📋 记录/收藏 | 数据沉淀 | 检测记录（含等级/风险）、防治方案收藏 |

## 📁 项目结构

```
corn-ai-pro/
├── protect_backend/             # Flask 后端（Python）
│   ├── run.py                   # 统一启动：python run.py（含玉米 API 与机器人控制台）
│   ├── run_combined.py          # run.py 的兼容启动入口
│   ├── config.py
│   ├── app/
│   │   ├── api/                 # 9 组蓝图：detect/chat/speech/records/favorites/map/system/stats/knowledge
│   │   ├── services/            # 检测/Ollama/语音/高德/存储/统计/知识库
│   │   ├── errors.py / responses.py / logging_conf.py
│   │   └── utils/
│   ├── robot_inspection/        # 分层的 ESP32 巡检扩展
│   └── data/                    # 运行数据
├── protect_frontend/            # uni-app 前端（Vue3）
│   ├── pages/
│   │   ├── dashboard/           # 数据大屏（首页 Tab）
│   │   ├── index/               # 病害检测（含置信度可视化 + 分享入口）
│   │   ├── knowledge/           # 病害百科（列表 + 详情）
│   │   ├── share/               # 分享报告（Canvas 生成分享图）
│   │   ├── chat/ record/ mine/ map/ mall/ favorites/ batch/ splash/
│   ├── services/ config/ stores/ constants/ components/ styles/
├── docs/API.md                  # 接口文档
└── ESP32_ROBOT_INTEGRATION.md   # 机器人接入说明
```

## 🚀 快速开始

### 后端（默认端口 5001，避免与旧服务冲突）

```bash
cd protect_backend
pip install -r requirements.txt
python run.py
```

首次安装后端依赖时，请使用与启动后端相同的 Python 环境执行 pip。若要启用本地大模型，请启动 Ollama 并准备 `qwen2.5:3b`；地图服务可在 `protect_backend/.env` 中配置高德 Web 服务 Key。其余配置有默认值。

`python run.py` 会同时启动玉米 API 和 ESP32 巡检机器人。机器人控制台地址为 `http://电脑局域网IP:5001/robot`。`python run_combined.py` 仍可作为兼容启动入口。机器人模块需要额外依赖，安装步骤见 `ESP32_ROBOT_INTEGRATION.md`。

### 前端

用 HBuilderX 打开 `protect_frontend/`：
1. 在 `config/index.js` 中确认 `BACKEND_HOSTS` 包含电脑当前 WLAN 的 IPv4 地址（手机和电脑须处于同一局域网）；
2. 运行到浏览器 / Android 基座。

## 🎨 设计系统（智慧农业风）

- 主色橄榄绿 `#6C8450`、深橄榄 `#4C6138`、黄绿点缀 `#9A9A45`
- 页面底色 `#EFF4EB` 薄荷绿，白色圆角卡片 + 柔和阴影
- 首页为数据大屏：统计卡、趋势图、等级分布、病害排行、快捷入口
