# -*- coding: utf-8 -*-
"""系统接口：健康检查、服务状态、模型评估。"""
import logging

from flask import Blueprint

from ..responses import ok, fail
from ..errors import ApiError
from ..services import get_services_status, get_detector, get_store

logger = logging.getLogger("corn.api.system")
bp = Blueprint("system", __name__)


@bp.route("/health", methods=["GET"])
def health():
    """健康检查：前端 / 浏览器可用来验证网络连通性。"""
    status = get_services_status()
    return ok(
        {
            "status": "ok",
            "model": status["model_loaded"],
            "ollama": status["ollama_available"],
            "time": status["time"],
        }
    )


@bp.route("/evaluate", methods=["GET"])
def evaluate():
    """模型精度评估：mAP@0.5 与 mAP@0.5:0.95。"""
    try:
        metrics = get_detector().evaluate()
        get_store()["logs"].add_task_log("模型评估", f"mAP@0.5: {metrics['map50']:.4f}")
        return ok(metrics)
    except ApiError as exc:
        return fail(exc.message, exc.code, exc.http_status)
    except Exception as exc:  # noqa: BLE001
        logger.exception("模型评估接口异常")
        return fail(f"评估失败：{exc}")
