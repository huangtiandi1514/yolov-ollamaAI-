# -*- coding: utf-8 -*-
"""服务层：AI 能力与业务逻辑的封装（单例 + 惰性加载）。"""
import logging

from config import Config

logger = logging.getLogger("corn.service")

# 服务实例（惰性初始化）
_detector = None
_llm = None
_speech = None
_amap = None
_store = None


def get_store():
    global _store
    if _store is None:
        from .store import JsonStore

        _store = {
            "records": JsonStore(Config.RECORD_FILE),
            "favorites": JsonStore(Config.FAVORITE_FILE),
            "logs": JsonStore(Config.TASK_LOG_FILE),
        }
    return _store


def get_detector():
    global _detector
    if _detector is None:
        from .detector import DetectorService

        _detector = DetectorService()
        _detector.load()
    return _detector


def get_llm():
    global _llm
    if _llm is None:
        from .llm import LLMService

        _llm = LLMService()
        _llm.check_health()
    return _llm


def get_speech():
    global _speech
    if _speech is None:
        from .speech import SpeechService

        _speech = SpeechService()
        _speech.load()
    return _speech


def get_amap():
    global _amap
    if _amap is None:
        from .amap import AmapService

        _amap = AmapService()
    return _amap


def warm_up(app=None):
    """启动时预热 AI 服务；任一失败仅记录日志，不阻塞启动。"""
    try:
        get_detector()
        logger.info("YOLO 模型加载成功")
    except Exception as exc:  # noqa: BLE001
        logger.warning("YOLO 模型加载失败（检测接口将不可用）：%s", exc)

    try:
        get_speech()
        logger.info("Whisper 语音模型加载成功")
    except Exception as exc:  # noqa: BLE001
        logger.warning("Whisper 语音模型加载失败（语音接口将不可用）：%s", exc)

    try:
        get_llm()
        if get_llm().available:
            logger.info("Ollama 大模型服务正常")
    except Exception as exc:  # noqa: BLE001
        logger.warning("Ollama 健康检查失败：%s", exc)


def get_services_status() -> dict:
    """聚合各服务状态，用于首页 / 健康检查。"""
    # 状态查询只读已初始化的服务状态。不要在健康检查期间隐式重试模型加载：
    # 可选依赖缺失时，/api/health 仍应返回健康状态，而不是跟着抛异常。
    try:
        model_path = Config.resolve_model_path()
        model_ok = _detector is not None and _detector.model is not None
    except Exception:  # noqa: BLE001
        model_path = None
        model_ok = False

    try:
        whisper_ok = _speech is not None and _speech.model is not None
    except Exception:  # noqa: BLE001
        whisper_ok = False
    try:
        ollama_ok = _llm is not None and _llm.available
    except Exception:  # noqa: BLE001
        ollama_ok = False

    return {
        "status": "running",
        "model": "ok" if model_ok else "未加载（请检查 YOLO_MODEL_PATH）",
        "model_loaded": model_ok,
        "model_path": model_path,
        "ollama": "ok" if ollama_ok else "未连接（AI 报告将降级）",
        "ollama_available": ollama_ok,
        "whisper": "ok" if whisper_ok else "未加载",
        "time": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
