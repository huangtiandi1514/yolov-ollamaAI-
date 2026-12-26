# -*- coding: utf-8 -*-
from datetime import datetime

from extensions import db


class DetectRecord(db.Model):
    __tablename__ = 'detect_records'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    image = db.Column(db.String(256), default='')       # 原始图
    annotated = db.Column(db.String(256), default='')   # 标注图
    summary = db.Column(db.Text, default='')            # 检测摘要（JSON）
    level = db.Column(db.String(16), default='正常')     # 正常/轻度/中度/重度
    risk = db.Column(db.Integer, default=0)             # 风险指数 0-100
    report = db.Column(db.Text, default='')             # AI 诊断报告
    favorite = db.Column(db.Boolean, default=False)        # 是否收藏
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self, include_report=True):
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'image': self.image,
            'annotated': self.annotated,
            'summary': self.summary,
            'level': self.level,
            'risk': self.risk,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }
        if include_report:
            data['report'] = self.report
        data['favorite'] = bool(self.favorite)
        return data
