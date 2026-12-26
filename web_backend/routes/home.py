from flask import Blueprint

from models import Comment, News, Post, User
from utils.response import success

home_bp = Blueprint('home', __name__, url_prefix='/api/home')


@home_bp.route('', methods=['GET'])
def home():
    """首页聚合数据：统计 + 最新资讯 + 热门帖子"""
    stats = {
        'news_count': News.query.count(),
        'user_count': User.query.count(),
        'post_count': Post.query.count(),
        'comment_count': Comment.query.count(),
    }
    latest_news = (
        News.query.order_by(News.published_at.desc()).limit(5).all()
    )
    hot_posts = (
        Post.query.order_by((Post.like_count + Post.comment_count * 2 + Post.view_count * 0.5).desc())
        .limit(5).all()
    )
    return success({
        'stats': stats,
        'latest_news': [n.to_dict() for n in latest_news],
        'hot_posts': [p.to_dict() for p in hot_posts],
    }, 'success', 200)
