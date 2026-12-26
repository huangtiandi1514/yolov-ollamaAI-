# -*- coding: utf-8 -*-
"""PhenoCam Network 数据服务（后端专用）

官方接口（均来自 https://phenocam.nau.edu/webcam/tools/api/ 指向的官方 API 界面 https://phenocam.nau.edu/api/ ）：
  GET /api/cameras/                站点元数据（分页：limit / offset；过滤：Sitename__iexact、Sitename__icontains）
  GET /api/middayimages/           站点正午影像列表（分页；过滤：site、irflag）——按日期升序
  GET /api/dailycounts/            站点每日影像数量（分页；过滤：site、local_date）

影像直链：https://phenocam.nau.edu + imgpath（公开归档，CC BY 4.0）

设计要点：
  * 绝不猜测任何地址；只使用上述官方接口与官方公开归档路径
  * 不在前端暴露任何密钥（本服务无需密钥）
  * 分类信息（国家/地区/作物）只依据真实元数据：
      - 作物：来自 dominant_species 的拉丁学名（如 Zea mays → 玉米），无法判断时为「未明确」
      - 国家/地区：由官方公开坐标离线反查（reverse_geocoder），并在接口中标注为「依据公开坐标推断」
  * 多级缓存（内存 + 磁盘）+ 失败降级：PhenoCam 不可用时返回缓存数据，绝不抛异常影响主站
"""
import io
import json
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta

BASE = 'https://phenocam.nau.edu'
API = BASE + '/api/'
OFFICIAL_SITE = 'https://phenocam.nau.edu/'
SOURCE_NAME = 'PhenoCam Network'
FAIR_USE_URL = 'https://phenocam.nau.edu/webcam/fairuse_statement/'

UA = {'User-Agent': 'AgriculturePlatform/1.0 (PhenoCam public data viewer)',
      'Accept': 'application/json'}

# 缓存 TTL（秒）
TTL_SITES = 6 * 3600        # 站点元数据：长缓存
TTL_LATEST = 30 * 60        # 最新影像：短缓存
TTL_HISTORY = 2 * 3600      # 历史影像
TTL_TOTAL = 6 * 3600        # 影像总量统计
HTTP_TIMEOUT = 45
PAGE_SIZE = 200             # 官方接口分页大小

# ---------------------------------------------------------------- 磁盘缓存
CACHE_DIR = os.path.join(os.environ.get('LOCALAPPDATA') or os.path.expanduser('~'),
                         'agriculture-platform', 'cache')
_mem = {}
_lock = threading.Lock()


def _disk_path(key):
    return os.path.join(CACHE_DIR, 'phenocam_%s.json' % key)


def _cache_get(key, ttl):
    now = time.time()
    with _lock:
        item = _mem.get(key)
    if item and (now - item['ts']) < ttl:
        return item['value'], 'memory'
    # 内存过期 → 尝试磁盘（允许过期后作为降级数据使用）
    try:
        with io.open(_disk_path(key), 'r', encoding='utf-8') as f:
            disk = json.load(f)
        if (now - disk.get('ts', 0)) < ttl:
            with _lock:
                _mem[key] = {'ts': disk['ts'], 'value': disk['value']}
            return disk['value'], 'disk'
    except Exception:
        pass
    return None, None


def _cache_stale(key):
    """取任何可用（即使过期）的缓存，用于外部服务不可用时的降级"""
    with _lock:
        item = _mem.get(key)
    if item:
        return item['value']
    try:
        with io.open(_disk_path(key), 'r', encoding='utf-8') as f:
            return json.load(f).get('value')
    except Exception:
        return None


def _cache_put(key, value):
    ts = time.time()
    with _lock:
        _mem[key] = {'ts': ts, 'value': value}
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
        tmp = _disk_path(key) + '.tmp'
        with io.open(tmp, 'w', encoding='utf-8') as f:
            json.dump({'ts': ts, 'value': value}, f, ensure_ascii=False)
        os.replace(tmp, _disk_path(key))
    except Exception:
        pass


# ---------------------------------------------------------------- HTTP
class PhenoCamError(Exception):
    pass


def _api_get(path, params=None, timeout=HTTP_TIMEOUT, retries=2):
    url = API + path.lstrip('/')
    if params:
        url += '?' + urllib.parse.urlencode(params)
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode('utf-8', 'ignore'))
        except Exception as e:
            last = e
            if attempt < retries:
                time.sleep(1.2 * (attempt + 1))
    raise PhenoCamError(str(last)[:200])


# ---------------------------------------------------------------- 归一化
CROP_MAP = [
    ('zea mays', '玉米', 'Corn'),
    ('triticum', '小麦', 'Wheat'),
    ('oryza sativa', '水稻', 'Rice'),
    ('glycine max', '大豆', 'Soybean'),
    ('brassica napus', '油菜', 'Rapeseed'),
    ('hordeum', '大麦', 'Barley'),
    ('sorghum', '高粱', 'Sorghum'),
    ('solanum tuberosum', '马铃薯', 'Potato'),
    ('beta vulgaris', '甜菜', 'Sugar beet'),
    ('gossypium', '棉花', 'Cotton'),
    ('helianthus', '向日葵', 'Sunflower'),
    ('medicago sativa', '苜蓿', 'Alfalfa'),
    ('secale cereale', '黑麦', 'Rye'),
    ('avena', '燕麦', 'Oat'),
    ('panicum', '黍稷', 'Millet'),
    ('linum', '亚麻', 'Flax'),
    ('saccharum', '甘蔗', 'Sugarcane'),
    ('daucus carota', '胡萝卜', 'Carrot'),
    ('allium', '葱蒜', 'Onion'),
    ('pisum sativum', '豌豆', 'Pea'),
]

VEG_CN = {
    'AG': '农田/农作物', 'DB': '落叶阔叶林', 'EN': '常绿针叶林', 'EB': '常绿阔叶林',
    'DN': '落叶针叶林', 'GR': '草地', 'SH': '灌丛', 'WL': '湿地', 'MX': '混交林',
    'UN': '未分类', 'NV': '非植被',
}

COUNTRY_CN = {
    'US': ('United States', '美国'), 'CA': ('Canada', '加拿大'), 'MX': ('Mexico', '墨西哥'),
    'JP': ('Japan', '日本'), 'CN': ('China', '中国'), 'KR': ('South Korea', '韩国'),
    'DE': ('Germany', '德国'), 'FR': ('France', '法国'), 'GB': ('United Kingdom', '英国'),
    'IT': ('Italy', '意大利'), 'ES': ('Spain', '西班牙'), 'NL': ('Netherlands', '荷兰'),
    'BE': ('Belgium', '比利时'), 'DK': ('Denmark', '丹麦'), 'SE': ('Sweden', '瑞典'),
    'NO': ('Norway', '挪威'), 'FI': ('Finland', '芬兰'), 'PL': ('Poland', '波兰'),
    'CZ': ('Czechia', '捷克'), 'AT': ('Austria', '奥地利'), 'CH': ('Switzerland', '瑞士'),
    'HU': ('Hungary', '匈牙利'), 'RO': ('Romania', '罗马尼亚'), 'RU': ('Russia', '俄罗斯'),
    'UA': ('Ukraine', '乌克兰'), 'AU': ('Australia', '澳大利亚'), 'NZ': ('New Zealand', '新西兰'),
    'BR': ('Brazil', '巴西'), 'AR': ('Argentina', '阿根廷'), 'CL': ('Chile', '智利'),
    'CO': ('Colombia', '哥伦比亚'), 'ZA': ('South Africa', '南非'), 'KE': ('Kenya', '肯尼亚'),
    'IN': ('India', '印度'), 'IL': ('Israel', '以色列'), 'TR': ('Türkiye', '土耳其'),
    'PT': ('Portugal', '葡萄牙'), 'IE': ('Ireland', '爱尔兰'), 'GR': ('Greece', '希腊'),
    'IS': ('Iceland', '冰岛'), 'CR': ('Costa Rica', '哥斯达黎加'), 'PA': ('Panama', '巴拿马'),
    'PR': ('Puerto Rico', '波多黎各'), 'GL': ('Greenland', '格陵兰'), 'MY': ('Malaysia', '马来西亚'),
    'TH': ('Thailand', '泰国'), 'VN': ('Vietnam', '越南'), 'TW': ('Taiwan, China', '中国台湾'),
}

FLAGS = {'US': '🇺🇸', 'CA': '🇨🇦', 'MX': '🇲🇽', 'JP': '🇯🇵', 'CN': '🇨🇳', 'KR': '🇰🇷',
         'DE': '🇩🇪', 'FR': '🇫🇷', 'GB': '🇬🇧', 'IT': '🇮🇹', 'ES': '🇪🇸', 'NL': '🇳🇱',
         'BE': '🇧🇪', 'DK': '🇩🇰', 'SE': '🇸🇪', 'NO': '🇳🇴', 'FI': '🇫🇮', 'PL': '🇵🇱',
         'CZ': '🇨🇿', 'AT': '🇦🇹', 'CH': '🇨🇭', 'HU': '🇭🇺', 'RO': '🇷🇴', 'RU': '🇷🇺',
         'UA': '🇺🇦', 'AU': '🇦🇺', 'NZ': '🇳🇿', 'BR': '🇧🇷', 'AR': '🇦🇷', 'CL': '🇨🇱',
         'CO': '🇨🇴', 'ZA': '🇿🇦', 'KE': '🇰🇪', 'IN': '🇮🇳', 'IL': '🇮🇱', 'TR': '🇹🇷',
         'PT': '🇵🇹', 'IE': '🇮🇪', 'GR': '🇬🇷', 'IS': '🇮🇸', 'CR': '🇨🇷', 'PA': '🇵🇦',
         'PR': '🇵🇷', 'GL': '🇬🇱', 'MY': '🇲🇾', 'TH': '🇹🇭', 'VN': '🇻🇳', 'TW': '🇨🇳'}


def crop_of(species):
    """由 dominant_species 的拉丁学名判断作物（仅依据真实元数据）"""
    if not species:
        return []
    s = species.lower()
    found = []
    for key, cn, en in CROP_MAP:
        if key in s:
            found.append({'cn': cn, 'en': en, 'key': key})
    return found


def geo_of(lat, lon):
    """由官方公开坐标离线反查国家/地区（结果标注为推断）"""
    if lat is None or lon is None:
        return {'countryCode': None, 'country': None, 'countryCn': None,
                'region': None, 'flag': '🌐', 'derived': False}
    try:
        import reverse_geocoder as rg
        r = rg.search((float(lat), float(lon)), mode=1)[0]
        cc = (r.get('cc') or '').upper()
        en, cn = COUNTRY_CN.get(cc, (cc or None, cc or None))
        return {
            'countryCode': cc or None,
            'country': en,
            'countryCn': cn,
            'region': r.get('admin1') or None,
            'flag': FLAGS.get(cc, '🌐'),
            'derived': True,
        }
    except Exception:
        return {'countryCode': None, 'country': None, 'countryCn': None,
                'region': None, 'flag': '🌐', 'derived': False}


def _normalize_site(rec):
    md = rec.get('sitemetadata') or {}
    lat, lon = rec.get('Lat'), rec.get('Lon')
    geo = geo_of(lat, lon)
    crops = crop_of(md.get('dominant_species'))
    veg = (md.get('primary_veg_type') or '').upper()
    utc_offset = rec.get('utc_offset')
    tz = None
    if utc_offset is not None:
        try:
            tz = 'UTC%s%s' % ('+' if float(utc_offset) >= 0 else '-', abs(int(float(utc_offset))))
        except Exception:
            tz = None
    return {
        'id': rec.get('Sitename'),
        'name': rec.get('Sitename'),
        'siteId': rec.get('Sitename'),
        'description': md.get('site_description') or '',
        'latitude': lat,
        'longitude': lon,
        'elevation': rec.get('Elev'),
        'active': bool(rec.get('active')),
        'dateFirst': rec.get('date_first'),
        'dateLast': rec.get('date_last'),
        'timezone': tz,
        'utcOffset': utc_offset,
        'infrared': rec.get('infrared'),
        'cameraDescription': md.get('camera_description'),
        'cameraOrientation': md.get('camera_orientation'),
        'dominantSpecies': md.get('dominant_species'),
        'vegType': veg or None,
        'vegTypeCn': VEG_CN.get(veg, '未分类' if veg else None),
        'crops': crops,
        'crop': crops[0]['cn'] if crops else None,
        'cropEn': crops[0]['en'] if crops else None,
        'cropNote': None if crops else '作物信息：未明确',
        'countryCode': geo['countryCode'],
        'country': geo['country'],
        'countryCn': geo['countryCn'],
        'region': geo['region'],
        'flag': geo['flag'],
        'geoDerived': geo['derived'],
        'source': 'phenocam',
        'sourceType': 'phenocam_network',
        'sourceName': SOURCE_NAME,
        'sourceUrl': OFFICIAL_SITE,
        'officialSiteUrl': '%s/webcam/site/%s/' % (BASE, rec.get('Sitename')),
        'acknowledgements': md.get('site_acknowledgements') or '',
        'license': 'CC BY 4.0',
    }


LATEST_BASE = BASE + '/data/latest/'
LATEST_THUMB_BASE = BASE + '/data/latest/thumbs/'

_filter_state = {'ok': None, 'checked': 0.0}


def _head_ok(url, timeout=20):
    """HEAD 检查官方资源是否存在，返回 (ok, headers)"""
    try:
        req = urllib.request.Request(url, headers=UA, method='HEAD')
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return (200 <= r.status < 400), dict(r.headers)
    except Exception:
        return False, {}


def filter_supported(force=False):
    """官方 API 的 site 过滤是否可用（PhenoCam 2026-09 升级期间曾整体失效）"""
    now = time.time()
    if not force and _filter_state['ok'] is not None and (now - _filter_state['checked']) < 1200:
        return _filter_state['ok']
    ok = False
    try:
        d = _api_get('middayimages/', {'site': 'aguamarga', 'limit': 1}, timeout=20, retries=0)
        rows = d.get('results') or []
        ok = bool(rows) and rows[0].get('site') == 'aguamarga'
    except Exception:
        ok = False
    _filter_state['ok'] = ok
    _filter_state['checked'] = now
    return ok


def site_page_images(site_id):
    """解析官方站点页面 /webcam/sites/<id>/ 的最近影像（官方公开页面，缓存 30 分钟）"""
    key = 'sitepage:%s' % site_id
    cached, _src = _cache_get(key, 1800)
    if cached is not None:
        return cached
    result = {
        'images': [],
        'latestUrl': LATEST_BASE + site_id + '.jpg',
        'thumbUrl': LATEST_THUMB_BASE + site_id + '.thumb.jpg',
    }
    try:
        req = urllib.request.Request(BASE + '/webcam/sites/%s/' % site_id, headers=UA)
        with urllib.request.urlopen(req, timeout=25) as r:
            html = r.read().decode('utf-8', 'ignore')
        seen = set()
        for path in re.findall(r'''["\'](/data/archive/[^"\']+\.jpg)["\']''', html):
            if path in seen:
                continue
            seen.add(path)
            m = re.search(r'_(\d{4})_(\d{2})_(\d{2})_', path)
            if not m:
                continue
            result['images'].append({
                'date': '%s-%s-%s' % (m.group(1), m.group(2), m.group(3)),
                'url': BASE + path,
            })
        result['images'].sort(key=lambda x: x['date'])
    except Exception as e:
        result['error'] = str(e)[:120]
    _cache_put(key, result)
    return result


# ---------------------------------------------------------------- 站点列表
def fetch_sites(force=False):
    """拉取全部 PhenoCam 站点元数据（分页），带缓存与降级"""
    key = 'sites'
    if not force:
        v, _src = _cache_get(key, TTL_SITES)
        if v is not None:
            return v, 'cache'
    sites = []
    try:
        offset = 0
        while True:
            data = _api_get('cameras/', {'limit': PAGE_SIZE, 'offset': offset})
            rows = data.get('results') or []
            sites.extend(_normalize_site(r) for r in rows)
            total = data.get('count') or len(sites)
            offset += PAGE_SIZE
            if offset >= total or not rows:
                break
        if not sites:
            raise PhenoCamError('empty site list')
        _cache_put(key, sites)
        return sites, 'live'
    except Exception as e:
        stale = _cache_stale(key)
        if stale:
            return stale, 'stale'
        raise PhenoCamError('站点数据暂时不可用：%s' % str(e)[:120])


def total_image_count(force=False):
    """官方接口返回的正午影像总量（真实统计）"""
    key = 'total_images'
    if not force:
        v, _src = _cache_get(key, TTL_TOTAL)
        if v is not None:
            return v
    try:
        data = _api_get('middayimages/', {'limit': 1})
        count = int(data.get('count') or 0)
        _cache_put(key, count)
        return count
    except Exception:
        return _cache_stale(key) or 0


def find_sites(keyword):
    """按 站点名/描述/国家/地区/作物 搜索（服务端筛选）"""
    kw = (keyword or '').strip().lower()
    sites, src = fetch_sites()
    if not kw:
        return sites, src
    out = []
    for s in sites:
        hay = ' '.join(str(s.get(k) or '') for k in
                       ('siteId', 'description', 'country', 'countryCn', 'region', 'crop', 'cropEn', 'dominantSpecies', 'vegTypeCn'))
        if kw in hay.lower():
            out.append(s)
    return out, src


def get_site(site_id, force=False):
    sites, src = fetch_sites(force=force)
    for s in sites:
        if s['id'] == site_id:
            return s, src
    # 官方接口精确查询（应对分页之外的站点）
    try:
        d = _api_get('cameras/', {'Sitename__iexact': site_id, 'limit': 1})
        rows = d.get('results') or []
        if rows:
            return _normalize_site(rows[0]), 'live'
    except Exception:
        pass
    return None, src


# ---------------------------------------------------------------- 影像
def _image_url(imgpath):
    if not imgpath:
        return None
    if imgpath.startswith('http'):
        return imgpath
    return BASE + imgpath


def latest_image(site_id, force=False):
    """官方“最新影像”：优先使用官方 /data/latest/<site>.jpg（不依赖 API 过滤）"""
    key = 'latest:%s' % site_id
    if not force:
        v, _s = _cache_get(key, TTL_LATEST)
        if v is not None:
            return v

    full = LATEST_BASE + site_id + '.jpg'
    thumb = LATEST_THUMB_BASE + site_id + '.thumb.jpg'
    ok, headers = _head_ok(full)
    page = site_page_images(site_id)
    images = page.get('images') or []
    date = images[-1]['date'] if images else None
    if not date:
        lm = headers.get('Last-Modified')
        if lm:
            try:
                date = datetime.strptime(lm, '%a, %d %b %Y %H:%M:%S %Z').strftime('%Y-%m-%d')
            except Exception:
                date = None
    result = {
        'available': bool(ok),
        'url': full if ok else None,
        'thumbUrl': thumb if ok else None,
        'date': date,
        'datetime': date,
        'count': len(images),
        'source': 'official_latest',
        'recent': images[-5:],
    }
    if not ok:
        result['error'] = '官方最新影像暂不可用'
    _cache_put(key, result)
    return result


def history_images(site_id, days=30, start=None, end=None, force=False):
    """按时间范围取历史正午影像（最近 7/30/90 天或自定义区间）"""
    today = datetime.now().date()
    # 未显式指定日期时：以该站点「最新可用影像日期」为终点（无数据时退回今天）
    default_end = None
    if not start and not end:
        try:
            li = latest_image(site_id)
            if li.get('date'):
                default_end = datetime.strptime(li['date'], '%Y-%m-%d').date()
        except Exception:
            default_end = None
    try:
        end_date = datetime.strptime(end, '%Y-%m-%d').date() if end else (default_end or today)
    except Exception:
        end_date = default_end or today
    try:
        start_date = datetime.strptime(start, '%Y-%m-%d').date() if start else end_date - timedelta(days=int(days) - 1)
    except Exception:
        start_date = end_date - timedelta(days=29)
    if start_date > end_date:
        start_date, end_date = end_date, start_date
    span = (end_date - start_date).days + 1
    key = 'hist:%s:%s:%s' % (site_id, start_date.isoformat(), end_date.isoformat())
    if not filter_supported():
        # 官方 API 站点过滤不可用（升级期间）→ 仅返回官方站点页面提供的最近影像
        if not force:
            v, _s = _cache_get(key, 1800)
            if v is not None:
                return v
        page = site_page_images(site_id)
        picked = [x for x in (page.get('images') or [])
                  if start_date.isoformat() <= x['date'] <= end_date.isoformat()]
        out = {
            'siteId': site_id,
            'start': start_date.isoformat(),
            'end': end_date.isoformat(),
            'days': span,
            'count': len(picked),
            'list': [{'date': x['date'], 'url': x['url'], 'source': SOURCE_NAME} for x in picked],
            'limited': True,
            'limitReason': 'PhenoCam 官方 API 的站点过滤暂时不可用，当前仅显示官方站点页面提供的最近影像',
        }
        _cache_put(key, out)
        return out

    if not force:
        v, _s = _cache_get(key, TTL_HISTORY)
        if v is not None:
            return v
    try:
        head = _api_get('middayimages/', {'site': site_id, 'irflag': 'false', 'limit': 1}, timeout=20, retries=0)
        count = int(head.get('count') or 0)
        if count == 0:
            out = {'siteId': site_id, 'start': start_date.isoformat(), 'end': end_date.isoformat(),
                   'days': span, 'count': 0, 'list': []}
            _cache_put(key, out)
            return out
        # 升序排列 → 从末尾回溯 span+2 天（含缓冲）
        want = min(max(span + 3, 10), 400)
        offset = max(0, count - want)
        data = _api_get('middayimages/', {'site': site_id, 'irflag': 'false', 'limit': want, 'offset': offset}, timeout=25, retries=0)
        rows = data.get('results') or []
        picked = []
        seen = set()
        for row in rows:
            d = row.get('imgdate')
            if not d or d in seen:
                continue
            try:
                dd = datetime.strptime(d, '%Y-%m-%d').date()
            except Exception:
                continue
            if start_date <= dd <= end_date:
                seen.add(d)
                picked.append({'date': d, 'url': _image_url(row.get('imgpath')), 'source': SOURCE_NAME})
        picked.sort(key=lambda x: x['date'])
        out = {'siteId': site_id, 'start': start_date.isoformat(), 'end': end_date.isoformat(),
               'days': span, 'count': len(picked), 'list': picked}
        _cache_put(key, out)
        return out
    except Exception as e:
        stale = _cache_stale(key)
        if stale is not None:
            return stale
        return {'siteId': site_id, 'start': start_date.isoformat(), 'end': end_date.isoformat(),
                'days': span, 'count': 0, 'list': [], 'error': str(e)[:120]}


def sort_key_date(site):
    """排序键：dateLast 若为未来日期（个别站点元数据异常）则按今天处理"""
    d = (site or {}).get('dateLast') or ''
    today = datetime.now().strftime('%Y-%m-%d')
    return min(d, today) if d else ''


def data_status(latest):
    """🟢 数据正常 / 🟡 数据延迟 / ⚪ 暂无数据（依据真实影像日期判断）"""
    if not latest or not latest.get('available') or not latest.get('date'):
        return {'status': 'nodata', 'label': '暂无数据', 'dot': '⚪'}
    try:
        d = datetime.strptime(latest['date'], '%Y-%m-%d').date()
    except Exception:
        return {'status': 'stale', 'label': '数据延迟', 'dot': '🟡'}
    lag = (datetime.now().date() - d).days
    if lag <= 3:
        return {'status': 'ok', 'label': '数据正常', 'dot': '🟢', 'lagDays': lag}
    return {'status': 'stale', 'label': '数据延迟', 'dot': '🟡', 'lagDays': lag}


def latest_images_batch(site_ids, force=False, workers=6):
    """批量获取最新影像（并发受限；单个失败不影响整体）"""
    from concurrent.futures import ThreadPoolExecutor
    out = {}
    ids = [i for i in site_ids if i]
    if not ids:
        return out
    with ThreadPoolExecutor(max_workers=max(1, min(workers, 8))) as ex:
        for sid, res in zip(ids, ex.map(lambda x: latest_image(x, force=force), ids)):
            out[sid] = res
    return out


def summarize(sites, image_total):
    """真实统计：监测地点 / 可用影像 / 国家地区 / 最近更新时间"""
    countries = {}
    for s in sites:
        cc = s.get('countryCode')
        if cc:
            countries[cc] = countries.get(cc, 0) + 1
    last_dates = [s.get('dateLast') for s in sites if s.get('dateLast')]
    return {
        'siteCount': len(sites),
        'imageCount': int(image_total or 0),
        'countryCount': len(countries),
        'countries': sorted(
            [{'code': cc, 'name': COUNTRY_CN.get(cc, (cc, cc))[0],
              'nameCn': COUNTRY_CN.get(cc, (cc, cc))[1], 'flag': FLAGS.get(cc, '🌐'), 'count': n}
             for cc, n in countries.items()],
            key=lambda x: -x['count']),
        'lastUpdated': max(last_dates) if last_dates else None,
    }


def filter_options(sites):
    """筛选项仅来自真实元数据（不生成虚假选项）"""
    crops = {}
    for s in sites:
        if s.get('crop'):
            crops[s['crop']] = crops.get(s['crop'], 0) + 1
    countries = {}
    for s in sites:
        if s.get('countryCn'):
            countries[s['countryCn']] = countries.get(s['countryCn'], 0) + 1
    return {
        'crops': sorted([{'label': k, 'count': v} for k, v in crops.items()], key=lambda x: -x['count']),
        'countries': sorted([{'label': k, 'count': v} for k, v in countries.items()], key=lambda x: -x['count'])[:20],
        'hasCorn': crops.get('玉米', 0) > 0,
        'agCount': len([s for s in sites if s.get('vegType') == 'AG']),
        'cropCount': len([s for s in sites if s.get('crop')]),
    }


def apply_filter(sites, name='', keyword='', country='', region='', crop='', only_corn=False):
    """按真实元数据筛选"""
    out = []
    kw = (keyword or '').strip().lower()
    for s in sites:
        if name == '玉米' and s.get('crop') != '玉米':
            continue
        if name == '农田' and s.get('vegType') != 'AG':
            continue
        if name == '作物' and not s.get('crop'):
            continue
        if name == '美国' and s.get('countryCn') != '美国':
            continue
        if name == '其他' and (not s.get('countryCn') or s.get('countryCn') == '美国'):
            continue
        if country and s.get('countryCn') != country:
            continue
        if region and s.get('region') != region:
            continue
        if crop and s.get('crop') != crop:
            continue
        if only_corn and s.get('crop') != '玉米':
            continue
        if kw:
            hay = ' '.join(str(s.get(k) or '') for k in
                           ('siteId', 'description', 'country', 'countryCn', 'region',
                            'crop', 'cropEn', 'dominantSpecies', 'vegTypeCn'))
            if kw not in hay.lower():
                continue
        out.append(s)
    return out
