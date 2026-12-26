# -*- coding: utf-8 -*-
"""农田监测摄像头数据层

- 摄像头信息集中在此配置（前端不硬编码任何摄像头数据）
- 支持未来扩展字段：streamUrl / snapshotUrl / hlsUrl / rtspUrl / apiUrl / embedUrl /
  latitude / longitude / timezone / lastUpdated / aiEnabled
- 状态检测为「尽力而为」：第三方站点超时/失败只影响状态显示，绝不抛异常影响主站
- 不抓取、不猜测任何未公开的流地址；official_web 类型仅链接官方公开页面
"""
import threading
import time
from datetime import datetime

import requests

# ---------------------------------------------------------------------------
# 状态常量
# ---------------------------------------------------------------------------
STATUS_ONLINE = 'online'      # 🟢 在线
STATUS_UNSTABLE = 'unstable'  # 🟡 暂时无法获取
STATUS_OFFLINE = 'offline'    # ⚪ 离线

_STATUS_TTL = 180          # 状态缓存秒数
_CONNECT_TIMEOUT = 4
_READ_TIMEOUT = 6
_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
       '(KHTML, like Gecko) Chrome/120.0 Safari/537.36')

_status_cache = {}         # {camera_id: {'status':..., 'httpCode':..., 'latencyMs':..., 'checkedAt': ts}}
_cache_lock = threading.Lock()

FLAG_BY_CC = {
    'US': '🇺🇸', 'CN': '🇨🇳', 'JP': '🇯🇵', 'DE': '🇩🇪', 'FR': '🇫🇷',
    'BR': '🇧🇷', 'IN': '🇮🇳', 'AU': '🇦🇺', 'CA': '🇨🇦', 'NL': '🇳🇱',
}

# ---------------------------------------------------------------------------
# 摄像头注册表（真实公开来源；不编造地点、不猜测私有流地址）
# ---------------------------------------------------------------------------
CAMERAS = [
    {
        'id': 'dmacc_iowa_corn',
        'name': 'DMACC Iowa Corn Cam',
        'country': 'United States',
        'countryCn': '美国',
        'countryCode': 'US',
        'region': 'Iowa',
        'regionCn': '爱荷华州',
        'farm': 'Dallas County Farm',
        'crop': 'Corn',
        'cropCn': '玉米',
        'sourceName': 'DMACC Farm Cam',
        'sourceType': 'official_web',
        'sourceUrl': 'https://www.dmacc.edu/farm/farmcam/index.html',
        # 官方未提供公开的机器可读流/嵌入接口，以下字段保持为空（不猜测、不伪造）
        'streamUrl': None,
        'hlsUrl': None,
        'rtspUrl': None,
        'apiUrl': None,
        'embedUrl': None,
        'snapshotUrl': None,
        'latitude': None,
        'longitude': None,
        'timezone': 'America/Chicago',
        'description': 'Public cornfield camera from DMACC Dallas County Farm',
        'descriptionCn': '美国爱荷华州达拉斯县农场的公开玉米农田摄像头，由 DMACC 农场提供。',
        'aiEnabled': False,
        'aiNote': '当前摄像头暂未开放 AI 视频接口',
    },
]


# ---------------------------------------------------------------------------
# 状态检测（带缓存、绝不抛异常）
# ---------------------------------------------------------------------------
def _probe(url):
    """探测官方页面可达性，返回 (status, http_code, latency_ms)"""
    headers = {'User-Agent': _UA, 'Accept': '*/*'}
    start = time.time()
    try:
        resp = requests.head(url, headers=headers, timeout=(_CONNECT_TIMEOUT, _READ_TIMEOUT),
                             allow_redirects=True)
        code = resp.status_code
        # 有些站点不支持 HEAD：回退到 GET（只取响应头，不下载正文）
        if code >= 400:
            resp = requests.get(url, headers=headers, timeout=(_CONNECT_TIMEOUT, _READ_TIMEOUT),
                                allow_redirects=True, stream=True)
            code = resp.status_code
            resp.close()
    except requests.exceptions.RequestException:
        return STATUS_OFFLINE, None, int((time.time() - start) * 1000)

    latency = int((time.time() - start) * 1000)
    if 200 <= code < 400:
        return STATUS_ONLINE, code, latency
    if 400 <= code < 500:
        # 可达但拒绝访问（可能限制爬虫/地域），对外显示「暂时无法获取」
        return STATUS_UNSTABLE, code, latency
    return STATUS_UNSTABLE, code, latency


def check_status(camera, force=False):
    """获取摄像头状态（带 TTL 缓存）；任何异常都退化为 unstable，不影响主站"""
    cam_id = camera['id']
    now = time.time()
    with _cache_lock:
        cached = _status_cache.get(cam_id)
        if cached and not force and (now - cached['checkedAt']) < _STATUS_TTL:
            return cached

    url = camera.get('streamUrl') or camera.get('sourceUrl')
    if not url:
        result = {'status': STATUS_OFFLINE, 'httpCode': None, 'latencyMs': None, 'checkedAt': now}
    else:
        try:
            status, code, latency = _probe(url)
        except Exception:
            status, code, latency = STATUS_UNSTABLE, None, None
        result = {
            'status': status,
            'httpCode': code,
            'latencyMs': latency,
            'checkedAt': time.time(),
        }

    with _cache_lock:
        _status_cache[cam_id] = result
    return result


def _iso(ts):
    return datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S') if ts else None


def to_public_dict(camera, include_detail=True):
    """输出给前端的结构（含实时状态；不含任何私有凭证）"""
    info = check_status(camera)
    data = {
        'id': camera['id'],
        'name': camera['name'],
        'country': camera['country'],
        'countryCn': camera.get('countryCn'),
        'countryCode': camera['countryCode'],
        'flag': FLAG_BY_CC.get(camera['countryCode'], '🌐'),
        'region': camera['region'],
        'regionCn': camera.get('regionCn'),
        'farm': camera['farm'],
        'crop': camera['crop'],
        'cropCn': camera.get('cropCn', '玉米'),
        'status': info['status'],
        'statusText': {
            STATUS_ONLINE: '在线',
            STATUS_UNSTABLE: '暂时无法获取',
            STATUS_OFFLINE: '离线',
        }.get(info['status'], '暂时无法获取'),
        'sourceName': camera.get('sourceName'),
        'sourceType': camera['sourceType'],
        'sourceUrl': camera['sourceUrl'],
        'lastUpdated': _iso(info['checkedAt']),
        'httpCode': info['httpCode'],
        'latencyMs': info['latencyMs'],
        'aiEnabled': bool(camera.get('aiEnabled')),
        'aiNote': camera.get('aiNote', '当前摄像头暂未开放 AI 视频接口'),
    }
    if include_detail:
        data.update({
            'description': camera.get('description'),
            'descriptionCn': camera.get('descriptionCn'),
            'timezone': camera.get('timezone'),
            'latitude': camera.get('latitude'),
            'longitude': camera.get('longitude'),
            'streamUrl': camera.get('streamUrl'),
            'hlsUrl': camera.get('hlsUrl'),
            'rtspUrl': camera.get('rtspUrl'),
            'apiUrl': camera.get('apiUrl'),
            'embedUrl': camera.get('embedUrl'),
            'snapshotUrl': camera.get('snapshotUrl'),
            'hasEmbed': bool(camera.get('embedUrl')),
            'hasMachineStream': bool(camera.get('streamUrl') or camera.get('hlsUrl') or camera.get('apiUrl')),
        })
    return data


def filter_options():
    """筛选项仅来源于真实存在的摄像头数据（不生成虚假地点）"""
    countries, regions, crops, statuses = [], [], [], []
    for cam in CAMERAS:
        info = _status_cache.get(cam['id'], {})
        if cam['countryCn'] and cam['countryCn'] not in countries:
            countries.append(cam['countryCn'])
        if cam['regionCn'] and cam['regionCn'] not in regions:
            regions.append(cam['regionCn'])
        if cam['cropCn'] and cam['cropCn'] not in crops:
            crops.append(cam['cropCn'])
        if info.get('status') and info['status'] not in statuses:
            statuses.append(info['status'])
    return {'countries': countries, 'regions': regions, 'crops': crops, 'statuses': statuses}


def list_cameras(country='', region='', crop='', status='', keyword='', force=False):
    """按条件筛选摄像头"""
    keyword = (keyword or '').strip().lower()
    result = []
    for cam in CAMERAS:
        data = to_public_dict(cam, include_detail=False)
        if country and country not in (data.get('countryCn'), data.get('country')):
            continue
        if region and region not in (data.get('regionCn'), data.get('region')):
            continue
        if crop and crop not in (data.get('cropCn'), data.get('crop')):
            continue
        if status and status != data.get('status'):
            continue
        if keyword:
            haystack = ' '.join(str(data.get(k) or '') for k in
                                ('name', 'country', 'region', 'farm', 'sourceName', 'description')).lower()
            if keyword not in haystack:
                continue
        result.append(data)
    return result


def get_camera(cam_id, force=False):
    for cam in CAMERAS:
        if cam['id'] == cam_id:
            return to_public_dict(cam, include_detail=True)
    return None


def online_count(force=False):
    n = 0
    for cam in CAMERAS:
        info = check_status(cam, force=force)
        if info['status'] == STATUS_ONLINE:
            n += 1
    return n
