import json
from datetime import datetime

from extensions import db


class Post(db.Model):
    __tablename__ = 'posts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    title = db.Column(db.String(128), nullable=False)
    content = db.Column(db.Text, nullable=False)
    images = db.Column(db.Text, default='[]')  # JSON 数组字符串
    category = db.Column(db.String(32), default='经验交流', index=True)
    view_count = db.Column(db.Integer, default=0)
    like_count = db.Column(db.Integer, default=0)
    comment_count = db.Column(db.Integer, default=0)
    share_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    user = db.relationship('User', backref=db.backref('posts', lazy='dynamic'))

    def to_dict(self, with_user=True, current_user=None):
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'content': self.content,
            'images': self.image_list,
            'category': self.category,
            'view_count': self.view_count,
            'like_count': self.like_count,
            'comment_count': self.comment_count,
            'share_count': self.share_count,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None,
        }
        if with_user and self.user:
            data['user'] = {
                'id': self.user.id,
                'username': self.user.username,
                'nickname': self.user.nickname or self.user.username,
                'avatar': self.user.avatar,
            }
        if current_user is not None:
            data['is_liked'] = current_user.is_liked(self.id)
            data['is_favorited'] = current_user.is_favorited(self.id)
        return data

    @property
    def image_list(self):
        try:
            return json.loads(self.images or '[]')
        except (TypeError, ValueError):
            return []
