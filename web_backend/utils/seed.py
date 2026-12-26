# -*- coding: utf-8 -*-
"""可选的本地测试数据导入工具。"""
import json
import random
import secrets
import time
from datetime import datetime, timedelta

from extensions import db
from models import Comment, Favorite, History, Like, News, Post, User

# 仅保留可供本地测试使用的导入逻辑，仓库不含任何预填记录。
NEWS_DATA, NEWS_DATA_2, POSTS_DATA, POSTS_DATA_2 = [], [], [], []
USER_SEED, USERS_2, COMMENTS_POOL = [], [], []

def seed_all():
    """初始化种子数据（仅在数据为空时执行）；对 OneDrive 瞬时只读做重试"""
    for _attempt in range(10):
        try:
            _do_seed()
            return
        except Exception as _e:
            db.session.rollback()
            _msg = str(_e).lower()
            if "readonly" in _msg or "locked" in _msg or "unable to open" in _msg:
                print("[seed] 数据库暂时被占用（可能为 OneDrive 同步），重试中...")
                time.sleep(1.5)
                continue
            raise
    raise RuntimeError("seed 初始化多次重试仍失败")


def _do_seed():
    """种子数据主流程（仅在数据为空时执行）"""
    if User.query.count() > 0:
        return

    if not (USER_SEED and NEWS_DATA and POSTS_DATA and COMMENTS_POOL) or (POSTS_DATA_2 and not USERS_2):
        return
    users = []
    user_seed = USER_SEED
    for i, (username, nickname, email, bio, avatar) in enumerate(user_seed):
        u = User(username=username, nickname=nickname, email=email, bio=bio,
                 role='user', status='active', avatar=avatar)
        u.set_password(secrets.token_urlsafe(32))
        db.session.add(u)
        users.append(u)
    db.session.flush()

    # 可选的附加用户
    extra_users = []
    for username, nickname, email, bio, av in USERS_2:
        u = User(username=username, nickname=nickname, email=email, bio=bio,
                 role='user', status='active', avatar='')
        u.set_password(secrets.token_urlsafe(32))
        db.session.add(u)
        extra_users.append(u)
    db.session.flush()

    regular_users = users
    print('[seed] 用户 %d 个' % len(users))

    # ---------- 新闻（全部使用玉米主题封面） ----------
    now = datetime.now()
    all_news_data = NEWS_DATA + NEWS_DATA_2
    for i, (title, summary, content, category, source, author) in enumerate(all_news_data):
        cover = '/static/seed/real/corn%d.jpg' % ((i % 10) + 1)
        published = now - timedelta(days=i * 2 % 30, hours=i % 12)
        news = News(title=title, summary=summary, content=content, cover=cover,
                    category=category, source=source, author=author,
                    view_count=random.randint(80, 1500),
                    published_at=published)
        db.session.add(news)
    db.session.flush()
    news_list = News.query.all()
    print('[seed] 新闻 %d 条' % len(news_list))

    # ---------- 帖子 ----------
    posts = []
    for i, (title, content, category) in enumerate(POSTS_DATA):
        user = regular_users[i % len(regular_users)]
        post = Post(user_id=user.id, title=title, content=content,
                    images='[]', category=category,
                    view_count=random.randint(30, 800),
                    like_count=random.randint(0, 60),
                    comment_count=random.randint(0, 8),
                    created_at=now - timedelta(days=i % 20, hours=i % 24))
        db.session.add(post)
        posts.append(post)
    db.session.flush()

    # 可选的附加帖子
    for i, (title, content, category, img_idx) in enumerate(POSTS_DATA_2):
        user = extra_users[i % len(extra_users)]
        images = json.dumps(['/static/seed/real/post%d.jpg' % img_idx], ensure_ascii=False)
        post = Post(user_id=user.id, title=title, content=content,
                    images=images, category=category,
                    view_count=random.randint(30, 800),
                    like_count=random.randint(0, 60),
                    comment_count=random.randint(0, 8),
                    created_at=now - timedelta(days=i % 20, hours=i % 24))
        db.session.add(post)
        posts.append(post)
    db.session.flush()
    print('[seed] 帖子 %d 个' % len(posts))

    # ---------- 评论（含回复） ----------
    for i in range(40):
        post = posts[i % len(posts)]
        user = (regular_users + extra_users)[(i + 3) % len(regular_users + extra_users)]
        comment = Comment(post_id=post.id, user_id=user.id,
                          content=random.choice(COMMENTS_POOL),
                          created_at=now - timedelta(days=i % 15, hours=i % 24))
        db.session.add(comment)
    db.session.flush()
    top_comments = Comment.query.filter(Comment.parent_id.is_(None)).all()
    for i in range(14):
        parent = top_comments[i % len(top_comments)]
        user = (regular_users + extra_users)[(i + 5) % len(regular_users + extra_users)]
        reply = Comment(post_id=parent.post_id, user_id=user.id,
                        content=random.choice(COMMENTS_POOL),
                        parent_id=parent.id,
                        created_at=now - timedelta(days=i % 10, hours=i % 20))
        db.session.add(reply)
    db.session.flush()
    print('[seed] 评论 %d 条' % Comment.query.count())

    # ---------- 点赞 / 收藏 ----------
    all_users = regular_users + extra_users
    like_relations = set()
    fav_relations = set()
    for _ in range(80):
        post = random.choice(posts)
        user = random.choice(all_users)
        like_relations.add((user.id, post.id))
    for _ in range(35):
        post = random.choice(posts)
        user = random.choice(all_users)
        fav_relations.add((user.id, post.id))
    for uid, pid in like_relations:
        db.session.add(Like(user_id=uid, post_id=pid))
    for uid, pid in fav_relations:
        db.session.add(Favorite(user_id=uid, post_id=pid))
    db.session.flush()
    for post in posts:
        post.like_count = Like.query.filter_by(post_id=post.id).count()
    for post in posts:
        post.comment_count = Comment.query.filter_by(post_id=post.id).count()
    db.session.flush()
    print('[seed] 点赞 %d 条 / 收藏 %d 条' % (len(like_relations), len(fav_relations)))

    # ---------- 浏览历史 ----------
    for i in range(50):
        user = random.choice(all_users)
        if i % 2 == 0:
            content_type, content_id = 'news', random.choice(news_list).id
        else:
            content_type, content_id = 'post', random.choice(posts).id
        existed = History.query.filter_by(user_id=user.id, content_type=content_type,
                                          content_id=content_id).first()
        if existed:
            continue
        db.session.add(History(user_id=user.id, content_type=content_type,
                               content_id=content_id,
                               created_at=now - timedelta(days=i % 10, hours=i % 24)))
    db.session.flush()
    print('[seed] 浏览历史 %d 条' % History.query.count())

    db.session.commit()
    print('[seed] 种子数据生成完成')
