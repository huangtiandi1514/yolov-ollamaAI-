# 后端一键启动

在此目录运行：

```powershell
python start.py
```

启动器会同时管理 `backend_config.json` 中启用的后端：

- corn-ai-pro Flask：`http://127.0.0.1:5001`，健康检查 `/api/health`
- agriculture-platform Flask：`http://127.0.0.1:5000`，健康检查 `/`

corn-ai-pro 没有随项目提供虚拟环境时，默认使用运行 `start.py` 的 Python。可指定现有解释器：

```powershell
$env:CORN_PYTHON = 'D:\path\to\python.exe'
python start.py
```

web_backend 默认使用启动器的 Python，可用 WEB_PYTHON 指定独立的解释器。如果目录变动，请更新 `backend_config.json`。此启动器不会安装/升级依赖，也不会启动或关闭 Ollama。

启动前会跳过健康检查已通过的后端；若端口被占但健康检查失败，会报告冲突且不结束占用进程。服务启动失败会有限时等待并停止本次已启动进程。Ctrl+C 只停止本次启动器创建的子进程；此前已运行的服务保持运行。

日志写入本目录 `logs\startup.log` 及各服务独立日志；统一启动日志按 2 MB、5 份轮转。web_backend 当前自身启动流程会执行数据库初始化和 seed，启动器不会额外触发它，但启动 web_backend 仍会按其既有行为访问数据库。

只管理两个 Flask 后端。Ollama 是外部依赖；ESP32-S3 是设备端连接；YOLO、Whisper 是应用内模型能力，启动器不另起 AI 服务或加载模型。两套后端同时推理时会各自加载现有模型，GPU 显存可能叠加。
