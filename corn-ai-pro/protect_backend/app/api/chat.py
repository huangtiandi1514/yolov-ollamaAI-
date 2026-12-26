# -*- coding: utf-8 -*-
"""AI 对话接口。"""
import logging

from flask import Blueprint, request

from ..errors import ApiError
from ..responses import ok, fail
from ..services import get_llm, get_store

logger = logging.getLogger("corn.api.chat")
bp = Blueprint("chat", __name__)


@bp.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_input = (data.get("message") or "").strip()
    history = data.get("history") or []

    if not user_input:
        return fail("输入不能为空", 400, 400)
    if len(user_input) > 2000:
        return fail("输入内容过长，请控制在 2000 字以内", 400, 400)

    try:
        reply, err = get_llm().qa(user_input, history)
        if err:
            return fail(err, 503, 503)
        get_store()["logs"].add_task_log("AI 对话", f"用户提问：{user_input[:50]}")
        return ok({"reply": reply})
    except ApiError as exc:
        return fail(exc.message, exc.code, exc.http_status)
    except Exception as exc:  # noqa: BLE001
        logger.exception("AI 对话失败")
        return fail(f"请求失败：{exc}")
