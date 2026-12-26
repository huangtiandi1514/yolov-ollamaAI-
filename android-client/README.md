# Android 客户端 7.0.0 公开测试版

此目录仅包含脱敏后的安装包分卷，原版 APK 未上传。请先将三个分卷下载到同一目录。

## 合并与校验

在分卷所在目录打开 Windows PowerShell，运行以下命令。已有同名 APK 时请先移走旧文件。

```powershell
if (Test-Path .\CornClient.apk) { throw "CornClient.apk already exists" }
cmd.exe /c "copy /b CornClient.apk.001+CornClient.apk.002+CornClient.apk.003 CornClient.apk"
if ($LASTEXITCODE -ne 0) { throw "Merge failed" }
if ((Get-FileHash .\CornClient.apk -Algorithm SHA256).Hash -ne '8b75e611bd5a6fcf5991c5238d41bffe6651610eb7bb819bbd026807a415b7a5') { throw "Checksum mismatch" }
```

Linux 或 macOS 可执行 `cat CornClient.apk.001 CornClient.apk.002 CornClient.apk.003 > CornClient.apk`，然后核对 SHA-256。

## 使用限制

- 这是重新签名的测试包，使用独立包名。已完成静态检查，未经安卓真机验证。原版签名相关的 SDK 功能可能不可用。
- 移除了地图密钥、原应用标识、广告标识、原局域网地址、开屏视频、音乐及自定义启动图。地图服务需自行配置并重新构建。
- 后端地址为 `http://127.0.0.1:5001`。使用 USB 调试时，先在电脑启动后端，再执行 `adb reverse tcp:5001 tcp:5001`。断开后可执行 `adb reverse --remove tcp:5001`。
