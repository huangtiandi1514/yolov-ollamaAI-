# -*- coding: utf-8 -*-
"""农田监测 API

数据来源：
  * PhenoCam Network（官方公开 API，CC BY 4.0）— 全球农田/生态站点真实影像
  * DMACC Iowa Corn Cam（官方公开页面，仅跳转）— 之前已接入的摄像头，保持不变

GET /api/cameras                  站点列表（搜索/筛选/分页 + 真实统计）
GET /api/cameras/<id>             站点详情（含最新影像）
GET /api/cameras/<id>/images      该站点最新影像
GET /api/cameras/<id>/history     历史影像（最近 7/30/90 天或自定义日期）
"""
from flask import Blueprint, request

from utils import cameras as dmacc_store
from utils import phenocam as pc
from utils.response import fail, success

cameras_bp = Blueprint('cameras', __name__, url_prefix='/api/cameras')

FILTERS = ['全部', '玉米', '农田', '作物', '美国', '其他']


def _dmacc_card():
    """把原有的 DMACC 摄像头作为「其他来源」条目保留（无公开影像接口，仅官方页面）"""
    try:
        data = dmacc_store.to_public_dict(dmacc_store.CAMERAS[0], include_detail=False)
        data.update({
            'source': 'official_web',
            'hasImagery': False,
            'dataStatus': {'status': 'nodata', 'label': '暂无影像数据', 'dot': '⚪'},
            'note': '该摄像头由官方页面提供直播，未开放公开影像接口',
        })
        return data
    except Exception:
        return None


def _phenocam_card(site, latest=None):
    status = pc.data_status(latest or {})
    return {
        'id': site['id'],
        'siteId': site.get('siteId'),
        'name': site.get('siteId'),
        'description': site.get('description'),
        'latitude': site.get('latitude'),
        'longitude': site.get('longitude'),
        'elevation': site.get('elevation'),
        'active': site.get('active'),
        'dateFirst': site.get('dateFirst'),
        'dateLast': site.get('dateLast'),
        'timezone': site.get('timezone'),
        'country': site.get('country'),
        'countryCn': site.get('countryCn'),
        'countryCode': site.get('countryCode'),
        'region': site.get('region'),
        'flag': site.get('flag'),
        'geoDerived': site.get('geoDerived'),
        'crop': site.get('crop'),
        'cropEn': site.get('cropEn'),
        'crops': site.get('crops'),
        'cropNote': site.get('cropNote'),
        'vegType': site.get('vegType'),
        'vegTypeCn': site.get('vegTypeCn'),
        'dominantSpecies': site.get('dominantSpecies'),
        'source': 'phenocam',
        'sourceType': 'phenocam_network',
        'sourceName': pc.SOURCE_NAME,
        'sourceUrl': pc.OFFICIAL_SITE,
        'officialSiteUrl': site.get('officialSiteUrl'),
        'license': 'CC BY 4.0',
        'hasImagery': bool(latest and latest.get('available')),
        'latestImage': latest if latest else None,
        'thumbUrl': (latest or {}).get('thumbUrl'),
        'dataStatus': status,
    }


@cameras_bp.route('', methods=['GET'])
def list_cameras():
    page = request.args.get('page', 1, type=int)
    page_size = min(max(request.args.get('page_size', 12, type=int), 1), 48)
    keyword = (request.args.get('keyword') or '').strip()
    filter_name = (request.args.get('filter') or '全部').strip()
    country = (request.args.get('country') or '').strip()
    region = (request.args.get('region') or '').strip()
    crop = (request.args.get('crop') or '').strip()
    only_imagery = request.args.get('only_imagery') in ('1', 'true')
    force = request.args.get('refresh') in ('1', 'true')

    if filter_name not in FILTERS:
        filter_name = '全部'

    source_status = 'live'
    sites = []
    try:
        try:
            sites, source_status = pc.fetch_sites(force=force)
        except Exception:
            sites, source_status = [], 'unavailable'
        filtered = pc.apply_filter(sites, name=filter_name, keyword=keyword,
                                   country=country, region=region, crop=crop) if sites else []
        # 默认按「最近更新」倒序，优先展示有近期影像的站点
        filtered.sort(key=pc.sort_key_date, reverse=True)
        if only_imagery:
            filtered = [s for s in filtered if s.get('dateLast')]

        total = len(filtered)
        start = (page - 1) * page_size
        page_sites = filtered[start:start + page_size]

        # 仅对当前页并发取最新影像（官方接口带缓存，避免压力）
        latest_map = pc.latest_images_batch([s['id'] for s in page_sites], force=force) if page_sites else {}
        items = [_phenocam_card(s, latest_map.get(s['id'])) for s in page_sites]

        # DMACC 固定置顶（保留原有摄像头功能，仅在默认列表首屏展示一次）
        if filter_name in ('全部', '其他') and page == 1 and not keyword and not country and not region and not crop:
            dm = _dmacc_card()
            if dm:
                items.insert(0, dm)
                total += 1

        stats = pc.summarize(sites, pc.total_image_count(force=force)) if sites else {
            'siteCount': 0, 'imageCount': 0, 'countryCount': 0,
            'countries': [], 'lastUpdated': None,
        }
        options = pc.filter_options(sites) if sites else {'crops': [], 'countries': [],
                                                          'hasCorn': False, 'agCount': 0, 'cropCount': 0}
    except Exception as e:  # 任何异常都不能影响主站
        return success({
            'list': [], 'total': 0, 'page': page, 'page_size': page_size, 'has_more': False,
            'stats': {'siteCount': 0, 'imageCount': 0, 'countryCount': 0, 'countries': [], 'lastUpdated': None},
            'filters': {'crops': [], 'countries': [], 'hasCorn': False, 'agCount': 0, 'cropCount': 0},
            'filterChips': FILTERS,
            'sourceStatus': 'unavailable',
            'sourceName': pc.SOURCE_NAME,
            'sourceUrl': pc.OFFICIAL_SITE,
            'warning': 'PhenoCam 数据暂时不可用：%s' % str(e)[:120],
        }, 'success', 200)

    return success({
        'list': items,
        'total': total,
        'page': page,
        'page_size': page_size,
        'has_more': page * page_size < len(filtered),
        'stats': stats,
        'filters': options,
        'filterChips': FILTERS,
        'sourceStatus': source_status,
        'filterSupported': pc.filter_supported(),
        'sourceNotice': None if pc.filter_supported() else 'PhenoCam 官方接口正在升级：站点过滤暂不可用，历史影像仅显示官方页面提供的最近影像',
        'sourceName': pc.SOURCE_NAME,
        'sourceUrl': pc.OFFICIAL_SITE,
        'fairUseUrl': pc.FAIR_USE_URL,
        'license': 'CC BY 4.0',
    }, 'success', 200)


@cameras_bp.route('/map', methods=['GET'])
def camera_map():
    """地图模式：返回筛选后站点的真实坐标（轻量，不带影像）"""
    keyword = (request.args.get('keyword') or '').strip()
    filter_name = (request.args.get('filter') or '全部').strip()
    country = (request.args.get('country') or '').strip()
    crop = (request.args.get('crop') or '').strip()
    limit = min(max(request.args.get('limit', 400, type=int), 1), 600)
    if filter_name not in FILTERS:
        filter_name = '全部'
    try:
        sites, source_status = pc.fetch_sites()
    except Exception:
        sites, source_status = [], 'unavailable'
    if not sites:
        return success({'points': [], 'total': 0, 'shown': 0, 'sourceStatus': source_status},
                       'success', 200)
    filtered = pc.apply_filter(sites, name=filter_name, keyword=keyword,
                               country=country, crop=crop)
    with_coords = [s for s in filtered if s.get('latitude') is not None and s.get('longitude') is not None]
    with_coords.sort(key=pc.sort_key_date, reverse=True)
    points = [{
        'id': s['id'],
        'name': s.get('siteId'),
        'lat': s.get('latitude'),
        'lon': s.get('longitude'),
        'flag': s.get('flag'),
        'countryCn': s.get('countryCn'),
        'region': s.get('region'),
        'crop': s.get('crop'),
        'cropNote': s.get('cropNote'),
        'vegTypeCn': s.get('vegTypeCn'),
        'dateLast': s.get('dateLast'),
    } for s in with_coords[:limit]]
    return success({
        'points': points,
        'total': len(with_coords),
        'shown': len(points),
        'sourceStatus': source_status,
        'filterSupported': pc.filter_supported(),
        'sourceNotice': None if pc.filter_supported() else 'PhenoCam 官方接口正在升级：站点过滤暂不可用，历史影像仅显示官方页面提供的最近影像',
        'sourceName': pc.SOURCE_NAME,
        'sourceUrl': pc.OFFICIAL_SITE,
    }, 'success', 200)


@cameras_bp.route('/<path:cam_id>', methods=['GET'])
def camera_detail(cam_id):
    force = request.args.get('refresh') in ('1', 'true')

    # 1) 原有 DMACC 摄像头
    dm = dmacc_store.get_camera(cam_id, force=force) if cam_id == 'dmacc_iowa_corn' else None
    if dm:
        dm.update({'source': 'official_web', 'hasImagery': False,
                   'dataStatus': {'status': 'nodata', 'label': '暂无影像数据', 'dot': '⚪'},
                   'note': '该摄像头由官方页面提供直播，未开放公开影像接口'})
        return success(dm, 'success', 200)

    # 2) PhenoCam 站点
    try:
        site, src = pc.get_site(cam_id, force=force)
    except Exception as e:
        site, src = None, 'unavailable'
    if not site:
        return fail('农田站点不存在', 404)

    latest = pc.latest_image(cam_id, force=force)
    card = _phenocam_card(site, latest)
    card.update({
        'acknowledgements': site.get('acknowledgements'),
        'cameraDescription': site.get('cameraDescription'),
        'cameraOrientation': site.get('cameraOrientation'),
        'sourceStatus': src,
        'filterSupported': pc.filter_supported(),
        'sourceNotice': None if pc.filter_supported() else 'PhenoCam 官方接口正在升级：站点过滤暂不可用，历史影像仅显示官方页面提供的最近影像',
        'aiEnabled': False,
        'aiNote': '该站点影像暂未接入 AI 分析接口',
        'fairUseUrl': pc.FAIR_USE_URL,
    })
    return success(card, 'success', 200)


@cameras_bp.route('/<path:cam_id>/images', methods=['GET'])
def camera_images(cam_id):
    if cam_id == 'dmacc_iowa_corn':
        return fail('该摄像头未开放公开影像接口，请前往官方页面查看', 404)
    force = request.args.get('refresh') in ('1', 'true')
    try:
        site, _src = pc.get_site(cam_id)
    except Exception:
        site = None
    if not site:
        return fail('农田站点不存在', 404)
    latest = pc.latest_image(cam_id, force=force)
    return success({
        'siteId': cam_id,
        'latest': latest,
        'dataStatus': pc.data_status(latest),
        'sourceName': pc.SOURCE_NAME,
        'sourceUrl': pc.OFFICIAL_SITE,
    }, 'success', 200)


@cameras_bp.route('/<path:cam_id>/history', methods=['GET'])
def camera_history(cam_id):
    if cam_id == 'dmacc_iowa_corn':
        return fail('该摄像头未开放公开影像接口', 404)
    days = request.args.get('days', 7, type=int)
    start = (request.args.get('start') or '').strip()
    end = (request.args.get('end') or '').strip()
    force = request.args.get('refresh') in ('1', 'true')
    if days not in (7, 30, 90):
        days = max(1, min(days or 7, 365))
    try:
        site, _src = pc.get_site(cam_id)
    except Exception:
        site = None
    if not site:
        return fail('农田站点不存在', 404)
    data = pc.history_images(cam_id, days=days, start=start or None, end=end or None, force=force)
    data.update({
        'siteId': cam_id,
        'siteName': site.get('siteId'),
        'sourceName': pc.SOURCE_NAME,
        'sourceUrl': pc.OFFICIAL_SITE,
        'license': 'CC BY 4.0',
    })
    return success(data, 'success', 200)
