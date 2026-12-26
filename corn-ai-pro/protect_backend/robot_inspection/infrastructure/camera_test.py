# -*- coding: utf-8 -*-
"""
====================================================================
 ESP32-S3 无线摄像头连接测试程序
====================================================================
 功能：
   1. 自动适配 ESP32-S3 Camera Web Server 模式
   2. 依次尝试常见视频流地址，自动检测可用的视频流
   3. 显示实时画面（OpenCV 窗口）
   4. 实时输出 FPS（帧率）
   5. 输出图像分辨率
   6. 按 q 键退出，按 s 键保存当前帧到本地

 使用前：
   - 电脑连接 ESP32-S3 开启的 WiFi 热点（默认 IP: 192.168.5.1）
   - 运行：python esp32_camera_test.py
====================================================================
"""

import time
import urllib.request

import cv2
import numpy as np

# ---------------------------------------------------------------
# 常见 ESP32-S3 Camera Web Server 视频流地址（按优先级排列）
#   /stream   -> MJPEG 视频流（多帧 JPEG 推流）
#   /capture  -> 单帧 JPEG 抓拍（需要轮询读取）
# ---------------------------------------------------------------
STREAM_URLS = [
    "http://192.168.5.1:81/stream",   # 默认 MJPEG 视频流
    "http://192.168.5.1/stream",      # 备用 MJPEG 视频流
    "http://192.168.5.1/capture",     # 单帧 JPEG 抓拍模式
]

CAPTURE_POLL_DELAY = 0.10   # /capture 单帧模式的轮询间隔（秒）
STREAM_TIMEOUT     = 3      # HTTP 连接超时（秒）


def check_url_online(url, timeout=STREAM_TIMEOUT):
    """检测 URL 是否可访问（仅做连通性测试，不读取完整流）"""
    try:
        req = urllib.request.Request(url, method="GET",
                                     headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            resp.read(1)          # 读取 1 字节，确认响应体可读
            return True
    except Exception as e:
        print(f"  [连接失败] {url}  ->  {e}")
        return False


def open_stream(url):
    """
    打开视频流。
    返回 (cap, is_capture_mode)：
      - is_capture_mode=False : 使用 cv2.VideoCapture 读取 MJPEG 流
      - is_capture_mode=True  : /capture 单帧轮询模式（cap 为 None）
    """
    if url.rstrip("/").endswith("/capture"):
        return None, True

    # 追加 dummy 参数，避免 OpenCV 使用缓存数据导致画面不刷新
    cap_url = url + ("?dummy=" if "?" not in url else "&dummy=") + str(int(time.time()))
    cap = cv2.VideoCapture(cap_url, cv2.CAP_FFMPEG)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)   # 减小缓冲，降低延迟
    return cap, False


def read_frame(cap, is_capture_mode, capture_url):
    """读取一帧图像，兼容 MJPEG 流与 /capture 单帧两种模式"""
    if is_capture_mode:
        # 单帧 JPEG：每次通过 HTTP 抓取一张图片
        try:
            req = urllib.request.Request(capture_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=2) as resp:
                data = resp.read()
            img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
            return img
        except Exception:
            return None
    else:
        ok, frame = cap.read()
        return frame if ok else None


def main():
    print("=" * 60)
    print(" ESP32-S3 无线摄像头连接测试")
    print("=" * 60)

    # ---------------------------------------------------------
    # 第一步：逐个探测视频流地址，找到可用的流
    # ---------------------------------------------------------
    chosen = None
    for url in STREAM_URLS:
        print(f"\n正在测试: {url}")
        if not check_url_online(url):
            continue

        cap, capture_mode = open_stream(url)

        # 连续读取若干帧，确认确实能取到画面（而不是仅有 HTTP 响应）
        ok_count = 0
        last_frame = None
        for _ in range(8):
            frame = read_frame(cap, capture_mode, url)
            if frame is not None:
                ok_count += 1
                last_frame = frame
                if ok_count >= 3:      # 连续读到 3 帧即认为可用
                    break
            time.sleep(CAPTURE_POLL_DELAY if capture_mode else 0.05)

        if ok_count >= 3 and last_frame is not None:
            h, w = last_frame.shape[:2]
            print(f"  ✅ 视频流可用: {url}")
            print(f"     图像分辨率: {w} x {h}")
            chosen = (url, cap, capture_mode)
            break
        else:
            if cap is not None:
                cap.release()
            print(f"  ❌ 无法读取画面: {url}")

    if chosen is None:
        print("\n⚠️  所有视频流均不可用！")
        print("   请检查：")
        print("   1. 电脑是否已连接 ESP32-S3 热点（192.168.5.1）")
        print("   2. ESP32-S3 是否已烧录 Camera Web Server 固件")
        print("   3. 防火墙是否拦截了 81 端口 / 8080 端口")
        return

    url, cap, capture_mode = chosen
    print("\n开始显示实时画面（按 q 退出，按 s 保存当前帧）...\n")

    # ---------------------------------------------------------
    # 第二步：循环读取并显示实时画面，计算 FPS 与分辨率
    # ---------------------------------------------------------
    fps = 0.0
    frame_count = 0
    start_time = time.time()

    while True:
        frame = read_frame(cap, capture_mode, url)

        if frame is None:
            # 短暂等待后重试，避免 /capture 模式请求过于频繁
            time.sleep(CAPTURE_POLL_DELAY if capture_mode else 0.05)
            continue

        # ---- FPS 计算（每秒统计一次） ----
        frame_count += 1
        now = time.time()
        if now - start_time >= 1.0:
            fps = frame_count / (now - start_time)
            frame_count = 0
            start_time = now

        # ---- 在画面上叠加信息（黑底文字条） ----
        h, w = frame.shape[:2]
        cv2.rectangle(frame, (0, 0), (w, 30), (0, 0, 0), -1)          # 顶部信息条
        cv2.putText(frame, f"FPS: {fps:5.1f}",      (10, 21),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2, cv2.LINE_AA)
        cv2.putText(frame, f"RES: {w}x{h}",         (150, 21),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(frame, f"SRC: {url}",           (330, 21),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)

        cv2.imshow("ESP32-S3 Camera Test", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):      # q -> 退出
            print("用户退出。")
            break
        if key == ord("s"):      # s -> 保存当前帧
            name = f"esp32_frame_{time.strftime('%Y%m%d_%H%M%S')}.jpg"
            cv2.imwrite(name, frame)
            print(f"已保存当前帧: {name}")

    # ---- 释放资源 ----
    if cap is not None:
        cap.release()
    cv2.destroyAllWindows()
    print("\n测试结束。")


if __name__ == "__main__":
    main()