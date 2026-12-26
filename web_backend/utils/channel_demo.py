# -*- coding: utf-8 -*-
"""频道「练习农友」与自动回复

用途：
  * 给演示账号准备好可聊天的农友（好友关系 + 历史消息 + 待处理好友申请）
  * 练习农友会在收到消息后自动回复，方便体验聊天流程

练习农友的判定：邮箱以 @demo.local 结尾（由每日内容生成器创建，带风景头像）
"""
import random
import threading
import time
from datetime import datetime, timedelta

from extensions import db
from models import Friendship, Message, User

ANCHOR_USERNAMES = []
DEMO_EMAIL_SUFFIX = '@demo.local'
FRIEND_TARGET = 12          # 给主演示账号准备的好友数量
CHAT_SEED_COUNT = 5         # 其中几个带历史消息
PENDING_REQUESTS = 2        # 待处理好友申请数量

OPENINGS = [
    '在忙吗？想请教个问题。',
    '你好，看到你也在种玉米，交个朋友。',
    '我们这边开始收玉米了，你们那边呢？',
    '上次你说的那个品种，今年表现怎么样？',
    '今天去地里看了一圈，长势还行。',
]

REPLIES = [
    '在的，你说。',
    '我们这边也差不多，前两天下了一场雨，墒情好多了。',
    '我一般看土壤墒情再决定浇不浇水，抓一把土能成团就先不浇。',
    '这个阶段主要盯住水肥和病虫，别让地里太闷。',
    '追肥我习惯分两次，拔节一次、大喇叭口再一次，深施覆土。',
    '打药尽量避开中午高温，早晚喷效果更好，也安全。',
    '病虫害还是预防为主，勤查田，发现问题早处理。',
    '选种子我一般看当地的审定品种，别盲目追新。',
    '密植也要看地力，地力一般的话太密反而减产。',
    '这几天天气闷，注意看看叶背有没有虫。',
    '收割前先看籽粒成熟度，别急着抢收。',
    '收完记得及时晾晒，水分降到安全线再入仓。',
    '有需要随时问我，大家互相交流。',
    '我这边也是这么做的，效果还可以。',
    '你说得对，这个方法我也在用。',
    '要不等我这几天忙完，拍几张地里的照片给你看看。',
    '我们村里有人用无人机飞防，效率确实高。',
    '肥料价格今年不便宜，能省一点是一点。',
    '总之先把水肥管好，产量差不了。',
    '好嘞，有问题随时说。',
]

KEYWORD_REPLIES = [
    (['病害', '病', '叶斑', '锈病', '大斑'], '叶片上的病斑最好拍张照发我看看，早发现早用药，晚了就不好控了。'),
    (['虫', '螟', '蚜'], '虫子要抓早，心叶期是关键，颗粒剂或者生物制剂都行。'),
    (['价格', '行情', '收购'], '最近价格有波动，水分和容重不同差价挺大，我建议分批卖。'),
    (['肥料', '追肥', '尿素'], '追肥别一次下太多，分次深施，利用率高还不会烧苗。'),
    (['种子', '品种'], '品种要选适合当地积温和地力的，审定过的更稳。'),
    (['浇水', '旱', '灌溉'], '浇水看墒情和天气预报，小水勤浇比大水漫灌安全。'),
    (['农机', '收割机', '无人机'], '农机作业前记得检查机油和滤芯，农忙时停一天就耽误事。'),
    (['谢谢', '感谢', '多谢'], '不客气，都是种地的，互相帮忙。'),
]

_reply_lock = threading.Lock()


def _is_demo(user):
    return bool(user and user.email and user.email.endswith(DEMO_EMAIL_SUFFIX))


def _anchor_users():
    return User.query.filter(User.username.in_(ANCHOR_USERNAMES)).all()


def _demo_users(limit=None):
    query = User.query.filter(User.role != 'admin', User.status == 'active',
                              User.email.like('%%' + DEMO_EMAIL_SUFFIX))
    users = query.order_by(User.id.desc()).all()
    return users[:limit] if limit else users


def _relation(user_a, user_b):
    left, right = Friendship.pair(user_a, user_b)
    return Friendship.query.filter_by(user_id=left, friend_id=right).first()


def _make_friends(user_a, user_b, requester_id):
    relation = _relation(user_a, user_b)
    if relation:
        if relation.status != 'accepted':
            relation.status = 'accepted'
        return relation
    left, right = Friendship.pair(user_a, user_b)
    relation = Friendship(user_id=left, friend_id=right, requester_id=requester_id, status='accepted')
    db.session.add(relation)
    db.session.flush()
    return relation


def _seed_conversation(user, friend, count=6):
    """为两位好友补一段自然的聊天记录"""
    existing = Message.query.filter(
        db.or_(
            db.and_(Message.sender_id == user.id, Message.recipient_id == friend.id),
            db.and_(Message.sender_id == friend.id, Message.recipient_id == user.id),
        )
    ).count()
    if existing:
        return 0
    now = datetime.now()
    made = 0
    base = now - timedelta(days=random.randint(1, 4), hours=random.randint(1, 6))
    turns = max(2, count // 2)
    for i in range(turns):
        # 农友先开口
        sender_is_friend = True
        content = random.choice(OPENINGS) if i == 0 else random.choice(REPLIES)
        when = base + timedelta(minutes=i * random.randint(6, 40))
        msg = Message(sender_id=friend.id if sender_is_friend else user.id,
                      recipient_id=user.id if sender_is_friend else friend.id,
                      content=content, created_at=when)
        if sender_is_friend:
            msg.is_read = False
        db.session.add(msg)
        made += 1
        # 用户回一句
        reply_when = when + timedelta(minutes=random.randint(1, 9))
        reply = Message(sender_id=user.id, recipient_id=friend.id,
                        content=random.choice(['好的，谢谢！', '明白了，我试试看。', '收到，回头聊。',
                                               '嗯，我们这边情况差不多。', '感谢分享，学到了。']),
                        created_at=reply_when)
        reply.is_read = True
        db.session.add(reply)
        made += 1
    return made


def ensure_demo_friends():
    """确保演示账号有可聊天的练习农友（幂等）"""
    anchors = _anchor_users()
    if not anchors:
        return {'friends': 0, 'messages': 0, 'requests': 0}
    demo = _demo_users()
    if not demo:
        return {'friends': 0, 'messages': 0, 'requests': 0}

    added_friends = 0
    added_messages = 0

    for anchor in anchors:
        # 已有好友排前面，避免每次重排
        current = {r.other_id(anchor.id) for r in Friendship.query.filter_by(status='accepted').filter(
            db.or_(Friendship.user_id == anchor.id, Friendship.friend_id == anchor.id)).all()}
        picks = [u for u in demo if u.id not in current]
        target = FRIEND_TARGET if ANCHOR_USERNAMES and anchor.username == ANCHOR_USERNAMES[0] else 4
        picks = picks[:max(0, target - len(current))]

        for i, friend in enumerate(picks):
            requester = friend.id if i % 2 == 0 else anchor.id
            _make_friends(anchor.id, friend.id, requester)
            added_friends += 1
            if i < CHAT_SEED_COUNT:
                added_messages += _seed_conversation(anchor, friend)

        # 再留几个待处理申请，方便演示「新的朋友」
        if ANCHOR_USERNAMES and anchor.username == ANCHOR_USERNAMES[0]:
            pending_needed = PENDING_REQUESTS
            for friend in demo:
                if pending_needed <= 0:
                    break
                if _relation(anchor.id, friend.id):
                    continue
                left, right = Friendship.pair(anchor.id, friend.id)
                db.session.add(Friendship(user_id=left, friend_id=right,
                                          requester_id=friend.id, status='pending'))
                pending_needed -= 1

    db.session.commit()
    return {'friends': added_friends, 'messages': added_messages, 'requests': PENDING_REQUESTS}


def pick_reply(text):
    """根据对方内容挑一句更贴题的回复"""
    content = (text or '').strip()
    for keys, reply in KEYWORD_REPLIES:
        for key in keys:
            if key in content:
                return reply
    if content.endswith('?') or content.endswith('？') or '吗' in content or '怎么' in content or '多少' in content:
        return random.choice(['我看主要是把水肥管好，其他问题不大。',
                              '我们这边一般提前预防，等发病了再治就晚了。',
                              '具体要看你的地块情况，方便的话说说土质和墒情？',
                              '按往年的经验，这个时候盯紧病虫就行。'])
    return random.choice(REPLIES)


def reply_once(user_id, friend_id, delay=0.0):
    """让练习农友回复一条（可在后台延时执行）"""
    from flask import current_app
    app = current_app._get_current_object()

    def _worker():
        if delay > 0:
            time.sleep(delay)
        try:
            with app.app_context():
                friend = db.session.get(User, friend_id)
                user = db.session.get(User, user_id)
                if not _is_demo(friend) or not user:
                    return
                last = Message.query.filter(
                    db.or_(
                        db.and_(Message.sender_id == user_id, Message.recipient_id == friend_id),
                        db.and_(Message.sender_id == friend_id, Message.recipient_id == user_id),
                    )).order_by(Message.created_at.desc()).first()
                if not last or last.sender_id != user_id:
                    return
                reply = Message(sender_id=friend_id, recipient_id=user_id,
                                content=pick_reply(last.content), is_read=False,
                                created_at=datetime.now())
                db.session.add(reply)
                # 模拟对方已读了我发的消息
                Message.query.filter_by(sender_id=user_id, recipient_id=friend_id, is_read=False) \
                    .update({'is_read': True}, synchronize_session=False)
                db.session.commit()
        except Exception as e:
            print('[channel] 自动回复失败: %s' % str(e)[:120])

    t = threading.Thread(target=_worker, daemon=True)
    t.start()
    return t


def sweep_replies(max_age_minutes=60):
    """兜底：把漏掉的（用户发出但练习农友未回）消息补上回复"""
    demo_ids = [u.id for u in _demo_users()]
    if not demo_ids:
        return 0
    sent = Message.query.filter(Message.recipient_id.in_(demo_ids)).order_by(Message.created_at.desc()).limit(120).all()
    handled = 0
    seen_pairs = set()
    for msg in sent:
        pair = (msg.sender_id, msg.recipient_id)
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        last = Message.query.filter(
            db.or_(
                db.and_(Message.sender_id == pair[0], Message.recipient_id == pair[1]),
                db.and_(Message.sender_id == pair[1], Message.recipient_id == pair[0]),
            )).order_by(Message.created_at.desc()).first()
        if not last or last.sender_id != pair[0]:
            continue
        age = (datetime.now() - last.created_at).total_seconds() if last.created_at else 0
        if age < 5 or age > max_age_minutes * 60:
            continue
        db.session.add(Message(sender_id=pair[1], recipient_id=pair[0],
                               content=pick_reply(last.content), is_read=False,
                               created_at=datetime.now()))
        Message.query.filter_by(sender_id=pair[0], recipient_id=pair[1], is_read=False) \
            .update({'is_read': True}, synchronize_session=False)
        handled += 1
    if handled:
        db.session.commit()
    return handled


def start_channel_scheduler(app):
    """后台线程：每 20 秒检查是否有需要自动回复的消息"""
    def _loop():
        time.sleep(15)
        while True:
            try:
                with app.app_context():
                    n = sweep_replies()
                    if n:
                        print('[channel] 练习农友自动回复 %d 条' % n)
            except Exception as e:
                print('[channel] 自动回复检查失败: %s' % str(e)[:120])
                try:
                    db.session.rollback()
                except Exception:
                    pass
            time.sleep(20)

    t = threading.Thread(target=_loop, name='channel-reply', daemon=True)
    t.start()
    print('[channel] 练习农友自动回复已启动')
    return t
