from datetime import datetime, timedelta

from flask import Blueprint, request
from sqlalchemy import func, or_

from extensions import db
from models import Comment, Favorite, History, Like, News, Post, User
from utils.decorators import admin_required
from utils.helpers import page_result, paginate
from utils.response import fail, success

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard(_user):
    user_count = User.query.count()
    news_count = News.query.count()
    post_count = Post.query.count()
    comment_count = Comment.query.count()
    like_count = Like.query.count()
    favorite_count = Favorite.query.count()
    history_count = History.query.count()
    total_views = (db.session.query(func.coalesce(func.sum(News.view_count), 0)).scalar()
                   + db.session.query(func.coalesce(func.sum(Post.view_count), 0)).scalar())

    # 近 7 天用户增长
    today = datetime.now().date()
    user_growth = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        start = datetime(day.year, day.month, day.day)
        end = start + timedelta(days=1)
        count = User.query.filter(User.created_at >= start, User.created_at < end).count()
        user_growth.append({'date': day.strftime('%m-%d'), 'count': count})

    # 新闻分类分布
    news_categories = [
        {'name': row[0] or '未分类', 'count': row[1]}
        for row in db.session.query(News.category, func.count(News.id)).group_by(News.category).all()
    ]
    # 帖子分类分布
    post_categories = [
        {'name': row[0] or '未分类', 'count': row[1]}
        for row in db.session.query(Post.category, func.count(Post.id)).group_by(Post.category).all()
    ]

    # 近 7 天新闻阅读量
    view_stats = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        start = datetime(day.year, day.month, day.day)
        end = start + timedelta(days=1)
        count = News.query.filter(News.published_at >= start, News.published_at < end).count()
        views = db.session.query(func.coalesce(func.sum(News.view_count), 0)).filter(
            News.published_at >= start, News.published_at < end).scalar()
        view_stats.append({'date': day.strftime('%m-%d'), 'count': count, 'views': int(views)})

    data = {
        'user_count': user_count,
        'news_count': news_count,
        'post_count': post_count,
        'comment_count': comment_count,
        'like_count': like_count,
        'favorite_count': favorite_count,
        'history_count': history_count,
        'total_views': int(total_views),
        'user_growth': user_growth,
        'news_categories': news_categories,
        'post_categories': post_categories,
        'view_stats': view_stats,
    }
    return success(data, 'success', 200)


@admin_bp.route('/users', methods=['GET'])
@admin_required
def list_users(_user):
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    keyword = (request.args.get('keyword') or '').strip()
    role = (request.args.get('role') or '').strip()
    status = (request.args.get('status') or '').strip()
    query = User.query
    if keyword:
        like = f'%{keyword}%'
        query = query.filter(or_(User.username.like(like), User.nickname.like(like), User.email.like(like)))
    if role:
        query = query.filter(User.role == role)
    if status:
        query = query.filter(User.status == status)
    query = query.order_by(User.created_at.desc())
    items, total, page, page_size, has_more = paginate(query, page, page_size)
    return success(page_result([u.to_dict(include_private=True) for u in items], total, page, page_size, has_more), 'success', 200)


@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(_user, user_id):
    target = User.query.get(user_id)
    if not target:
        return fail('用户不存在', 404)
    data = request.get_json(silent=True) or {}
    if 'role' in data:
        if data['role'] not in ('user', 'admin'):
            return fail('角色不合法', 400)
        target.role = data['role']
    if 'status' in data:
        if data['status'] not in ('active', 'disabled'):
            return fail('状态不合法', 400)
        target.status = data['status']
    if 'nickname' in data:
        target.nickname = (data.get('nickname') or '').strip() or target.username
    if 'email' in data:
        target.email = (data.get('email') or '').strip()
    if 'bio' in data:
        target.bio = (data.get('bio') or '').strip()
    db.session.commit()
    return success(target.to_dict(include_private=True), '更新成功', 200)


@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(_user, user_id):
    target = User.query.get(user_id)
    if not target:
        return fail('用户不存在', 404)
    if target.role == 'admin' and User.query.filter_by(role='admin').count() <= 1:
        return fail('至少保留一名管理员', 400)
    # 清理该用户的关联数据
    post_ids = [p.id for p in Post.query.filter_by(user_id=user_id).all()]
    for pid in post_ids:
        Comment.query.filter_by(post_id=pid).delete()
        Like.query.filter_by(post_id=pid).delete()
        Favorite.query.filter_by(post_id=pid).delete()
        History.query.filter_by(content_type='post', content_id=pid).delete()
        Post.query.filter_by(id=pid).delete()
    Comment.query.filter_by(user_id=user_id).delete()
    Like.query.filter_by(user_id=user_id).delete()
    Favorite.query.filter_by(user_id=user_id).delete()
    History.query.filter_by(user_id=user_id).delete()
    db.session.delete(target)
    db.session.commit()
    return success(None, '删除成功', 200)


@admin_bp.route('/posts', methods=['GET'])
@admin_required
def list_posts(_user):
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    keyword = (request.args.get('keyword') or '').strip()
    query = Post.query
    if keyword:
        like = f'%{keyword}%'
        query = query.filter(or_(Post.title.like(like), Post.content.like(like)))
    query = query.order_by(Post.created_at.desc())
    items, total, page, page_size, has_more = paginate(query, page, page_size)
    return success(page_result([p.to_dict() for p in items], total, page, page_size, has_more), 'success', 200)


@admin_bp.route('/comments', methods=['GET'])
@admin_required
def list_comments(_user):
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    keyword = (request.args.get('keyword') or '').strip()
    query = Comment.query
    if keyword:
        like = f'%{keyword}%'
        query = query.filter(Comment.content.like(like))
    query = query.order_by(Comment.created_at.desc())
    items, total, page, page_size, has_more = paginate(query, page, page_size)
    data = []
    for c in items:
        item = c.to_dict()
        post = Post.query.get(c.post_id)
        item['post_title'] = post.title if post else '(帖子已删除)'
        data.append(item)
    return success(page_result(data, total, page, page_size, has_more), 'success', 200)


@admin_bp.route('/daily-content', methods=['GET'])
@admin_required
def daily_content_status(_user):
    """每日自动内容生成状态"""
    from utils import daily_content
    try:
        return success(daily_content.status(), 'success', 200)
    except Exception as e:
        return fail('状态读取失败: %s' % str(e)[:120], 500)


@admin_bp.route('/daily-content', methods=['POST'])
@admin_required
def daily_content_generate(_user):
    """手动补生成一批社区内容"""
    from config import Config
    if not Config.DAILY_CONTENT_ENABLED:
        return fail('演示内容生成已关闭', 403)
    from utils import daily_content
    data = request.get_json(silent=True) or {}
    try:
        made = daily_content.generate_now(data.get('count'))
    except Exception as e:
        try:
            db.session.rollback()
        except Exception:
            pass
        return fail('生成失败: %s' % str(e)[:120], 500)
    return success({'generated': made, 'status': daily_content.status()},
                   '已生成 %d 条内容' % made, 200)
