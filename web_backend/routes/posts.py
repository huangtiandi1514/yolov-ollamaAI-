import json
from datetime import datetime

from flask import Blueprint, request
from sqlalchemy import or_

from extensions import db
from models import Comment, Favorite, History, Like, Post
from utils.decorators import admin_required, get_current_user, login_required
from utils.helpers import page_result, paginate
from utils.response import fail, success

posts_bp = Blueprint('posts', __name__, url_prefix='/api/posts')

POST_CATEGORIES = ['种植技术', '病虫害', '农机', '农产品', '经验交流']


def posts_query(keyword='', category='', sort='latest'):
    query = Post.query
    if category and category not in ('推荐', '最新', '热门', '全部'):
        query = query.filter(Post.category == category)
    if keyword:
        like = f'%{keyword}%'
        query = query.filter(or_(Post.title.like(like), Post.content.like(like)))
    if sort == 'hot':
        query = query.order_by((Post.like_count + Post.comment_count * 2 + Post.view_count * 0.5).desc())
    else:
        query = query.order_by(Post.created_at.desc())
    return query


@posts_bp.route('', methods=['GET'])
def list_posts():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    keyword = (request.args.get('keyword') or '').strip()
    category = (request.args.get('category') or '').strip()
    sort = (request.args.get('sort') or 'latest').strip()
    query = posts_query(keyword, category, sort)
    items, total, page, page_size, has_more = paginate(query, page, page_size)
    user = get_current_user()
    data = page_result(
        [p.to_dict(current_user=user) for p in items],
        total, page, page_size, has_more,
    )
    return success(data, 'success', 200)


@posts_bp.route('/<int:post_id>', methods=['GET'])
def post_detail(post_id):
    post = Post.query.get(post_id)
    if not post:
        return fail('帖子不存在', 404)
    post.view_count = (post.view_count or 0) + 1
    db.session.commit()

    user = get_current_user()
    if user and user.status == 'active':
        history = History.query.filter_by(user_id=user.id, content_type='post', content_id=post_id).first()
        if history:
            history.created_at = datetime.now()
        else:
            db.session.add(History(user_id=user.id, content_type='post', content_id=post_id))
        db.session.commit()

    return success(post.to_dict(current_user=user), 'success', 200)


@posts_bp.route('', methods=['POST'])
@login_required
def create_post(user):
    data = request.get_json(silent=True) or {}
    title = (data.get('title') or '').strip()
    content = (data.get('content') or '').strip()
    if not title:
        return fail('标题不能为空', 400)
    if len(title) > 128:
        return fail('标题过长', 400)
    if not content:
        return fail('内容不能为空', 400)
    images = data.get('images') or []
    if not isinstance(images, list):
        return fail('图片格式错误', 400)
    if len(images) > 9:
        return fail('最多上传 9 张图片', 400)
    category = data.get('category') or '经验交流'
    if category not in POST_CATEGORIES:
        return fail('帖子分类不合法', 400)

    post = Post(
        user_id=user.id,
        title=title,
        content=content,
        images=json.dumps(images, ensure_ascii=False),
        category=category,
    )
    db.session.add(post)
    db.session.commit()
    return success(post.to_dict(current_user=user), '发布成功', 200)


@posts_bp.route('/<int:post_id>', methods=['PUT'])
@login_required
def update_post(user, post_id):
    post = Post.query.get(post_id)
    if not post:
        return fail('帖子不存在', 404)
    if post.user_id != user.id and user.role != 'admin':
        return fail('只能编辑自己的帖子', 403)
    data = request.get_json(silent=True) or {}
    if 'title' in data:
        title = (data.get('title') or '').strip()
        if not title:
            return fail('标题不能为空', 400)
        post.title = title
    if 'content' in data:
        content = (data.get('content') or '').strip()
        if not content:
            return fail('内容不能为空', 400)
        post.content = content
    if 'images' in data:
        images = data.get('images') or []
        if not isinstance(images, list):
            return fail('图片格式错误', 400)
        post.images = json.dumps(images, ensure_ascii=False)
    if 'category' in data:
        category = data.get('category')
        if category not in POST_CATEGORIES:
            return fail('帖子分类不合法', 400)
        post.category = category
    db.session.commit()
    return success(post.to_dict(current_user=user), '更新成功', 200)


@posts_bp.route('/<int:post_id>', methods=['DELETE'])
@login_required
def delete_post(user, post_id):
    post = Post.query.get(post_id)
    if not post:
        return fail('帖子不存在', 404)
    if post.user_id != user.id and user.role != 'admin':
        return fail('只能删除自己的帖子', 403)
    comment_ids = [c.id for c in Comment.query.filter_by(post_id=post_id).all()]
    Comment.query.filter_by(post_id=post_id).delete()
    Like.query.filter_by(post_id=post_id).delete()
    Favorite.query.filter_by(post_id=post_id).delete()
    History.query.filter_by(content_type='post', content_id=post_id).delete()
    db.session.delete(post)
    db.session.commit()
    return success(None, '删除成功', 200)


@posts_bp.route('/<int:post_id>/comments', methods=['GET'])
def post_comments(post_id):
    if not Post.query.get(post_id):
        return fail('帖子不存在', 404)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)
    query = (
        Comment.query.filter_by(post_id=post_id, parent_id=None)
        .order_by(Comment.created_at.desc())
    )
    items, total, page, page_size, has_more = paginate(query, page, page_size)
    data = page_result([c.to_dict(with_replies=True) for c in items], total, page, page_size, has_more)
    return success(data, 'success', 200)


@posts_bp.route('/<int:post_id>/comments', methods=['POST'])
@login_required
def create_comment(user, post_id):
    post = Post.query.get(post_id)
    if not post:
        return fail('帖子不存在', 404)
    data = request.get_json(silent=True) or {}
    content = (data.get('content') or '').strip()
    if not content:
        return fail('评论内容不能为空', 400)
    parent_id = data.get('parent_id')
    if parent_id:
        parent = Comment.query.get(parent_id)
        if not parent or parent.post_id != post_id:
            return fail('回复的评论不存在', 404)
        if parent.parent_id is not None:
            parent_id = parent.parent_id  # 统一挂到顶层评论下

    comment = Comment(
        post_id=post_id,
        user_id=user.id,
        content=content,
        parent_id=parent_id,
    )
    db.session.add(comment)
    post.comment_count = (post.comment_count or 0) + 1
    db.session.commit()
    return success(comment.to_dict(), '评论成功', 200)


@posts_bp.route('/comments/<int:comment_id>', methods=['DELETE'])
@login_required
def delete_comment(user, comment_id):
    comment = Comment.query.get(comment_id)
    if not comment:
        return fail('评论不存在', 404)
    if comment.user_id != user.id and user.role != 'admin':
        return fail('只能删除自己的评论', 403)
    post = Post.query.get(comment.post_id)
    # 统计被删除的评论数（含回复）
    reply_count = Comment.query.filter_by(parent_id=comment.id).count()
    deleted = 1 + reply_count
    Comment.query.filter_by(parent_id=comment.id).delete()
    db.session.delete(comment)
    if post:
        post.comment_count = max((post.comment_count or 0) - deleted, 0)
    db.session.commit()
    return success(None, '删除成功', 200)


@posts_bp.route('/<int:post_id>/like', methods=['POST'])
@login_required
def like_post(user, post_id):
    post = Post.query.get(post_id)
    if not post:
        return fail('帖子不存在', 404)
    if Like.query.filter_by(user_id=user.id, post_id=post_id).first():
        return success({'liked': True, 'like_count': post.like_count}, 'success', 200)
    db.session.add(Like(user_id=user.id, post_id=post_id))
    post.like_count = (post.like_count or 0) + 1
    db.session.commit()
    return success({'liked': True, 'like_count': post.like_count}, '点赞成功', 200)


@posts_bp.route('/<int:post_id>/like', methods=['DELETE'])
@login_required
def unlike_post(user, post_id):
    post = Post.query.get(post_id)
    if not post:
        return fail('帖子不存在', 404)
    like = Like.query.filter_by(user_id=user.id, post_id=post_id).first()
    if like:
        db.session.delete(like)
        post.like_count = max((post.like_count or 0) - 1, 0)
        db.session.commit()
    return success({'liked': False, 'like_count': post.like_count}, 'success', 200)


@posts_bp.route('/<int:post_id>/favorite', methods=['POST'])
@login_required
def favorite_post(user, post_id):
    post = Post.query.get(post_id)
    if not post:
        return fail('帖子不存在', 404)
    if Favorite.query.filter_by(user_id=user.id, post_id=post_id).first():
        return success({'favorited': True}, 'success', 200)
    db.session.add(Favorite(user_id=user.id, post_id=post_id))
    db.session.commit()
    return success({'favorited': True}, '收藏成功', 200)


@posts_bp.route('/<int:post_id>/favorite', methods=['DELETE'])
@login_required
def unfavorite_post(user, post_id):
    post = Post.query.get(post_id)
    if not post:
        return fail('帖子不存在', 404)
    fav = Favorite.query.filter_by(user_id=user.id, post_id=post_id).first()
    if fav:
        db.session.delete(fav)
        db.session.commit()
    return success({'favorited': False}, '已取消收藏', 200)


