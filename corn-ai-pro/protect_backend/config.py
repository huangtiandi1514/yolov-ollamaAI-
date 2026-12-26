# -*- coding: utf-8 -*-
"""应用配置模块。

所有配置项优先读取环境变量（支持 backend/.env 文件），
未设置时使用内置默认值，保证零配置即可启动。
"""
import os

try:
    from dotenv import load_dotenv
    _dotenv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(_dotenv_path):
        load_dotenv(_dotenv_path, override=False)
except Exception:  # pragma: no cover - dotenv 为可选依赖
    pass


def _as_bool(value, default=False):
    if value is None:
        return default
    return str(value).strip().lower() in ("1", "true", "yes", "on")


class Config:
    """全局配置（单例，按需读取环境变量）。"""

    # 目录基准：backend/
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    # ---- 服务 ----
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5001"))
    DEBUG = _as_bool(os.environ.get("DEBUG"), False)
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")

    # ---- 数据 / 临时 / 日志目录 ----
    DATA_DIR = os.path.join(BASE_DIR, "data")
    TEMP_DIR = os.path.join(BASE_DIR, "temp_files")
    LOG_DIR = os.path.join(BASE_DIR, "logs")
    AUDIO_DIR = os.path.join(BASE_DIR, "static", "audio")
    for _d in (DATA_DIR, TEMP_DIR, LOG_DIR, AUDIO_DIR):
        os.makedirs(_d, exist_ok=True)

    # ---- 数据文件 ----
    RECORD_FILE = os.path.join(DATA_DIR, "detect_records.json")
    FAVORITE_FILE = os.path.join(DATA_DIR, "favorite_schemes.json")
    TASK_LOG_FILE = os.path.join(DATA_DIR, "task_logs.json")

    # ---- YOLO 模型 ----
    # 支持：1) 直接指向 .pt 文件  2) 指向目录（自动取 best.pt -> last.pt）
    _default_model = os.path.abspath(os.path.join(
        BASE_DIR, "..", "..", "new_train_dynamic_enforce", "weights"
    ))
    YOLO_MODEL_PATH = os.environ.get("YOLO_MODEL_PATH", _default_model)

    @classmethod
    def resolve_model_path(cls):
        """解析模型路径：目录时自动选择 best.pt / last.pt。"""
        model_path = cls.YOLO_MODEL_PATH
        if os.path.isdir(model_path):
            for candidate in ("best.pt", "last.pt"):
                p = os.path.join(model_path, candidate)
                if os.path.exists(p):
                    return p
            return None
        if os.path.isfile(model_path):
            return model_path
        return None

    DATA_YAML = os.environ.get("DATA_YAML", os.path.join(BASE_DIR, "data.yaml"))
    IMG_SIZE = int(os.environ.get("IMG_SIZE", "640"))
    DEVICE = os.environ.get("DEVICE", "")  # 空则自动判断

    # ---- Ollama 大模型 ----
    OLLAMA_API = os.environ.get("OLLAMA_API", "http://127.0.0.1:11434/api/chat")
    OLLAMA_TAGS_API = os.environ.get("OLLAMA_TAGS_API", "http://127.0.0.1:11434/api/tags")
    OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")
    OLLAMA_TIMEOUT = int(os.environ.get("OLLAMA_TIMEOUT", "60"))

    # ---- 高德地图 ----
    AMAP_WEB_KEY = os.environ.get("AMAP_WEB_KEY", "")
    AMAP_SEARCH_RADIUS = int(os.environ.get("AMAP_SEARCH_RADIUS", "50000"))
    AMAP_KEYWORDS = os.environ.get(
        "AMAP_KEYWORDS",
        "农资店|植保站|植物医院|农业服务站|种子化肥经营部|农药店|农技服务门市",
    )

    # ---- 业务参数 ----
    DEFAULT_CONF = 0.25
    MAX_CONF = 0.95
    MIN_CONF = 0.05
    TTS_VOICE = os.environ.get("TTS_VOICE", "zh-CN-YunyangNeural")
