# -*- coding: utf-8 -*-
"""AI 病害检测路由：上传图片 -> YOLO 识别 -> 标注图 + 风险等级 + AI 诊断报告 + 历史记录"""
import json
import os
import uuid
from datetime import datetime

import cv2
import numpy as np
from flask import Blueprint, request

from config import UPLOAD_FOLDER
from extensions import db
from models import DetectRecord, User
from utils import ai_advice, yolo_detect
from utils.decorators import login_required
from utils.helpers import page_result, paginate
from utils.response import fail, success

ai_bp = Blueprint('ai', __name__, url_prefix='/api/ai')


@ai_bp.route('/detect', methods=['POST'])
@login_required
def detect(user):
    file = request.files.get('file')
    if not file or not file.filename:
        return fail('请选择要检测的图片', 400)

    data = file.read()
    nparr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        return fail('图片格式不支持，请上传 jpg/png 图片', 400)

    try:
        detections, names = yolo_detect.detect_image(img)
    except RuntimeError as e:
        return fail(str(e), 500)
    except Exception as e:
        return fail('AI 检测引擎异常: %s' % e, 500)

    # 统计与风险等级
    counts = {}
    for d in detections:
        counts[d['class']] = counts.get(d['class'], 0) + 1
    total = len(detections)
    if total == 0:
        level, risk = '正常', 0
    elif total <= 2:
        level, risk = '轻度', 30
    elif total <= 5:
        level, risk = '中度', 60
    else:
        level, risk = '重度', 90

    lines = ['检测到 %d 处目标' % total] if total else ['未检测到玉米病害，植株状态正常。']
    for k, v in counts.items():
        lines.append('%s: %d 处' % (k, v))
    summary_text = '\n'.join(lines)

    # 标注图
    annotated = yolo_detect.draw_boxes(img, detections)

    # 保存图片
    detect_dir = os.path.join(UPLOAD_FOLDER, 'detect')
    os.makedirs(detect_dir, exist_ok=True)
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S') + uuid.uuid4().hex[:6]
    src_name = 'src_%s.png' % stamp
    ann_name = 'ann_%s.png' % stamp
    cv2.imwrite(os.path.join(detect_dir, src_name), img)
    cv2.imwrite(os.path.join(detect_dir, ann_name), annotated)

    # AI 诊断报告
    report = ai_advice.get_diagnosis(summary_text, counts, level, risk)

    record = DetectRecord(
        user_id=user.id,
        image='/uploads/detect/' + src_name,
        annotated='/uploads/detect/' + ann_name,
        summary=json.dumps({
            'total': total,
            'level': level,
            'risk': risk,
            'counts': counts,
            'detections': detections,
        }, ensure_ascii=False),
        level=level,
        risk=risk,
        report=report,
    )
    db.session.add(record)
    db.session.commit()

    return success({
        'id': record.id,
        'level': level,
        'risk': risk,
        'total': total,
        'counts': counts,
        'detections': detections,
        'image': record.image,
        'annotated': record.annotated,
        'report': report,
        'favorite': False,
        'created_at': record.created_at.strftime('%Y-%m-%d %H:%M:%S'),
    }, '检测完成', 200)


@ai_bp.route('/records', methods=['GET'])
@login_required
def records(user):
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    favorite = request.args.get('favorite', '').strip()
    query = DetectRecord.query.filter_by(user_id=user.id)
    if favorite in ('1', 'true'):
        query = query.filter_by(favorite=True)
    query = query.order_by(DetectRecord.created_at.desc())
    items, total, page, page_size, has_more = paginate(query, page, page_size)
    data = page_result(
        [r.to_dict(include_report=False) for r in items],
        total, page, page_size, has_more,
    )
    return success(data, 'success', 200)


@ai_bp.route('/records/<int:record_id>', methods=['GET'])
@login_required
def record_detail(user, record_id):
    record = DetectRecord.query.get(record_id)
    if not record:
        return fail('记录不存在', 404)
    if record.user_id != user.id and user.role != 'admin':
        return fail('无权限查看该记录', 403)
    return success(record.to_dict(), 'success', 200)


@ai_bp.route('/records/<int:record_id>', methods=['DELETE'])
@login_required
def record_delete(user, record_id):
    record = DetectRecord.query.get(record_id)
    if not record:
        return fail('记录不存在', 404)
    if record.user_id != user.id and user.role != 'admin':
        return fail('只能删除自己的检测记录', 403)
    db.session.delete(record)
    db.session.commit()
    return success(None, '删除成功', 200)


@ai_bp.route('/records/<int:record_id>/favorite', methods=['POST'])
@login_required
def record_favorite(user, record_id):
    record = DetectRecord.query.get(record_id)
    if not record:
        return fail('记录不存在', 404)
    if record.user_id != user.id:
        return fail('只能收藏自己的检测记录', 403)
    record.favorite = not record.favorite
    db.session.commit()
    return success({'id': record.id, 'favorited': bool(record.favorite)},
                   '已收藏' if record.favorite else '已取消收藏', 200)
