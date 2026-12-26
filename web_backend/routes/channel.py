import random
from config import Config

from sqlalchemy import and_, or_

from flask import Blueprint, request

from extensions import db
from models import Friendship, Message, User
from utils.decorators import login_required
from utils.response import fail, success

channel_bp = Blueprint('channel', __name__, url_prefix='/api/channel')


def public_user(user):
    return {
        'id': user.id,
        'username': user.username,
        'nickname': user.nickname or user.username,
        'avatar': user.avatar,
        'bio': user.bio,
        'is_demo': bool(Config.DAILY_CONTENT_ENABLED and user.email and user.email.endswith('@demo.local')),
    }


def friendship_for(user_a, user_b):
    left, right = Friendship.pair(user_a, user_b)
    return Friendship.query.filter_by(user_id=left, friend_id=right).first()


def accepted_friendship(user_a, user_b):
    relation = friendship_for(user_a, user_b)
    return relation if relation and relation.status == 'accepted' else None


@channel_bp.route('/users', methods=['GET'])
@login_required
def find_users(user):
    keyword = (request.args.get('keyword') or '').strip()
    query = User.query.filter(User.id != user.id, User.status == 'active')
    if keyword:
        like = '%%%s%%' % keyword
        query = query.filter(or_(User.username.ilike(like), User.nickname.ilike(like)))
    users = query.order_by(User.created_at.desc()).limit(30).all()
    items = []
    for item in users:
        data = public_user(item)
        relation = friendship_for(user.id, item.id)
        data['friendship_status'] = relation.status if relation else 'none'
        data['is_requester'] = bool(relation and relation.requester_id == user.id)
        data['request_id'] = relation.id if relation else None
        items.append(data)
    return success(items)


@channel_bp.route('/friend-requests', methods=['GET'])
@login_required
def friend_requests(user):
    incoming = Friendship.query.filter_by(status='pending').filter(Friendship.requester_id != user.id).filter(
        or_(Friendship.user_id == user.id, Friendship.friend_id == user.id)
    ).order_by(Friendship.created_at.desc()).all()
    sent = Friendship.query.filter_by(status='pending', requester_id=user.id).order_by(Friendship.created_at.desc()).all()
    return success({
        'incoming': [{'id': r.id, 'user': public_user(User.query.get(r.other_id(user.id))),
                      'created_at': r.created_at.strftime('%Y-%m-%d %H:%M:%S')} for r in incoming],
        'sent': [{'id': r.id, 'user': public_user(User.query.get(r.other_id(user.id))),
                  'created_at': r.created_at.strftime('%Y-%m-%d %H:%M:%S')} for r in sent],
    })


@channel_bp.route('/friend-requests', methods=['POST'])
@login_required
def create_friend_request(user):
    target_id = (request.get_json(silent=True) or {}).get('user_id')
    target = db.session.get(User, target_id) if target_id else None
    if not target or target.status != 'active':
        return fail('用户不存在', 404)
    if target.id == user.id:
        return fail('不能添加自己为好友', 400)
    relation = friendship_for(user.id, target.id)
    if relation:
        if relation.status == 'accepted':
            return fail('你们已经是好友了', 400)
        return fail('好友申请已存在', 400)
    left, right = Friendship.pair(user.id, target.id)
    relation = Friendship(user_id=left, friend_id=right, requester_id=user.id, status='pending')
    db.session.add(relation)
    db.session.commit()
    return success({'id': relation.id}, '好友申请已发送', 200)


@channel_bp.route('/friend-requests/<int:request_id>/accept', methods=['PUT'])
@login_required
def accept_friend_request(user, request_id):
    relation = Friendship.query.get(request_id)
    if not relation or relation.status != 'pending' or relation.requester_id == user.id or user.id not in (relation.user_id, relation.friend_id):
        return fail('好友申请不存在', 404)
    relation.status = 'accepted'
    db.session.commit()
    return success({'id': relation.id}, '已添加为好友', 200)


@channel_bp.route('/friends', methods=['GET'])
@login_required
def friends(user):
    relations = Friendship.query.filter_by(status='accepted').filter(
        or_(Friendship.user_id == user.id, Friendship.friend_id == user.id)
    ).order_by(Friendship.updated_at.desc()).all()
    return success([public_user(User.query.get(r.other_id(user.id))) for r in relations])


@channel_bp.route('/friends/<int:friend_id>', methods=['DELETE'])
@login_required
def remove_friend(user, friend_id):
    relation = accepted_friendship(user.id, friend_id)
    if not relation:
        return fail('好友关系不存在', 404)
    db.session.delete(relation)
    db.session.commit()
    return success(None, '已删除好友', 200)


@channel_bp.route('/conversations', methods=['GET'])
@login_required
def conversations(user):
    relations = Friendship.query.filter_by(status='accepted').filter(
        or_(Friendship.user_id == user.id, Friendship.friend_id == user.id)
    ).all()
    items = []
    for relation in relations:
        other = User.query.get(relation.other_id(user.id))
        last = Message.query.filter(or_(
            and_(Message.sender_id == user.id, Message.recipient_id == other.id),
            and_(Message.sender_id == other.id, Message.recipient_id == user.id),
        )).order_by(Message.created_at.desc()).first()
        unread = Message.query.filter_by(sender_id=other.id, recipient_id=user.id, is_read=False).count()
        items.append({
            'user': public_user(other),
            'last_message': last.to_dict(user.id) if last else None,
            'unread_count': unread,
            'has_message': last is not None,
            'sort_time': last.created_at if last else relation.updated_at,
        })
    # 有聊天记录的会话排在前面，再说最后消息时间；没有记录的按好友关系时间
    items.sort(key=lambda item: (item['has_message'], item['sort_time']), reverse=True)
    for item in items:
        item.pop('sort_time')
    return success(items)


@channel_bp.route('/conversations/<int:friend_id>/messages', methods=['GET'])
@login_required
def conversation_messages(user, friend_id):
    if not accepted_friendship(user.id, friend_id):
        return fail('只能与好友聊天', 403)
    messages = Message.query.filter(or_(
        and_(Message.sender_id == user.id, Message.recipient_id == friend_id),
        and_(Message.sender_id == friend_id, Message.recipient_id == user.id),
    )).order_by(Message.created_at.asc()).limit(200).all()
    Message.query.filter_by(sender_id=friend_id, recipient_id=user.id, is_read=False).update({'is_read': True})
    db.session.commit()
    return success([message.to_dict(user.id) for message in messages])


@channel_bp.route('/conversations/<int:friend_id>/messages', methods=['POST'])
@login_required
def send_message(user, friend_id):
    if not accepted_friendship(user.id, friend_id):
        return fail('只能与好友聊天', 403)
    content = ((request.get_json(silent=True) or {}).get('content') or '').strip()
    if not content:
        return fail('消息不能为空', 400)
    if len(content) > 500:
        return fail('消息不能超过 500 个字符', 400)
    message = Message(sender_id=user.id, recipient_id=friend_id, content=content)
    db.session.add(message)
    db.session.commit()

    # 如果对方是「练习农友」，稍后自动回复一条（模拟真人聊天节奏）
    try:
        from utils import channel_demo
        friend = db.session.get(User, friend_id)
        if Config.DAILY_CONTENT_ENABLED and channel_demo._is_demo(friend):
            channel_demo.reply_once(user.id, friend_id, delay=random.uniform(1.5, 3.5))
    except Exception:
        pass

    return success(message.to_dict(user.id), '发送成功', 200)


@channel_bp.route('/suggestions', methods=['GET'])
@login_required
def suggestions(user):
    """推荐农友（练习人）：还没有加为好友的活跃用户"""
    limit = min(max(request.args.get('limit', 8, type=int), 1), 20)
    friend_ids = {r.other_id(user.id) for r in Friendship.query.filter(
        or_(Friendship.user_id == user.id, Friendship.friend_id == user.id)
    ).all()}
    query = User.query.filter(User.id != user.id, User.status == 'active')
    if friend_ids:
        query = query.filter(~User.id.in_(friend_ids))
    users = query.order_by(User.created_at.desc()).limit(limit).all()
    return success([public_user(u) for u in users], 'success', 200)


@channel_bp.route('/conversations/<int:friend_id>', methods=['DELETE'])
@login_required
def clear_conversation(user, friend_id):
    """清空与某位好友的聊天记录（不解除好友关系）"""
    if not accepted_friendship(user.id, friend_id):
        return fail('只能清理好友的聊天记录', 403)
    deleted = Message.query.filter(or_(
        and_(Message.sender_id == user.id, Message.recipient_id == friend_id),
        and_(Message.sender_id == friend_id, Message.recipient_id == user.id),
    )).delete(synchronize_session=False)
    db.session.commit()
    return success({'deleted': deleted}, '已清空聊天记录', 200)


@channel_bp.route('/friend-requests/<int:request_id>/reject', methods=['PUT'])
@login_required
def reject_friend_request(user, request_id):
    """拒绝好友申请"""
    relation = Friendship.query.get(request_id)
    if not relation or relation.status != 'pending' or relation.requester_id == user.id \
            or user.id not in (relation.user_id, relation.friend_id):
        return fail('好友申请不存在', 404)
    db.session.delete(relation)
    db.session.commit()
    return success(None, '已拒绝', 200)
