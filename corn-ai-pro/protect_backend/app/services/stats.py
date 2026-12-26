# -*- coding: utf-8 -*-
"""数据统计服务：为「数据大屏」首页提供聚合指标。"""
import datetime
from collections import Counter

from . import get_store

SUPPORTED_DISEASES = [
    "玉米大斑病", "玉米小斑病", "玉米锈病", "玉米茎腐病",
    "玉米纹枯病", "玉米黑粉病", "玉米蚜虫", "玉米螟",
]
LEVELS = ["健康", "正常", "轻度", "中度", "重度"]


def _record_level(record):
    """兼容旧记录：将仅包含健康类别的历史轻度记录归为健康。"""
    counts = record.get("counts") or {}
    if counts:
        disease_total = 0
        for name, count in counts.items():
            normalized = " ".join(
                str(name).replace("_", " ").replace("-", " ").lower().split()
            )
            is_healthy = normalized in {
                "healthy", "health", "normal", "健康", "正常", "无病害"
            } or normalized.startswith("healthy ")
            if not is_healthy:
                try:
                    disease_total += max(0, int(count))
                except (TypeError, ValueError):
                    continue
        if disease_total == 0:
            return "健康"
        if disease_total <= 2:
            return "轻度"
        if disease_total <= 5:
            return "中度"
        return "重度"
    return record.get("level") or "正常"


def dashboard():
    """聚合大屏数据。"""
    store = get_store()
    records = store["records"].list_records()
    favorites = store["favorites"].list_favorites()

    today = datetime.date.today()
    today_str = today.strftime("%Y-%m-%d")
    today_detects = sum(1 for r in records if str(r.get("time", "")).startswith(today_str))

    # 近 7 日检测趋势
    daily_trend = []
    for i in range(6, -1, -1):
        d = (today - datetime.timedelta(days=i)).strftime("%Y-%m-%d")
        daily_trend.append({
            "date": d[5:],  # MM-DD
            "count": sum(1 for r in records if str(r.get("time", "")).startswith(d)),
        })

    # 病害等级分布
    level_dist = {lv: sum(1 for r in records if _record_level(r) == lv) for lv in LEVELS}

    # 病害类型排行（跨记录汇总）
    counter = Counter()
    for r in records:
        for name, n in (r.get("counts") or {}).items():
            counter[name] += n
    top_diseases = [{"name": k, "count": v} for k, v in counter.most_common(8)]

    return {
        "total_detects": len(records),
        "today_detects": today_detects,
        "total_favorites": len(favorites),
        "supported_diseases": len(SUPPORTED_DISEASES),
        "daily_trend": daily_trend,
        "level_dist": level_dist,
        "top_diseases": top_diseases,
    }
