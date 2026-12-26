from datetime import datetime

from extensions import db


class Friendship(db.Model):
    __tablename__ = 'friendships'
    __table_args__ = (db.UniqueConstraint('user_id', 'friend_id', name='uq_friend_pair'),)

    id = db.Column(db.Integer, primary_key=True)
    # 两个 id 按从小到大保存，保证任意两位用户只有一条关系记录
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    friend_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(16), nullable=False, default='pending', index=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    @staticmethod
    def pair(user_a, user_b):
        return (user_a, user_b) if user_a < user_b else (user_b, user_a)

    def other_id(self, current_user_id):
        return self.friend_id if self.user_id == current_user_id else self.user_id
