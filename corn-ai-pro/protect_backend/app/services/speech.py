# -*- coding: utf-8 -*-
"""语音服务：Whisper 语音识别 + edge-tts 文字转语音。"""
import asyncio
import logging
import os
import threading
import time

from config import Config
from ..errors import ServiceError
from ..utils.text import clean_tts_text

logger = logging.getLogger("corn.service.speech")


class SpeechService:
    """封装语音识别与合成能力。"""

    def __init__(self):
        self.model = None
        self._lock = threading.Lock()

    @property
    def ready(self) -> bool:
        return self.model is not None

    def load(self):
        """惰性加载 Whisper 模型（幂等）。"""
        if self.model is not None:
            return
        with self._lock:
            if self.model is not None:
                return
            try:
                import whisper
                import torch
            except ImportError as exc:
                raise ServiceError("未安装 openai-whisper，无法使用语音识别") from exc
            logger.info("加载 Whisper 语音识别模型(base)...")
            self.model = whisper.load_model("base")
            self._device_ok = torch.cuda.is_available()
            logger.info("Whisper 模型加载完成")

    def transcribe(self, audio_path: str) -> str:
        """音频转文字（中文）。"""
        if self.model is None:
            raise ServiceError("语音识别模型未加载", code=503, http_status=503)
        try:
            result = self.model.transcribe(audio_path, language="zh", fp16=self._device_ok)
            return (result.get("text") or "").strip()
        except Exception as exc:
            logger.exception("语音识别失败")
            raise ServiceError(f"语音识别失败：{exc}") from exc

    def synthesize(self, text: str) -> dict:
        """文字转语音，返回 {url, filename}。"""
        if not text or not text.strip():
            raise ServiceError("文本不能为空", code=400, http_status=400)
        clean_text = clean_tts_text(text)
        if not clean_text:
            clean_text = "无内容"
        filename = f"tts_{int(time.time() * 1000)}.mp3"
        save_path = os.path.join(Config.AUDIO_DIR, filename)

        async def _generate():
            import edge_tts

            communicate = edge_tts.Communicate(clean_text, voice=Config.TTS_VOICE)
            await communicate.save(save_path)

        try:
            asyncio.run(_generate())
        except Exception as exc:
            logger.exception("语音合成失败")
            raise ServiceError(f"语音合成失败：{exc}") from exc
        return {"url": f"/static/audio/{filename}", "filename": filename}
