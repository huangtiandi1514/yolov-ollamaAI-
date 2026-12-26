from datetime import datetime

from flask import Blueprint, request
from sqlalchemy import or_

from extensions import db
from models import History, News, User
from utils.decorators import admin_required, get_current_user
from utils.helpers import page_result, paginate
from utils.response import fail, success

news_bp = Blueprint('news', __name__, url_prefix='/api/news')

NEWS_CATEGORIES = ['农业政策', '种植技术', '农业科技', '玉米', '水稻', '小麦', '蔬菜', '病虫害']


def news_query(keyword='', category=''):
    query = News.query
    if category and category != '全部':
        query = query.filter(News.category == category)
    if keyword:
        like = f'%{keyword}%'
        query = query.filter(or_(News.title.like(like), News.summary.like(like), News.content.like(like)))
    return query.order_by(News.published_at.desc())


@news_bp.route('', methods=['GET'])
def list_news():
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    keyword = (request.args.get('keyword') or '').strip()
    category = (request.args.get('category') or '').strip()
    query = news_query(keyword, category)
    items, total, page, page_size, has_more = paginate(query, page, page_size)
    return success(page_result([n.to_dict() for n in items], total, page, page_size, has_more), 'success', 200)


@news_bp.route('/<int:news_id>', methods=['GET'])
def news_detail(news_id):
    news = News.query.get(news_id)
    if not news:
        return fail('资讯不存在', 404)
    news.view_count = (news.view_count or 0) + 1
    db.session.commit()

    user = get_current_user()
    if user and user.status == 'active':
        history = History.query.filter_by(user_id=user.id, content_type='news', content_id=news_id).first()
        if history:
            history.created_at = datetime.now()
        else:
            db.session.add(History(user_id=user.id, content_type='news', content_id=news_id))
        db.session.commit()

    related = (
        News.query.filter(News.category == news.category, News.id != news_id)
        .order_by(News.published_at.desc()).limit(3).all()
    )
    data = news.to_dict()
    data['related'] = [n.to_dict() for n in related]
    return success(data, 'success', 200)


@news_bp.route('', methods=['POST'])
@admin_required
def create_news(_user):
    data = request.get_json(silent=True) or {}
    title = (data.get('title') or '').strip()
    if not title:
        return fail('标题不能为空', 400)
    if not data.get('content'):
        return fail('正文不能为空', 400)
    news = News(
        title=title,
        summary=(data.get('summary') or '')[:500],
        content=data.get('content', ''),
        cover=(data.get('cover') or '').strip(),
        category=data.get('category') or '农业政策',
        source=(data.get('source') or '农业信息平台').strip(),
        author=(data.get('author') or '平台编辑').strip(),
        view_count=int(data.get('view_count') or 0),
    )
    db.session.add(news)
    db.session.commit()
    return success(news.to_dict(), '创建成功', 200)


@news_bp.route('/<int:news_id>', methods=['PUT'])
@admin_required
def update_news(_user, news_id):
    news = News.query.get(news_id)
    if not news:
        return fail('资讯不存在', 404)
    data = request.get_json(silent=True) or {}
    if 'title' in data:
        title = (data.get('title') or '').strip()
        if not title:
            return fail('标题不能为空', 400)
        news.title = title
    if 'summary' in data:
        news.summary = (data.get('summary') or '')[:500]
    if 'content' in data:
        news.content = data.get('content', '')
    if 'cover' in data:
        news.cover = (data.get('cover') or '').strip()
    if 'category' in data:
        news.category = data.get('category') or '农业政策'
    if 'source' in data:
        news.source = (data.get('source') or '').strip()
    if 'author' in data:
        news.author = (data.get('author') or '').strip()
    db.session.commit()
    return success(news.to_dict(), '更新成功', 200)


@news_bp.route('/<int:news_id>', methods=['DELETE'])
@admin_required
def delete_news(_user, news_id):
    news = News.query.get(news_id)
    if not news:
        return fail('资讯不存在', 404)
    History.query.filter_by(content_type='news', content_id=news_id).delete()
    db.session.delete(news)
    db.session.commit()
    return success(None, '删除成功', 200)
