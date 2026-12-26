# PROJECT_AUDIT.md

审查日期：2026-10-31（Asia/Shanghai）  
审查类型：阶段一只读源码与配置审查。未启动服务、未安装依赖、未修改原有代码或数据库。

## 审查范围

- `D:\ChatGPT\玉米项目\corn-ai-pro`（移动端工程及 `protect_backend`）
- `D:\ChatGPT\玉米网站\agriculture-platform`（`web_frontend` 与 `web_backend`）

这两个目录呈现为两个独立应用工程。本报告将它们都列入候选系统；尚未发现两者之间的进程调用、HTTP 代理或共享部署配置，不能确认它们是必须同时启动的一套产品。

## 架构盘点

### A. corn-ai-pro

- 后端目录：`protect_backend/`，Flask 应用工厂位于 `app/__init__.py`。
- 主入口：`protect_backend/run.py`，调用 `create_app()`，随后通过 `register_robot_module(app)` 把机器人巡检蓝图装配进同一个 Flask 应用。
- 兼容入口：`protect_backend/run_combined.py` 导入 `run.app` 并运行同一个 Flask 应用，不是第二个独立服务。不要同时启动两个入口。
- 默认监听：`0.0.0.0:5001`，可由 `HOST` / `PORT` 覆盖；`DEBUG` 默认关闭。应用包含 `/api/health`，根路径 `/` 汇报模型、Ollama、Whisper状态。
- 普通检测、对话、语音、知识、记录、收藏、地图等均是主 Flask 进程内的蓝图/服务模块；未发现单独 Flask/FastAPI/Gradio 服务进程。
- 机器人巡检通过 `robot_inspection/api/routes.py` 注册到同一 Flask 应用；摄像头接入为 `ESP32Camera`，默认尝试 `192.168.5.1` 的无线 stream/capture 地址。不是独立摄像头后端。
- YOLO 普通检测在 `app/services/detector.py`，由 `app/services/__init__.py` 的进程内单例惰性创建，但 `create_app()` 调用 `warm_up()` 会在启动时尝试预热 YOLO 和 Whisper。YOLO 模型默认路径指向 E 盘训练目录，也可由 `YOLO_MODEL_PATH` 覆盖。
- 机器人巡检另有 `robot_inspection/infrastructure/detector.py`，独立惰性加载 `robot_inspection/models/best.pt`（文件存在）。这与主检测器是两个模型实例/加载路径；需要确认两套检测功能都要保留，再决定是否共同驻留 GPU。不可把推理类误认为独立后端。
- Ollama 客户端在 `app/services/llm.py`，默认调用本机 `127.0.0.1:11434` 并检查模型；应用只调用外部服务，不应由启动器再启动一份 Ollama。
- 持久化：普通业务使用 JSON 文件（`data/*.json`）；机器人巡检使用 SQLite `robot_inspection/data/robot_detection.db`，由 repository 运行时打开连接。未发现集中数据库初始化入口。
- 已有日志配置及轮转日志目录 `protect_backend/logs/`。
- Python 入口文件（可运行候选）：`run.py`、`run_combined.py`、`robot_inspection/infrastructure/camera_test.py`。后者是手动摄像头诊断工具，不是服务入口。
- 依赖：`protect_backend/requirements.txt` 包含 Flask、requests、opencv、numpy 等，但 torch、ultralytics、Whisper 被注释为需单独安装；`robot_inspection/requirements.txt` 声明 ultralytics、opencv、torch。未找到此目录的 `.venv`。`.env.example` 存在。

### B. agriculture-platform

- 后端目录：`web_backend/`，单体 Flask 应用入口 `app.py`，注册 auth/user/news/posts/admin/upload/home/AI/cameras/channel 等蓝图。
- 默认监听：`0.0.0.0:5000`，`app.py` 用 `use_reloader=False` 启动，debug=True。首页说明页面列出前端开发地址 5173；前端工程在同级 `web_frontend/`。
- AI 病害检测是 `/api/ai/detect` 路由中的业务流程。`utils/yolo_detect.py` 提供线程安全懒加载模块级 `_engine`，权重 `models/yolo_best.pt` 存在；模型不是独立服务。
- `utils/ai_advice.py` 调用本机 Ollama `127.0.0.1:11434`、模型 `qwen2.5:3b`；未发现启动 Ollama 的代码。
- 摄像头蓝图主要查询/展示外部站点资料和状态（`routes/cameras.py`、`utils/cameras.py`、`utils/phenocam.py`）。未发现 ESP32-S3 视频接入链路。
- 数据库为 Flask-SQLAlchemy + SQLite。目录内存在 `agriculture.db`；`app.py` 启动时调用 `db.create_all()`、迁移辅助逻辑与 seed，并启动每日内容后台线程。数据库初始化不是可随意重复运行的无副作用检查，统一启动器应只启动一次 web_backend 进程，不能另行调用初始化脚本。
- 默认数据路径在当前项目目录；若 BASE_DIR 路径含 OneDrive，则 `config.py` 将 DB 与上传文件目录改到本机 LocalAppData。
- Python 入口 `.py` 包含 `app.py` 和多个工具/种子脚本（如 `utils/gen_seed_images.py`、`utils/channel_demo.py`、`utils/seed.py`）；这些辅助脚本不等同于后端服务。未发现其他 Web 框架服务。
- 依赖清单只有 Flask、SQLAlchemy/JWT/CORS 与 Pillow 等基础包；YOLO/PyTorch/Ollama 客户端相关依赖未列于当前 requirements.txt。发现项目 `.venv\Scripts\python.exe`，该解释器报告 Python 3.13.9。仅据文件清单无法确认其全部依赖可导入。
- `app.py` 启动每日内容调度线程；避免 Flask debug reloader 双重执行，当前 `use_reloader=False` 是重要条件。

## 服务关系与可见端口

| 候选进程/组件 | 默认端口 | 启动关系 | 备注 |
|---|---:|---|---|
| corn-ai-pro Flask（含 robot inspection 蓝图） | 5001 | 一个进程，`run.py` | 不要再启 `run_combined.py` |
| agriculture-platform Flask | 5000 | 单独项目、单独进程，`web_backend/app.py` | 不依赖已证实的 corn-ai-pro HTTP 服务 |
| Ollama | 11434 | 外部依赖，两边均调用 | 只健康检查，不由启动器重复启动/关闭 |
| web_frontend 开发服务器 | 5173（首页文案所述） | 前端工程 | 本任务的一键启动范围需确认是否含前端 |
| ESP32-S3 | 设备侧地址 | corn 巡检代码连接设备 | 设备不是本机子进程；网络离线不应阻止 Web API 启动 |

以上为源码配置中的默认端口，不是本机当前占用情况。本阶段未查询操作系统端口监听状态。

## 重点冲突与风险

1. 两个 Flask 后端分别占 5001 与 5000，功能有重叠（AI 检测、诊断、Ollama 调用），但模型权重和业务 API 不同。若用户同时使用两套前端，需保留两个服务；不能擅自合并接口或模型。
2. corn-ai-pro 的主检测器和机器人检测器各自能加载 YOLO；web_backend 也有自己的 YOLO 引擎。它们不是同一进程单例，若同时启动/请求，GPU 显存占用可能叠加。主应用启动会尝试预加载普通 YOLO 和 Whisper；机器人模型在相应功能使用时加载。
3. corn 后端默认 YOLO 权重路径为 E 盘特定训练目录，当前审查目录可见的 `robot_inspection/models/best.pt` 不会自动成为主检测权重。需检查 `.env`（若存在）和真实路径，但不读取/公开任何秘密值。
4. web_backend 有现存 SQLite 数据库和启动时 `create_all` / seed / schema 处理。启动测试可能写数据库；阶段四应制定备份和恢复/回滚方案，避免在不知道数据状态时跑业务破坏性测试。
5. 两项目的依赖定义分散；web_backend 的依赖清单未体现 YOLO 栈，corn 项目把大型 AI 依赖注释/拆分。两项目虚拟环境和实际 torch/CUDA 状态尚未验证。
6. 没有证据表明摄像头应独立进程运行；corn 的 ESP32 适配已挂在主 Flask 服务中，web 项目的摄像头接口是站点数据服务。
7. 后端启动文件在 `web_backend` 和 `protect_backend` 两个并列树中。统一启动入口最稳妥位置应为 `D:\ChatGPT\玉米项目\corn-ai-pro` 的项目根，采用可配置的外部 web_backend 路径；但用户可能只想启动其中一套，尚待确认。

## 建议的统一启动架构

1. 保持两个项目原入口和 API 不动，在 `corn-ai-pro` 根新增 `start.py` 与 `backend_manager/`，通过两个独立配置项决定启动 corn Flask、web Flask、前端和可选巡检功能。机器人巡检不是单独进程。
2. corn 进程使用其项目 Python 环境；web 进程使用现有 `web_backend/.venv/Scripts/python.exe`。不要用一个虚拟环境替换另一个，也不要升级 Python。
3. 若两个后端同时启动，依赖顺序为：只读环境/权重检查 → 对两个端口做占用及已有健康检查 → 检查 Ollama → 启动启用的 Flask 服务 → 分别通过其健康端点确认。Ollama 不纳入被管理子进程。
4. 对启动器自建的子进程记录 PID 与句柄，仅关闭自己创建且仍归属本次运行的进程；绝不按端口或进程名杀进程。
5. 只读地报告 CUDA 可用性及权重路径。避免启动管理器加载模型；模型生命周期留给各应用现有惰性单例/预热机制。阶段实施前需决定 corn 应否延迟 Whisper/YOLO 预热以适配 6GB 显存。
6. 将服务状态、最近错误、启动/退出日志统一记录；健康状态以 HTTP 端点优先，端口探测只作冲突诊断。web_backend 目前未发现专用 health endpoint，需要在实施时考虑以现有无副作用根页或新增无副作用状态路由检测，不触发数据库初始化。
7. 为回滚保留新增文件清单和原始配置快照；不改数据库结构、不改模型权重、不改前端布局。

## 待确认事项（实施前）

- 统一入口是否要同时管理两个后端，还是仅管理 `corn-ai-pro`，web_backend 仅纳入报告？
- 前端是否也需要纳入一键启动？目前前端和后端分别在独立工程目录。
- corn-ai-pro 实际使用的 Python 解释器/虚拟环境和主检测权重路径是什么？目前此目录未发现 `.venv`，主检测默认路径位于 E 盘。
- 是否需要在同一启动会话启用 corn 的机器人巡检接口？当前它已随主 Flask 注册，但 ESP32 设备可能不在线。

## 本阶段范围

报告基于源码、依赖清单和目录文件进行；未访问外部网络设备、未读取数据库内容、未查询当前系统端口/运行中 Ollama，也未执行项目代码。当前工作区中较早生成的占位审查报告属于没有源码时的初步记录；本文件是基于用户随后提供的两个真实目录生成的项目级审查版本。
