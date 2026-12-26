# -*- coding: utf-8 -*-
"""高德地图服务：附近农业站点搜索 + 路径规划（含密钥失效兜底）。"""
import logging
import math

import requests

from config import Config
from ..errors import ApiError

logger = logging.getLogger("corn.service.amap")

_POI_SEARCH_URL = "https://restapi.amap.com/v3/place/around"
_DIRECTION_URLS = {
    "driving": "https://restapi.amap.com/v3/direction/driving",
    "walking": "https://restapi.amap.com/v3/direction/walking",
    "riding": "https://restapi.amap.com/v4/direction/bicycling",
}

# 密钥失效时的模拟站点（基于当前坐标偏移）
_MOCK_SITES = [
    {"name": "区农业技术推广站", "address": "街口街道城南路5号", "lng_off": 0.02, "lat_off": 0.01},
    {"name": "绿丰农资经营部", "address": "城郊街道旺城大道128号", "lng_off": -0.03, "lat_off": 0.02},
    {"name": "植保服务中心", "address": "江埔街道从城大道266号", "lng_off": 0.01, "lat_off": -0.02},
    {"name": "金穗种子农药店", "address": "太平镇广从北路39号", "lng_off": 0.05, "lat_off": -0.04},
    {"name": "三农服务合作社", "address": "鳌头镇前进路88号", "lng_off": -0.06, "lat_off": 0.03},
]


class AmapService:
    """封装高德 Web 服务 API。"""

    # ---------- 附近站点 ----------
    def nearby_hospitals(self, lng: float = 113.2781, lat: float = 23.2056) -> list:
        params = {
            "key": Config.AMAP_WEB_KEY,
            "location": f"{lng},{lat}",
            "keywords": Config.AMAP_KEYWORDS,
            "radius": Config.AMAP_SEARCH_RADIUS,
            "output": "json",
            "offset": 20,
            "page": 1,
            "extensions": "base",
            "sort": "distance",
        }
        try:
            resp = requests.get(_POI_SEARCH_URL, params=params, timeout=10)
            data = resp.json()
        except requests.exceptions.Timeout as exc:
            raise ApiError("高德地图接口请求超时，请重试") from exc
        except requests.exceptions.ConnectionError as exc:
            raise ApiError("网络异常，无法连接高德地图服务") from exc

        if data.get("status") != "1":
            logger.warning("高德 POI 搜索失败（%s），使用模拟数据兜底", data.get("info"))
            return self._mock_pois(lng, lat)

        pois = []
        for poi in data.get("pois", []):
            loc = poi.get("location", "").split(",")
            if len(loc) != 2:
                continue
            pois.append({
                "name": poi.get("name", "未知点位"),
                "address": poi.get("address", "暂无详细地址"),
                "longitude": float(loc[0]),
                "latitude": float(loc[1]),
                "distance": int(poi.get("distance", 0)),
            })
        pois.sort(key=lambda x: x["distance"])
        return pois

    # ---------- 路径规划 ----------
    def navigate(self, start_lng, start_lat, end_name: str, way: str = "driving"):
        """规划路线，返回路线详情；终点通过 POI 关键词解析。"""
        if way not in _DIRECTION_URLS:
            way = "driving"

        # 1. 解析终点坐标
        poi_result = self._search_poi(end_name, start_lng, start_lat)
        pois = poi_result.get("pois", [])
        if not pois:
            raise ApiError("未找到该目的地，请更换关键词重试", code=404, http_status=404)
        end_loc = pois[0].get("location", "").split(",")
        if len(end_loc) != 2:
            raise ApiError("目的地坐标解析失败", code=404, http_status=404)
        end_lng, end_lat = end_loc[0], end_loc[1]
        end_address = pois[0].get("address", "")

        # 2. 路径规划
        params = {
            "key": Config.AMAP_WEB_KEY,
            "origin": f"{start_lng},{start_lat}",
            "destination": f"{end_lng},{end_lat}",
            "extensions": "base",
        }
        if way == "driving":
            params["strategy"] = 10
        try:
            resp = requests.get(_DIRECTION_URLS[way], params=params, timeout=10)
            result = resp.json()
        except requests.exceptions.Timeout as exc:
            raise ApiError("高德地图接口请求超时，请重试") from exc
        except requests.exceptions.ConnectionError as exc:
            raise ApiError("网络异常，无法连接高德地图服务") from exc

        if result.get("status") != "1":
            raise ApiError(f"路径规划失败：{result.get('info', '未知错误')}")

        route_info = result["data"]["paths"][0] if way == "riding" else result["route"]["paths"][0]
        total_distance = int(route_info["distance"])
        total_duration = int(route_info["duration"])

        raw_steps = []
        route_points = [[float(start_lng), float(start_lat)]]
        for step in route_info.get("steps", []):
            raw_steps.append({
                "instruction": step["instruction"],
                "distance": int(step.get("distance", 0)),
                "duration": int(step.get("duration", 0)),
            })
            if "polyline" in step:
                for point in step["polyline"].split(";"):
                    lng, lat = point.split(",")
                    route_points.append([float(lng), float(lat)])

        from . import get_llm

        polished_steps = get_llm().polish_navigation(raw_steps)

        return {
            "distance": f"{total_distance / 1000:.1f}公里",
            "duration": f"{total_duration // 60}分钟",
            "distance_num": total_distance,
            "duration_num": total_duration,
            "end_name": end_name,
            "end_address": end_address,
            "end_lng": end_lng,
            "end_lat": end_lat,
            "steps": polished_steps,
            "route": route_points,
        }

    # ---------- 地点搜索 ----------
    def search_place(self, keyword: str, lng: float = 113.2781, lat: float = 23.2056):
        """按关键词搜索地点，返回第一个匹配（用于手动定位）。"""
        if not keyword or not keyword.strip():
            raise ApiError("请输入要搜索的地点", code=400, http_status=400)
        try:
            data = self._search_poi(keyword.strip(), lng, lat)
        except requests.exceptions.Timeout as exc:
            raise ApiError("地图接口请求超时，请重试") from exc
        except requests.exceptions.ConnectionError as exc:
            raise ApiError("网络异常，无法连接高德地图服务") from exc
        pois = data.get("pois") or []
        if not pois:
            raise ApiError("未找到该地点，请更换关键词", code=404, http_status=404)
        first = pois[0]
        loc = first.get("location", "").split(",")
        if len(loc) != 2:
            raise ApiError("地点坐标解析失败", code=404, http_status=404)
        return {
            "name": first.get("name", keyword),
            "address": first.get("address", ""),
            "longitude": float(loc[0]),
            "latitude": float(loc[1]),
        }

    # ---------- 逆地理编码 ----------
    def regeo(self, lng: float, lat: float):
        """坐标转文字地址（用于检测记录标注位置）。失败时返回坐标字符串。"""
        try:
            resp = requests.get(
                "https://restapi.amap.com/v3/geocode/regeo",
                params={
                    "key": Config.AMAP_WEB_KEY,
                    "location": f"{lng},{lat}",
                    "extensions": "base",
                },
                timeout=8,
            )
            data = resp.json()
            if data.get("status") == "1":
                addr = (data.get("regeocode") or {}).get("formatted_address")
                if addr:
                    return addr
        except Exception:  # noqa: BLE001
            pass
        return f"经度{lng}, 纬度{lat}"

    # ---------- 内部工具 ----------
    def _search_poi(self, keywords: str, lng: float, lat: float):
        params = {
            "key": Config.AMAP_WEB_KEY,
            "location": f"{lng},{lat}",
            "keywords": keywords,
            "radius": Config.AMAP_SEARCH_RADIUS,
            "output": "json",
            "offset": 5,
            "page": 1,
            "extensions": "base",
        }
        resp = requests.get(_POI_SEARCH_URL, params=params, timeout=10)
        return resp.json()

    @staticmethod
    def _mock_pois(lng, lat):
        poi_list = []
        for site in _MOCK_SITES:
            poi_lng = lng + site["lng_off"]
            poi_lat = lat + site["lat_off"]
            rad_lat1, rad_lat2 = math.radians(lat), math.radians(poi_lat)
            a, b = rad_lat1 - rad_lat2, math.radians(lng - poi_lng)
            dis = 2 * math.asin(
                math.sqrt(
                    math.sin(a / 2) ** 2
                    + math.cos(rad_lat1) * math.cos(rad_lat2) * math.sin(b / 2) ** 2
                )
            )
            poi_list.append({
                "name": site["name"],
                "address": site["address"],
                "longitude": poi_lng,
                "latitude": poi_lat,
                "distance": int(dis * 6378137),
            })
        poi_list.sort(key=lambda x: x["distance"])
        return poi_list
