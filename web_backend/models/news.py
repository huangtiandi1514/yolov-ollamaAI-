from datetime import datetime

from extensions import db


class News(db.Model):
    __tablename__ = 'news'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False, index=True)
    summary = db.Column(db.String(512), default='')
    content = db.Column(db.Text, default='')
    cover = db.Column(db.String(256), default='')
    category = db.Column(db.String(32), default='农业政策', index=True)
    source = db.Column(db.String(64), default='农业信息平台')
    author = db.Column(db.String(64), default='平台编辑')
    view_count = db.Column(db.Integer, default=0)
    published_at = db.Column(db.DateTime, default=datetime.now, index=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'summary': self.summary,
            'content': self.content,
            'cover': self.cover,
            'category': self.category,
            'source': self.source,
            'author': self.author,
            'view_count': self.view_count,
            'published_at': self.published_at.strftime('%Y-%m-%d %H:%M:%S') if self.published_at else None,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }
