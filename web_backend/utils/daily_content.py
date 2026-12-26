# -*- coding: utf-8 -*-
"""每日社区内容自动生成（演示/运营用）

功能：
  * 每天自动生成 1-10 条社区内容（帖主可能是「新用户」或已有用户）
  * 用户名采用多种形式：地名农场、合作社、示范基地、农技站、品牌、网名等，不全是人名
  * 头像使用风景类图案（static/seed/avatars-scenery），避免大量人像
  * 帖子配真实农业照片，并附少量评论/点赞，保持社区自然活跃
  * 支持补生成（网站几天没开也能补齐）；状态记录在数据目录，避免重复
开关与参数见 config.py 的 DAILY_CONTENT_* 配置。
"""
import io
import json
import os
import random
import secrets
import string
import threading
import time
from datetime import datetime, timedelta

from extensions import db
from models import Comment, Like, Post, User

AVATAR_DIR_URL = '/static/seed/avatars-scenery'
AVATAR_COUNT = 24


REGION_WORDS = ['北大荒', '黄淮海', '河套', '松嫩平原', '江汉平原', '关中', '皖北', '豫东',
                '鲁西北', '三江平原', '洞庭湖畔', '川西平原', '冀中', '辽河', '淮北', '胶东',
                '塞北', '江南水乡', '云岭', '黑土地']
ORG_SUFFIX = ['家庭农场', '生态农场', '种植合作社', '农机合作社', '农业发展公司',
              '农业科技', '农技服务站', '玉米示范基地', '粮食种植基地', '供销合作社']
NETNAME_A = ['田野', '玉米地', '麦浪', '夕阳', '晨光', '秋风', '稻香', '垄上', '篱笆', '谷雨']
NETNAME_B = ['里的风', '的守望者', '边的小屋', '上的云', '中的月亮', '外的星光', '里的故事',
             '旁的老树', '下的猫', '上的歌']
CROP_STAGES = ['苗期', '拔节期', '大喇叭口期', '抽雄期', '吐丝期', '灌浆期', '成熟期']
WEATHERS = ['晴', '多云', '阴', '小雨', '阵雨', '高温', '大风', '降温']
CROP_WORDS = ['玉米', '夏玉米', '春玉米', '鲜食玉米', '青贮玉米']
PLACES = ['村东地块', '村南责任田', '河滩地', '山坡地', '承包地', '试验田', '高产示范田', '水浇地']

BIOS = ['记录每天的地里活儿', '爱农业，爱生活', '种地也要讲科学', '与你分享田间经验',
        '欢迎交流种植技术', '一年四季都在地里', '喜欢看庄稼长大的样子', '农闲时上上网']

COMMENT_TEXTS = ['学习了，谢谢分享！', '我们这边也差不多是这样', '请问用的什么品种？',
                 '这个经验很实用，收藏了', '我们地块墒情比你们差点', '写得很实在',
                 '有具体用量参考吗？', '支持，多分享这类内容', '看着长势不错',
                 '这个阶段确实关键', '我去年也遇到过类似情况', '感谢提醒，明天去地里看看']

TEMPLATES = [
    ('{crop}{stage}管理记录：{place}', '{weather}天气，今天到{place}转了一圈，{crop}大概到{stage}了。'
     '按照往年的经验，这个阶段主要抓水肥和病虫，顺手把地边杂草清了一下。整体长势还算均匀，'
     '有几处苗稍弱，已经单独补了肥。'),
    ('今天给{crop}追肥了，说几点体会', '趁着{weather}，上午给{crop}追了一遍肥。深施覆土，'
     '离根稍远一点，避免烧苗。追完浇了一遍小水，墒情合适吸收快。大家追肥的时候注意看天气预报，'
     '雨后追肥容易流失。'),
    ('{place}的{crop}出问题了，帮忙看看', '{place}有几分地{crop}叶片发黄，从下往上黄，'
     '看着不太像缺水。已经排除了药害，怀疑是缺素或者根系出了问题。有经验的农友帮忙判断一下，'
     '这种情况怎么补救比较合适？'),
    ('{crop}{stage}病虫害预防，我的做法', '{crop}进入{stage}以后病虫压力上来了。我的做法是'
     '先查田，重点看叶背和心叶；预防为主，尽量选低毒药剂，注意轮换；喷药避开中午高温，'
     '药液要打匀打透。天气闷热的时候尤其要提前防。'),
    ('分享一组{crop}田间的照片', '这几天{weather}，{crop}长势一天一个样。随手拍了几张，'
     '给大家看看我们这边的情况。{extra}'),
    ('新手请教：{crop}密度怎么定？', '今年第一年自己种{crop}，地力中等，水浇条件一般。'
     '请教一下播种密度大概多少合适？听说要按品种、地力和水肥条件来定，具体怎么把握？'),
    ('{crop}机械作业效率真不错', '今年{place}用了机械作业，翻地、播种一气呵成，'
     '比人工快太多了。油耗和作业费算下来也划算，就是要注意墒情和作业质量，'
     '播深不一致容易出苗不齐。'),
    ('{crop}行情记录（{month}月）', '最近问了附近几个收粮点，{crop}价格比上个月有小幅波动。'
     '水分、容重不同价格差别不小。个人建议分批出售，不要集中扎堆，也别盲目惜售。'),
    ('{crop}{stage}浇水时机怎么把握', '{crop}到{stage}以后需水量明显增加。'
     '我一般看两点：一是土壤墒情，抓一把土看能不能成团；二是天气预报，'
     '如果后面有有效降雨就等一等。大水漫灌容易沤根，还是小水勤浇更稳。'),
    ('{crop}地除草，别等草大了再动手', '今年{weather}，杂草出得特别快。'
     '除草的原则是除早、除小，苗前封闭加上苗后早期处理，效果最好。'
     '用药注意避开高温，也要看{crop}的叶龄，防止药害。'),
    ('{place}测了一下土壤墒情', '今天在{place}取了几个点测墒情，表层偏干，'
     '下层还可以。打算过两天再浇，先中耕保墒。土壤墒情自己测一下心里更有数，'
     '比凭感觉浇水靠谱。'),
    ('{crop}倒伏后怎么补救？', '前几天下雨刮大风，{place}的{crop}有一小片倒伏了。'
     '已经尽量轻手轻脚扶起来一些，喷了点叶面肥。大家遇到这种情况都是怎么处理的？'
     '倒伏对产量的影响大吗？'),
    ('农机保养小经验：作业前检查这几点', '每次下地前我都会检查：机油、冷却液、'
     '滤芯、轮胎气压、各部位螺栓。看着麻烦，其实能避免大部分半路抛锚的情况。'
     '农忙时机器停一天，进度就耽误一天。'),
    ('{crop}收获前后要注意的事项', '{crop}快到收获期了。收获前先看看籽粒成熟度，'
     '别抢收；收获后及时晾晒或者烘干，水分降到安全线再入库；地里的秸秆可以还田也可以离田，'
     '看自家地块情况和后续安排来定。'),
    ('记录一下{month}月的田间管理', '{weather}天气居多，{crop}长势平稳。'
     '这个月主要做了追肥、防虫和除草，中间浇了一次水。地里活儿不多的时候，'
     '就整理一下农机具，也算给后面减负担。'),
]

_state_lock = threading.Lock()


def _data_dir():
    from config import DATA_DIR
    return DATA_DIR


def _state_path():
    return os.path.join(_data_dir(), 'daily_content_state.json')


def _load_state():
    try:
        with io.open(_state_path(), 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def _save_state(state):
    try:
        with io.open(_state_path(), 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def _rand_nickname(existing=None):
    """生成多种形式的用户名（农场/合作社/基地/品牌/网名等），避免重名"""
    existing = existing or set()
    for _ in range(60):
        kind = random.choice(['region_org', 'local_org', 'base', 'brand', 'netname', 'person_like'])
        if kind == 'region_org':
            name = random.choice(REGION_WORDS) + random.choice(['绿野', '金穗', '沃野', '丰谷', '黑土', '禾田']) + random.choice(ORG_SUFFIX[:4])
        elif kind == 'local_org':
            name = random.choice(['清河', '双桥', '南岗', '东岭', '白杨', '六合', '兴安', '长岭', '沙河', '太平']) + random.choice(ORG_SUFFIX)
        elif kind == 'base':
            name = random.choice(REGION_WORDS) + random.choice(CROP_WORDS) + random.choice(['示范基地', '试验基地', '种植基地', '托管地块'])
        elif kind == 'brand':
            name = random.choice(['绿田', '禾天下', '沃得', '金玉米', '春耕', '丰农', '禾和', '田管家']) + random.choice(['农业科技', '农资服务部', '农机服务队', '农业服务站'])
        elif kind == 'netname':
            name = random.choice(NETNAME_A) + random.choice(NETNAME_B)
        else:
            name = random.choice(['老张', '小刘', '老王', '大陈', '老赵', '小徐']) + random.choice(['农场', '的田', '种地记', '农事'])
        if name not in existing:
            return name
    return '农场' + ''.join(random.choice(string.digits) for _ in range(4))


def _rand_username(existing):
    for _ in range(80):
        u = random.choice(['farm', 'field', 'crop', 'coop', 'agri']) + '_' + ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(6))
        if u not in existing:
            return u
    return 'user_' + ''.join(random.choice(string.digits) for _ in range(8))


def _scenery_avatar(index_seed=None):
    n = (index_seed if index_seed is not None else random.randint(1, AVATAR_COUNT))
    n = (n - 1) % AVATAR_COUNT + 1
    return '%s/av_%02d.png' % (AVATAR_DIR_URL, n)


def _post_image_pool():
    """复用已有真实农业照片作为帖子配图"""
    try:
        from config import BASE_DIR
        d = os.path.join(BASE_DIR, 'static', 'seed', 'real')
        files = sorted([f for f in os.listdir(d) if f.startswith('post') and f.endswith('.jpg')])
        return ['/static/seed/real/' + f for f in files]
    except Exception:
        return []


def _random_content():
    tpl_title, tpl_body = random.choice(TEMPLATES)
    crop = random.choice(CROP_WORDS)
    month = random.randint(1, 12)
    ctx = {
        'extra': random.choice(['今年整体看着比去年好一些，就是前期有点旱。',
                                '邻居家的地块管理得也不错，互相学习。',
                                '有需要交流的朋友可以留言。']),
        'crop': crop,
        'stage': random.choice(CROP_STAGES),
        'place': random.choice(PLACES),
        'weather': random.choice(WEATHERS),
        'month': month,
    }
    title = tpl_title.format(**ctx)
    body = tpl_body.format(**ctx)
    return title[:120], body


def create_demo_user():
    """创建一个带风景头像的新用户（多种名字形式）"""
    existing_names = set(u.nickname for u in User.query.with_entities(User.nickname).all())
    existing_usernames = set(u.username for u in User.query.with_entities(User.username).all())
    nickname = _rand_nickname(existing_names)
    username = _rand_username(existing_usernames)
    user = User(
        username=username,
        nickname=nickname,
        email='%s@demo.local' % username,
        bio=random.choice(BIOS),
        avatar=_scenery_avatar(),
        role='user',
        status='active',
    )
    user.set_password(secrets.token_urlsafe(32))
    db.session.add(user)
    db.session.flush()
    return user


def _pick_author(new_user_ratio=0.65):
    """按比例选择新用户或有风景头像的已有用户作为帖主"""
    if random.random() < new_user_ratio:
        return create_demo_user(), True
    rows = User.query.filter(User.role != 'admin', User.status == 'active').all()
    scenic = [u for u in rows if (u.avatar or '').startswith(AVATAR_DIR_URL)]
    pool = scenic or rows
    if not pool:
        return create_demo_user(), True
    return random.choice(pool), False


def _add_engagement(post):
    """给帖子补充少量评论与点赞，让社区更自然"""
    users = User.query.filter(User.role != 'admin', User.status == 'active').all()
    if not users:
        return 0
    n = random.randint(0, 3)
    made = 0
    for i in range(n):
        u = random.choice(users)
        db.session.add(Comment(post_id=post.id, user_id=u.id,
                               content=random.choice(COMMENT_TEXTS),
                               created_at=post.created_at + timedelta(minutes=random.randint(20, 600))))
        post.comment_count = (post.comment_count or 0) + 1
        made += 1
    like_n = random.randint(0, 8)
    for u in random.sample(users, min(like_n, len(users))):
        db.session.add(Like(user_id=u.id, post_id=post.id))
        post.like_count = (post.like_count or 0) + 1
    return made


def create_post(when=None):
    """生成一条社区内容；返回 (post, is_new_user)"""
    author, is_new = _pick_author()
    title, body = _random_content()
    images = []
    pool = _post_image_pool()
    if pool and random.random() < 0.55:
        images = random.sample(pool, random.randint(1, min(2, len(pool))))
    created = when or datetime.now()
    post = Post(
        user_id=author.id,
        title=title,
        content=body,
        images=json.dumps(images, ensure_ascii=False),
        category=random.choice(['种植技术', '病虫害', '农机', '农产品', '经验交流']),
        view_count=random.randint(10, 180),
        like_count=0,
        comment_count=0,
        created_at=created,
    )
    db.session.add(post)
    db.session.flush()
    _add_engagement(post)
    return post, is_new


def _new_target():
    from config import Config
    lo, hi = min(Config.DAILY_MIN, Config.DAILY_MAX), max(Config.DAILY_MIN, Config.DAILY_MAX)
    return random.randint(max(1, lo), max(1, hi))


def _spread_time(day, index, total):
    """把当天内容分散到 07:00-21:30 之间"""
    start = day.replace(hour=7, minute=0, second=0, microsecond=0)
    span_minutes = 14 * 60 + 30
    if total <= 1:
        offset = random.randint(0, span_minutes)
    else:
        seg = span_minutes / float(total)
        offset = int(seg * index + random.randint(0, max(1, int(seg))))
    return start + timedelta(minutes=min(offset, span_minutes))


def generate_days_backfill(days=7):
    """补齐最近若干天缺失的内容（网站没开也能延续活跃）"""
    state = _load_state()
    today = datetime.now().date()
    last = state.get('last_date')
    start = today - timedelta(days=max(0, days - 1))
    if last:
        try:
            start = max(start, datetime.strptime(last, '%Y-%m-%d').date() + timedelta(days=1))
        except Exception:
            pass
    created_total = 0
    day = start
    while day <= today:
        count = _new_target()
        posts = []
        for i in range(count):
            when = _spread_time(datetime(day.year, day.month, day.day), i, count)
            if when > datetime.now():
                when = datetime.now() - timedelta(minutes=random.randint(5, 90))
            post, _is_new = create_post(when)
            posts.append(post.id)
        created_total += len(posts)
        state = {'last_date': day.strftime('%Y-%m-%d'),
                 'today_date': today.strftime('%Y-%m-%d'),
                 'today_target': count if day == today else state.get('today_target', 0),
                 'today_created': len(posts) if day == today else state.get('today_created', 0)}
        _save_state(state)
        day += timedelta(days=1)
    db.session.commit()
    return created_total


def tick():
    """定时任务体：保证当天有内容，且逐步增加（每天 1-10 条）"""
    from config import Config
    if not Config.DAILY_CONTENT_ENABLED:
        return 0
    with _state_lock:
        state = _load_state()
        today = datetime.now().strftime('%Y-%m-%d')
        if state.get('today_date') != today:
            state = {'today_date': today, 'today_target': _new_target(), 'today_created': 0,
                     'last_date': state.get('last_date')}
            _save_state(state)
        if state.get('today_created', 0) >= state.get('today_target', 1):
            return 0
        _post, _is_new = create_post(datetime.now() - timedelta(minutes=random.randint(1, 40)))
        state['today_created'] = state.get('today_created', 0) + 1
        state['last_date'] = today
        _save_state(state)
        db.session.commit()
        return 1


def generate_now(count=None):
    """手动生成（管理员用）：默认补足当天剩余数量"""
    with _state_lock:
        state = _load_state()
        today = datetime.now().strftime('%Y-%m-%d')
        if state.get('today_date') != today:
            state = {'today_date': today, 'today_target': _new_target(), 'today_created': 0,
                     'last_date': state.get('last_date')}
        remaining = max(0, state.get('today_target', 1) - state.get('today_created', 0))
        n = int(count) if count else remaining
        n = max(0, min(n, 10))
        made = 0
        for _i in range(n):
            create_post(datetime.now() - timedelta(minutes=random.randint(1, 120)))
            made += 1
        state['today_created'] = state.get('today_created', 0) + made
        state['last_date'] = today
        _save_state(state)
        db.session.commit()
        return made


def status():
    from config import Config
    if not Config.DAILY_CONTENT_ENABLED:
        return {'enabled': False, 'target': 0, 'createdToday': 0, 'range': [0, 0]}
    state = _load_state()
    today = datetime.now().strftime('%Y-%m-%d')
    recent = Post.query.order_by(Post.created_at.desc()).limit(1).first()
    return {
        'enabled': bool(Config.DAILY_CONTENT_ENABLED),
        'today': today,
        'target': state.get('today_target', 0) if state.get('today_date') == today else _new_target(),
        'createdToday': state.get('today_created', 0) if state.get('today_date') == today else 0,
        'range': [Config.DAILY_MIN, Config.DAILY_MAX],
        'lastDate': state.get('last_date'),
        'latestPostAt': recent.created_at.strftime('%Y-%m-%d %H:%M:%S') if recent and recent.created_at else None,
        'sceneryAvatars': AVATAR_COUNT,
    }


def start_scheduler(app):
    """启动后台定时线程（每 25 分钟检查一次），随后端一起运行"""
    from config import Config

    if not Config.DAILY_CONTENT_ENABLED:
        print('[daily] 每日内容生成已关闭（DAILY_CONTENT_ENABLED=False）')
        return None

    def _loop():
        time.sleep(20)
        while True:
            try:
                with app.app_context():
                    tick()
            except Exception as e:
                print('[daily] 生成失败: %s' % str(e)[:160])
                try:
                    db.session.rollback()
                except Exception:
                    pass
            time.sleep(max(300, int(Config.DAILY_INTERVAL_MINUTES) * 60))

    t = threading.Thread(target=_loop, name='daily-content', daemon=True)
    t.start()
    print('[daily] 每日内容生成已启动（每 %s 分钟检查一次，每天 1-10 条）' % Config.DAILY_INTERVAL_MINUTES)
    return t
