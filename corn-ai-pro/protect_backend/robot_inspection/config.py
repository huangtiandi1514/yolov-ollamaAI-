"""机器人巡检模块配置；不依赖也不覆盖 corn-ai-pro 的原有配置。"""
import os
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
STATIC_DIR = PACKAGE_DIR / "static"
MODEL_PATH = Path(os.getenv("ROBOT_MODEL_PATH", str(PACKAGE_DIR / "models" / "best.pt")))
DB_PATH = Path(os.getenv("ROBOT_DB_PATH", str(PACKAGE_DIR / "data" / "robot_detection.db")))
IMAGE_DIR = Path(os.getenv("ROBOT_IMAGE_DIR", str(PACKAGE_DIR / "data" / "record_images")))
# 默认仅连接本机测试服务。设备地址由运行环境提供，不写入仓库。
TEST_STREAM_URLS = ("http://127.0.0.1:8081/stream", "http://127.0.0.1:8081/capture")
STREAM_URLS = [
    url.strip() for url in os.getenv("ESP32_STREAM_URLS", "").split(",") if url.strip()
] or list(TEST_STREAM_URLS)
DETECT_CONF = float(os.getenv("ROBOT_DETECT_CONF", "0.25"))
IMAGE_SIZE = int(os.getenv("ROBOT_IMAGE_SIZE", "640"))
OLLAMA_URL = os.getenv("ROBOT_OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("ROBOT_OLLAMA_MODEL", "qwen2.5:3b")
OLLAMA_TIMEOUT = int(os.getenv("ROBOT_OLLAMA_TIMEOUT", "60"))

CLASS_NAMES = {
    "Cercospora_Leaf_Spot_Gray_Leaf_Spot": "玉米灰斑病",
    "Common_Rust": "玉米锈病",
    "Northern_Leaf_Blight": "玉米大斑病",
    "Healthy": "健康",
}
BOX_COLORS = [
    (236, 72, 153), (59, 130, 246), (16, 185, 129),
    (245, 158, 11), (239, 68, 68), (168, 85, 247), (6, 182, 212),
]
