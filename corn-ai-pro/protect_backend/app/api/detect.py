# -*- coding: utf-8 -*-
"""检测接口：单图检测、标注图、批量检测。"""
import logging
import math

from flask import Blueprint, request, send_file

from config import Config
from ..errors import ApiError
from ..responses import ok, fail
from ..services import get_detector, get_llm, get_store, get_amap
from ..utils.files import make_temp_path, safe_remove

logger = logging.getLogger("corn.api.detect")
bp = Blueprint("detect", __name__)


def _parse_confidence():
    """校验上传接口的置信度参数，避免无效输入变成 500。"""
    raw = request.form.get("conf", Config.DEFAULT_CONF)
    try:
        conf = float(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError("置信度必须是数字") from exc
    if not math.isfinite(conf) or not Config.MIN_CONF <= conf <= Config.MAX_CONF:
        raise ValueError(f"置信度范围应为 {Config.MIN_CONF} 到 {Config.MAX_CONF}")
    return conf


def _save_upload(file_storage, prefix: str) -> str:
    """保存上传文件到临时目录，返回本地路径。"""
    temp_path = make_temp_path(Config.TEMP_DIR, prefix, suffix=".jpg")
    file_storage.save(temp_path)
    return temp_path


@bp.route("/detect", methods=["POST"])
def detect():
    """单图检测 + AI 诊断报告。"""
    if "image" not in request.files:
        return fail("未上传图片", 400, 400)
    file = request.files["image"]
    try:
        conf = _parse_confidence()
    except ValueError as exc:
        return fail(str(exc), 400, 400)
    img_name = file.filename or "unknown.jpg"
    # 位置信息（可选）：前端上传时附带经纬度，后端逆地理编码为文字地址
    location = {}
    lng = (request.form.get("lng") or "").strip()
    lat = (request.form.get("lat") or "").strip()
    if lng and lat:
        try:
            flng, flat = float(lng), float(lat)
            location = {
                "lng": flng,
                "lat": flat,
                "address": get_amap().regeo(flng, flat),
            }
        except (TypeError, ValueError):
            location = {}
    temp_path = None
    try:
        temp_path = _save_upload(file, "detect")
        result = get_detector().predict(temp_path, conf)

        # 生成 AI 诊断报告（Ollama 不可用时降级提示）
        report, err = get_llm().generate_diagnosis(result["detect_text"])
        if err:
            report = f"⚠️ {err}\n\n病害检测结果已正常生成，您可以查看检测统计数据。"

        store = get_store()
        store["records"].add_record(
            img_name, result["detect_text"], report,
            level=result["level"], risk=result["risk"], counts=result["counts"],
            location=location,
        )
        store["logs"].add_task_log("单图检测", f"图片：{img_name}，病害等级：{result['level']}")

        return ok(
            {
                "detect_text": result["detect_text"],
                "counts": result["counts"],
                "confidences": result.get("confidences", {}),
                "total": result["total"],
                "level": result["level"],
                "risk": result["risk"],
                "report": report,
                "location": location,
            }
        )
    except ApiError as exc:
        return fail(exc.message, exc.code, exc.http_status)
    except Exception as exc:  # noqa: BLE001
        logger.exception("单图检测失败")
        return fail(f"检测失败：{exc}")
    finally:
        safe_remove(temp_path)


@bp.route("/detect/image", methods=["POST"])
def detect_image():
    """返回检测标注图（JPEG）。"""
    if "image" not in request.files:
        return fail("未上传图片", 400, 400)
    file = request.files["image"]
    try:
        conf = _parse_confidence()
    except ValueError as exc:
        return fail(str(exc), 400, 400)
    temp_path = None
    try:
        temp_path = _save_upload(file, "img")
        jpeg_bytes = get_detector().annotate(temp_path, conf)
        from io import BytesIO

        return send_file(
            BytesIO(jpeg_bytes),
            mimetype="image/jpeg",
            max_age=0,
        )
    except ApiError as exc:
        return fail(exc.message, exc.code, exc.http_status)
    except Exception as exc:  # noqa: BLE001
        logger.exception("标注图接口异常")
        return fail(f"生成标注图失败：{exc}")
    finally:
        safe_remove(temp_path)


@bp.route("/batch-detect", methods=["POST"])
def batch_detect():
    """批量检测：一次上传多张图片，返回逐张完整结果。"""
    files = request.files.getlist("images")
    if not files:
        return fail("未上传图片", 400, 400)
    try:
        conf = _parse_confidence()
    except ValueError as exc:
        return fail(str(exc), 400, 400)

    image_paths = []
    try:
        for file in files:
            image_paths.append(_save_upload(file, "batch"))
        summary = get_detector().batch(image_paths, conf)

        # 汇总各类病害数量
        total_counts = {}
        for item in summary:
            if item.get("success"):
                for name, count in item["counts"].items():
                    total_counts[name] = total_counts.get(name, 0) + count

        store = get_store()
        store["logs"].add_task_log("批量检测", f"共 {len(files)} 张图片")

        return ok({"summary": summary, "total_counts": total_counts})
    except ApiError as exc:
        return fail(exc.message, exc.code, exc.http_status)
    except Exception as exc:  # noqa: BLE001
        logger.exception("批量检测失败")
        return fail(f"批量检测失败：{exc}")
    finally:
        for p in image_paths:
            safe_remove(p)
