# ESP32 农业巡检机器人模块

机器人能力以独立分层模块新增在 `protect_backend/robot_inspection/`，复用 corn-ai-pro 的 Flask 服务进程，不覆盖原有 API、配置、页面或数据。原 ESP32_AI_Robot 项目保持原样。

## 分层

- `config.py`：机器人专用配置与环境变量。
- `api/routes.py`：网页、实时视频、状态、单图检测、AI 建议和巡检记录接口。
- `services/`：巡检编排与 Ollama 诊断用例。
- `infrastructure/`：ESP32 摄像头、YOLO、SQLite 存储适配器。
- `static/`：机器人巡检控制台。
- `models/best.pt`：原机器人项目的 YOLO 权重副本；巡检数据库和图片在模块自己的 `data/` 下生成。

## 启动

在 `protect_backend` 目录启动统一后端：

```bash
pip install -r requirements.txt
pip install -r robot_inspection/requirements.txt
python run.py
```

兼容入口 `python run_combined.py` 也可使用。统一后端默认使用 corn-ai-pro 的端口（5001），机器人控制台地址为 `http://127.0.0.1:5001/robot`。局域网手机/电脑访问时，将 `127.0.0.1` 替换成运行后端电脑的局域网 IPv4。

### 摄像头地址

默认只连接本机测试服务 `http://127.0.0.1:8081/stream` 和 `http://127.0.0.1:8081/capture`。没有测试服务时摄像头显示离线。客户端状态接口不返回摄像头地址。

连接实机时，在 `protect_backend` 目录打开 PowerShell，在当前窗口输入设备的完整视频流 URL。多个地址用英文逗号分隔。测试结束后按 Q 退出，再启动后端。

```powershell
$env:ESP32_STREAM_URLS = Read-Host "输入摄像头 URL"
python -m robot_inspection.infrastructure.camera_test
python run.py
```

后端也可读取未提交的 `protect_backend/.env` 文件。独立测试脚本读取系统或当前终端的环境变量。请勿把实际地址写进示例文件。

模型路径可用 `ROBOT_MODEL_PATH` 覆盖，Ollama 可用 `ROBOT_OLLAMA_URL`、`ROBOT_OLLAMA_MODEL`、`ROBOT_OLLAMA_TIMEOUT` 配置。机器人模块额外 Python 依赖独立列在 `robot_inspection/requirements.txt`，torch/CUDA 请按设备选择对应安装包。

## 机器人接口

组合服务新增 `/api/robot/status`、`/api/robot/detect`、`/api/robot/video_feed`、`/api/robot/latest`、`/api/robot/ai_advice`、`/api/robot/records`、`/api/robot/record` 和 `/api/robot/record_image/<filename>`。这些地址使用独立前缀，不与 corn-ai-pro 已有接口冲突。
