import json
from datetime import datetime

from flask import Blueprint, request

from extensions import db
from models import Favorite, History, News, Post
from utils.decorators import login_required
from utils.helpers import page_result, paginate
from utils.response import fail, success

user_bp = Blueprint('user', __name__, url_prefix='/api/user')


@user_bp.route('/profile', methods=['GET'])
@login_required
def get_profile(user):
    return success(user.to_dict(include_private=True), 'success', 200)


@user_bp.route('/profile', methods=['PUT'])
@login_required
def update_profile(user):
    data = request.get_json(silent=True) or {}
    nickname = (data.get('nickname') or '').strip()
    if nickname:
        user.nickname = nickname
    if 'email' in data:
        email = (data.get('email') or '').strip()
        if email and email != user.email:
            exists = db.session.query(type(user)).filter_by(email=email).first()
            if exists and exists.id != user.id:
                return fail('邮箱已被使用', 400)
        user.email = email
    if 'phone' in data:
        user.phone = (data.get('phone') or '').strip()
    if 'bio' in data:
        user.bio = (data.get('bio') or '').strip()
    if 'avatar' in data:
        user.avatar = (data.get('avatar') or '').strip()
    db.session.commit()
    return success(user.to_dict(include_private=True), '更新成功', 200)


@user_bp.route('/avatar', methods=['POST'])
@login_required
def update_avatar(user):
    from utils.upload import save_upload
    file = request.files.get('file')
    if not file:
        return fail('请选择要上传的图片', 400)
    url, err = save_upload(file, subdir='avatars')
    if err:
        return fail(err, 400)
    user.avatar = url
    db.session.commit()
    return success({'url': url, 'avatar': url}, '头像更新成功', 200)


@user_bp.route('/posts', methods=['GET'])
@login_required
def my_posts(user):
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    query = Post.query.filter_by(user_id=user.id).order_by(Post.created_at.desc())
    items, total, page, page_size, has_more = paginate(query, page, page_size)
    data = page_result(
        [p.to_dict(current_user=user) for p in items],
        total, page, page_size, has_more,
    )
    return success(data, 'success', 200)


@user_bp.route('/favorites', methods=['GET'])
@login_required
def my_favorites(user):
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    query = (
        Favorite.query.filter_by(user_id=user.id)
        .order_by(Favorite.created_at.desc())
    )
    items, total, page, page_size, has_more = paginate(query, page, page_size)
    posts = []
    for fav in items:
        post = Post.query.get(fav.post_id)
        if post:
            item = post.to_dict(current_user=user)
            item['favorite_time'] = fav.created_at.strftime('%Y-%m-%d %H:%M:%S') if fav.created_at else None
            posts.append(item)
    return success(page_result(posts, total, page, page_size, has_more), 'success', 200)


@user_bp.route('/history', methods=['GET'])
@login_required
def my_history(user):
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    query = (
        History.query.filter_by(user_id=user.id)
        .order_by(History.created_at.desc())
    )
    items, total, page, page_size, has_more = paginate(query, page, page_size)
    records = []
    for h in items:
        item = {
            'id': h.id,
            'content_type': h.content_type,
            'content_id': h.content_id,
            'created_at': h.created_at.strftime('%Y-%m-%d %H:%M:%S') if h.created_at else None,
        }
        if h.content_type == 'news':
            news = News.query.get(h.content_id)
            if news:
                item['content'] = news.to_dict()
        elif h.content_type == 'post':
            post = Post.query.get(h.content_id)
            if post:
                item['content'] = post.to_dict(current_user=user)
        records.append(item)
    return success(page_result(records, total, page, page_size, has_more), 'success', 200)


@user_bp.route('/history', methods=['POST'])
@login_required
def add_history(user):
    data = request.get_json(silent=True) or {}
    content_type = data.get('content_type')
    content_id = data.get('content_id')
    if content_type not in ('news', 'post'):
        return fail('content_type 只能是 news 或 post', 400)
    if content_type == 'news' and not News.query.get(content_id):
        return fail('资讯不存在', 404)
    if content_type == 'post' and not Post.query.get(content_id):
        return fail('帖子不存在', 404)

    history = History.query.filter_by(
        user_id=user.id, content_type=content_type, content_id=content_id,
    ).first()
    if history:
        history.created_at = datetime.now()
    else:
        history = History(user_id=user.id, content_type=content_type, content_id=content_id)
        db.session.add(history)
    db.session.commit()
    return success({'id': history.id, 'content_type': content_type, 'content_id': content_id}, 'success', 200)


@user_bp.route('/history/<int:history_id>', methods=['DELETE'])
@login_required
def delete_history(user, history_id):
    history = History.query.filter_by(id=history_id, user_id=user.id).first()
    if not history:
        return fail('记录不存在', 404)
    db.session.delete(history)
    db.session.commit()
    return success(None, '删除成功', 200)

