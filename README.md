# 农业信息综合服务平台

基于 **uni-app（Vue3 + JavaScript + Pinia）** 与 **Flask + SQLite** 的农业信息综合服务平台。

模型与训练记录见 [new_train_dynamic_enforce](new_train_dynamic_enforce/)，包含训练曲线、验证样例及 PT 和 ONNX 权重。网站默认使用独立的 `web_backend/models/yolo_best.pt`。演示账号和默认密钥仅供本地测试，部署前请更换。

## [玉米卫士 App](corn-ai-pro/)

移动端病害检测、AI 问答、农资地图与 ESP32 巡检模块见 [项目说明](corn-ai-pro/README.md)。两个后端可通过[统一启动器](corn-ai-pro/README_START.md)启动。

## 功能总览

- 首页：Hero 引导、搜索入口、四类数据统计卡片（资讯/用户/帖子/评论，实时来自后端）、最新农业资讯、热门帖子
- 资讯：列表分页、搜索、分类筛选（农业政策/种植技术/农业科技/玉米/水稻/小麦/蔬菜/病虫害）、下拉刷新、上拉加载、详情（来源/作者/时间/阅读量/相关文章）
- 社区：帖子列表（推荐/最新/热门/分类）、发布帖子（含多图上传）、帖子详情、评论/回复、点赞、收藏、浏览历史
- 我的：个人中心（头像/昵称/简介）、我的帖子、我的收藏、浏览历史、个人资料编辑、退出登录
- 登录 / 注册：注册后自动登录，JWT 鉴权
- 管理后台（管理员专属）：数据统计（含 CSS 图表）、用户管理（角色/状态/删除）、新闻管理（增删改查）、帖子管理、评论管理
- 文件上传：头像、图片（jpg/jpeg/png/webp，最大 10MB）
- 每日社区内容自动生成（演示/运营）：后端每天自动生成 1-10 条社区内容，帖主可能是**新用户**或已有用户；用户名采用多种形式（地名农场/合作社/种植基地/农业科技/网名等，不全是人名），头像使用 24 张自动生成的**风景类图案**（`web_backend/static/seed/avatars-scenery`），帖子配真实农业照片并附带少量评论/点赞；支持断更补齐（默认最近 7 天）与管理员手动补生成
- 农田监测（底部导航"农田监测"入口）：全球农田监测，接入 **PhenoCam Network 官方公开 API**（真实站点元数据 + 真实影像，CC BY 4.0）—— 1084 个监测站点、真实最新影像与历史影像时间线（7/30/90 天/自定义日期）、按国家·地区·作物·状态搜索筛选、地图模式（真实经纬度等距圆柱投影）、数据状态标识（🟢 数据正常 / 🟡 数据延迟 / ⚪ 暂无数据）、服务端多级缓存与故障降级；同时保留此前接入的 DMACC 摄像头条目；AI 分析区为预留（等待接入，不显示虚拟结果）
- AI 病害检测（首页横幅 + 我的菜单入口）：上传玉米叶片图片，YOLO 识别灰斑病/锈病/大斑病/健康，生成标注图、风险等级与 AI 专家诊断报告（Ollama 本地大模型），支持检测历史记录与结果收藏（"我的收藏"筛选）

## 技术栈

| 端 | 技术 |
| --- | --- |
| 前端 | uni-app（H5 + 微信小程序）、Vue 3、JavaScript、Pinia、uni.request、SCSS |
| 后端 | Python 3、Flask、Flask-SQLAlchemy、Flask-CORS、Flask-JWT-Extended、SQLite、YOLO(ultralytics) + Ollama AI 诊断 |
| 数据库 | SQLite（agriculture.db，首次启动自动建表并生成种子数据） |

## 目录结构

```
yolov-ollamaAI-/
├── web_frontend/                 # uni-app 前端
│   ├── src/
│   │   ├── pages/            # 普通页面（首页/新闻/社区/我的/登录/注册）
│   │   ├── pages-admin/      # 管理后台页面
│   │   ├── components/       # 通用组件
│   │   ├── stores/           # Pinia 状态
│   │   ├── api/              # 接口封装
│   │   ├── utils/            # 工具（后端地址配置、格式化）
│   │   ├── static/           # 静态资源（tabBar 图标、默认头像）
│   │   ├── App.vue
│   │   ├── main.js
│   │   ├── pages.json
│   │   ├── manifest.json
│   │   └── uni.scss
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── web_backend/                  # Flask 后端
│   ├── app.py                # 应用入口
│   ├── config.py
│   ├── extensions.py
│   ├── models/               # 数据模型
│   ├── routes/               # 路由蓝图
│   ├── utils/                # 响应封装/权限/分页/种子数据
│   ├── uploads/              # 上传文件目录（云同步目录下自动迁移到本地 AppData）
│   ├── static/seed/          # 种子占位图片
│   ├── requirements.txt
│   └── agriculture.db        # 首次启动自动生成
└── README.md
```

## 启动方式

### 1. 启动后端

```bash
cd web_backend
pip install -r requirements.txt
python app.py
```

- 首次启动会自动创建 `agriculture.db` 并写入种子数据：31 个用户、40 条新闻（全部使用真实玉米主题照片封面）、40 个帖子（后 20 条各带独立真实照片配图与独立作者）、54 条评论、若干点赞/收藏与浏览记录。
- AI 检测：需安装 `ultralytics`/`torch`，模型位于 `web_backend/models/yolo_best.pt`（来自你的玉米项目网页端）；AI 诊断优先调用本地 Ollama(`qwen2.5:3b`)，不可用时自动回退内置知识库。
- 所有封面 / 配图 / 头像均为真实摄影照片（来源：Pexels / Wikimedia Commons / randomuser.me 免费图库），存放在 `web_backend/static/seed/real/`。
- 数据库默认位置：若项目在 OneDrive 等云同步目录中，数据库与上传目录会自动放到本地 `%LOCALAPPDATA%\agriculture-platform\`，避免云同步导致 SQLite 写入只读；可用环境变量 `DATABASE_URL` / `UPLOAD_FOLDER` 覆盖。
- 后端地址：`http://127.0.0.1:5000`（监听 0.0.0.0，局域网手机 / 微信开发者工具可用电脑局域网 IP 访问）。

### 2. 启动前端

```bash
cd web_frontend
npm install
npm run dev:h5        # H5 开发（http://localhost:5173）
npm run build:h5      # H5 打包
npm run dev:mp-weixin # 微信小程序开发
npm run build:mp-weixin # 微信小程序打包（dist/build/mp-weixin）
```

- 微信开发者工具导入 `web_frontend/dist/build/mp-weixin` 即可运行；开发时请在详情中勾选「不校验合法域名」。
- 项目为标准 uni-app CLI 工程，也可直接用 HBuilderX 导入 `frontend` 目录运行。

### 3. 后端地址配置

前端所有请求地址集中在 `web_frontend/src/utils/config.js`：

```js
const BASE_URL = 'http://127.0.0.1:5000'   // 本机 H5 开发
// 手机 / 微信开发者工具访问电脑后端时改为局域网 IP，例如：
// const BASE_URL = 'http://192.168.1.100:5000'
```

## 部署提醒

演示用户仅供本地测试。公开部署前请关闭演示数据初始化，修改默认密码并设置独立的应用密钥和 JWT 密钥。

## 主要接口

统一返回格式：`{"code": 200, "message": "success", "data": {...}}`

- 认证：POST `/api/auth/register`、POST `/api/auth/login`
- 用户：GET/PUT `/api/user/profile`、POST `/api/user/avatar`、GET `/api/user/posts`、GET `/api/user/favorites`、GET/POST `/api/user/history`、DELETE `/api/user/history/:id`
- 资讯：GET `/api/news`、GET `/api/news/:id`、POST/PUT/DELETE `/api/news[/:id]`（管理员）
- 帖子：GET `/api/posts`、GET `/api/posts/:id`、POST/PUT/DELETE `/api/posts[/:id]`
- 评论：GET/POST `/api/posts/:id/comments`、DELETE `/api/comments/:id`
- 点赞：POST/DELETE `/api/posts/:id/like`
- 收藏：POST/DELETE `/api/posts/:id/favorite`
- 上传：POST `/api/upload/image`、POST `/api/upload/avatar`
- 统计：GET `/api/home`（公开首页聚合）、GET `/api/admin/dashboard`（管理员）
- AI 检测：POST `/api/ai/detect`（上传图片）、GET `/api/ai/records`、GET/DELETE `/api/ai/records/:id`
- 农田监测：GET `/api/cameras`（搜索/筛选/分页 + 真实统计）、GET `/api/cameras/map`（真实坐标）、GET `/api/cameras/:id`、GET `/api/cameras/:id/images`、GET `/api/cameras/:id/history?days=7|30|90`（公开只读，无需登录）
- 每日内容生成：`web_backend/utils/daily_content.py`（配置见 `config.py` 的 `DAILY_CONTENT_ENABLED` / `DAILY_MIN` / `DAILY_MAX` / `DAILY_INTERVAL_MINUTES` / `DAILY_BACKFILL_DAYS`；接口 GET/POST `/api/admin/daily-content`；状态文件位于数据目录 `daily_content_state.json`）
- PhenoCam 数据服务：`web_backend/utils/phenocam.py`（官方 API 客户端 + 内存/磁盘多级缓存 + 失败降级；作物由国家学名元数据判定，国家/地区由公开坐标离线反查并标注为推断）
- 管理：GET `/api/admin/users`、PUT/DELETE `/api/admin/users/:id`、GET `/api/admin/posts`、GET `/api/admin/comments`

## 常见问题

1. 手机 / 微信开发者工具访问不到后端：把 `utils/config.js` 的 BASE_URL 改成电脑局域网 IP，并确认防火墙放行 5000 端口。
2. H5 跨域：后端已通过 Flask-CORS 允许跨域，无需额外配置。
3. 小程序真机预览：需在小程序后台配置 request / uploadFile 合法域名，或开发工具关闭域名校验。
4. 数据库重置：删除数据库文件（默认 `%LOCALAPPDATA%\agriculture-platform\agriculture.db`，非云同步目录时为 `web_backend/agriculture.db`）后重启后端即可重新生成种子数据。
5. 真实图片：封面 / 配图 / 头像存放在 `web_backend/static/seed/real/`（corn1-10.jpg 封面、post1-20.jpg 帖子配图、avatar1-28.jpg 头像），如需更换直接替换同名文件后重启后端重新生成种子数据即可。

## 自动测试

仓库根目录提供 `e2e-test.mjs`（Playwright + 系统 Chrome），可对核心流程做端到端自测：

```bash
# 先启动后端与前端 dev:h5，然后：
node e2e-test.mjs
```
