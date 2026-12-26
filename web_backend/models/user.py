from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    nickname = db.Column(db.String(64), default='')
    avatar = db.Column(db.String(256), default='')
    email = db.Column(db.String(128), default='')
    phone = db.Column(db.String(32), default='')
    bio = db.Column(db.String(256), default='')
    role = db.Column(db.String(16), default='user', index=True)  # user / admin
    status = db.Column(db.String(16), default='active', index=True)  # active / disabled
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_liked(self, post_id):
        from models.like import Like
        return db.session.query(Like.id).filter_by(user_id=self.id, post_id=post_id).first() is not None

    def is_favorited(self, post_id):
        from models.favorite import Favorite
        return db.session.query(Favorite.id).filter_by(user_id=self.id, post_id=post_id).first() is not None

    def to_dict(self, include_private=False):
        data = {
            'id': self.id,
            'username': self.username,
            'nickname': self.nickname or self.username,
            'avatar': self.avatar,
            'email': self.email,
            'phone': self.phone,
            'bio': self.bio,
            'role': self.role,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None,
        }
        if not include_private:
            data.pop('phone', None)
        return data
