# -*- coding: utf-8 -*-
"""语音接口：语音转文字、文字转语音。"""
import logging

from flask import Blueprint, request

from ..errors import ApiError
from ..responses import ok, fail
from ..services import get_speech
from ..utils.files import make_temp_path, safe_remove
from config import Config

logger = logging.getLogger("corn.api.speech")
bp = Blueprint("speech", __name__)


@bp.route("/speech-to-text", methods=["POST"])
def speech_to_text():
    if "audio" not in request.files:
        return fail("未上传音频", 400, 400)
    file = request.files["audio"]
    temp_path = make_temp_path(Config.TEMP_DIR, "audio", suffix=".mp3")
    file.save(temp_path)
    try:
        text = get_speech().transcribe(temp_path)
        return ok({"text": text})
    except ApiError as exc:
        return fail(exc.message, exc.code, exc.http_status)
    except Exception as exc:  # noqa: BLE001
        logger.exception("语音识别失败")
        return fail(f"识别失败：{exc}")
    finally:
        safe_remove(temp_path)


@bp.route("/text-to-speech", methods=["POST"])
def text_to_speech():
    data = request.get_json(silent=True) or {}
    text = data.get("text") or ""
    if not text.strip():
        return fail("文本不能为空", 400, 400)
    try:
        result = get_speech().synthesize(text)
        return ok(result)
    except ApiError as exc:
        return fail(exc.message, exc.code, exc.http_status)
    except Exception as exc:  # noqa: BLE001
        logger.exception("语音合成失败")
        return fail(f"语音合成失败：{exc}")
