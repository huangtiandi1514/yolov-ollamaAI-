# -*- coding: utf-8 -*-
"""文本处理工具：TTS 清洗、数值安全转换等。"""
import re

_EMOJI_PATTERN = re.compile(
    "["
    "\U0001F600-\U0001F64F"
    "\U0001F300-\U0001F5FF"
    "\U0001F680-\U0001F6FF"
    "\U0001F1E0-\U0001F1FF"
    "\U00002500-\U00002BEF"
    "\U00002702-\U000027B0"
    "\U0001f926-\U0001f937"
    "\U00010000-\U0010ffff"
    "\u2640-\u2642"
    "\u2600-\u2B55"
    "\u200d"
    "\ufe0f"
    "\u3030"
    "]+",
    flags=re.UNICODE,
)


def clean_tts_text(text: str) -> str:
    """将 Markdown / 富文本清洗为适合语音合成的纯文本。"""
    if not text:
        return ""
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*{1,3}", "", text)
    text = re.sub(r"^\s*[-*+]\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+\.\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"`{1,3}", "", text)
    text = re.sub(r"^-{3,}$", "", text, flags=re.MULTILINE)
    text = _EMOJI_PATTERN.sub("", text)
    text = re.sub(r"\n+", "，", text)
    text = re.sub(r"，{2,}", "。", text)
    text = re.sub(r" +", " ", text)
    return text.strip()


def safe_float(value, default=0.25, minimum=0.05, maximum=0.95) -> float:
    """安全解析置信度等浮点参数，越界自动收敛。"""
    try:
        val = float(value)
    except (TypeError, ValueError):
        return default
    return max(minimum, min(maximum, val))
