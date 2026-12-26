# -*- coding: utf-8 -*-
"""地图接口：附近站点搜索、AI 智能导航。"""
import logging
import math

from flask import Blueprint, request

from ..errors import ApiError
from ..responses import ok, fail
from ..services import get_amap, get_store

logger = logging.getLogger("corn.api.map")
bp = Blueprint("map", __name__)


def _coordinate(value, name, minimum, maximum):
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ApiError(f"{name}必须是数字", code=400, http_status=400) from exc
    if not math.isfinite(number) or not minimum <= number <= maximum:
        raise ApiError(f"{name}超出有效范围", code=400, http_status=400)
    return number


@bp.route("/nearby-hospital", methods=["GET"])
def nearby_hospital():
    try:
        lng = _coordinate(request.args.get("lng", 113.2781), "经度", -180, 180)
        lat = _coordinate(request.args.get("lat", 23.2056), "纬度", -90, 90)
        pois = get_amap().nearby_hospitals(lng, lat)
        get_store()["logs"].add_task_log("地图站点搜索", f"坐标{lng},{lat}，检索到{len(pois)}个农业点位")
        return ok({"count": len(pois), "list": pois})
    except ApiError as exc:
        return fail(exc.message, exc.code, exc.http_status)
    except Exception as exc:  # noqa: BLE001
        logger.exception("附近站点搜索失败")
        return fail(f"搜索服务异常：{exc}")


@bp.route("/poi-search", methods=["GET"])
def poi_search():
    """按关键词搜索地点坐标（用于无 GPS 环境手动定位）。"""
    keyword = (request.args.get("keyword") or "").strip()
    try:
        if not keyword:
            return fail("请输入地点关键词", 400, 400)
        lng = _coordinate(request.args.get("lng", 113.2781), "经度", -180, 180)
        lat = _coordinate(request.args.get("lat", 23.2056), "纬度", -90, 90)
        place = get_amap().search_place(keyword, lng, lat)
        return ok(place)
    except ApiError as exc:
        return fail(exc.message, exc.code, exc.http_status)
    except Exception as exc:  # noqa: BLE001
        logger.exception("地点搜索失败")
        return fail(f"地点搜索失败：{exc}")


@bp.route("/ai/navigate", methods=["POST"])
def ai_navigate():
    data = request.get_json(silent=True) or {}
    try:
        start_lng = _coordinate(data.get("start_lng", 113.2781), "起点经度", -180, 180)
        start_lat = _coordinate(data.get("start_lat", 23.2056), "起点纬度", -90, 90)
        end_name = (data.get("end_name") or "").strip()
        way = data.get("way", "driving")
        if not end_name:
            return fail("请输入目的地", 400, 400)
        route = get_amap().navigate(start_lng, start_lat, end_name, way)
        get_store()["logs"].add_task_log(
            "AI导航", f"{way} 起点→{end_name}，全程{route['distance']}"
        )
        return ok(route)
    except ApiError as exc:
        return fail(exc.message, exc.code, exc.http_status)
    except Exception as exc:  # noqa: BLE001
        logger.exception("导航规划失败")
        return fail(f"导航规划失败：{exc}")
