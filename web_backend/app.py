# -*- coding: utf-8 -*-
import os
import stat
import time

from flask import Flask, send_from_directory

from config import DB_PATH, Config
from extensions import db, init_extensions, jwt
from routes.admin import admin_bp
from routes.ai import ai_bp
from routes.cameras import cameras_bp
from routes.channel import channel_bp
from routes.auth import auth_bp
from routes.home import home_bp
from routes.news import news_bp
from routes.posts import posts_bp
from routes.upload import upload_bp
from routes.user import user_bp
from utils.response import fail


def create_app():
    app = Flask(__name__, static_folder='static', static_url_path='/static')
    app.config.from_object(Config)
    app.json.ensure_ascii = False
    init_extensions(app)

    # ---------- 蓝图 ----------
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(news_bp)
    app.register_blueprint(posts_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(home_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(cameras_bp)
    app.register_blueprint(channel_bp)

    # ---------- 上传文件访问 ----------
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory(Config.UPLOAD_FOLDER, filename)

    # ---------- 根路径：服务说明页 ----------
    @app.route('/')
    def index():
        html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>农业信息综合服务平台 · 后端服务</title>
<style>
  body { margin:0; font-family: -apple-system, 'Microsoft YaHei', Arial, sans-serif;
         background: linear-gradient(160deg, #e9f8ee, #f4f6f4); color: #24332a; min-height:100vh; }
  .wrap { max-width: 720px; margin: 0 auto; padding: 64px 24px; }
  .logo { font-size: 56px; }
  h1 { color: #123b1f; margin: 12px 0 8px; }
  .sub { color: #6f8175; margin-bottom: 28px; }
  .card { background:#fff; border-radius:16px; box-shadow:0 6px 24px rgba(18,59,31,.08);
          padding: 24px 28px; margin-bottom: 16px; }
  .card h2 { margin:0 0 12px; font-size:18px; color:#123b1f; }
  .card p, .card li { font-size:14px; line-height:1.9; color:#405044; }
  .card code { background:#f0fdf4; color:#15803d; padding:2px 8px; border-radius:6px; font-size:13px; }
  .ok { display:inline-block; background:#dcfce7; color:#15803d; font-weight:600;
        padding:4px 14px; border-radius:999px; font-size:13px; }
  .api-list { columns:2; margin:0; padding-left:18px; }
  .api-list li { break-inside:avoid; }
  a { color:#16a34a; }
</style>
</head>
<body>
<div class="wrap">
  <div class="logo">🌾</div>
  <h1>农业信息综合服务平台</h1>
  <div class="sub">Flask 后端服务运行正常 <span class="ok">● 运行中</span></div>

  <div class="card">
    <h2>📌 访问前端页面</h2>
    <p>本地址是后端 API 服务（端口 5000）。网站页面需要先启动前端：</p>
    <p><code>cd frontend && npm run dev:h5</code> 然后浏览器访问 <code>http://localhost:5173</code></p>
    <p>也可用 HBuilderX 导入 <code>frontend</code> 目录运行，或用微信开发者工具导入 <code>frontend/dist/build/mp-weixin</code>。</p>
  </div>

  <div class="card">
    <h2>🔑 默认账号</h2>
    <p>普通用户：<code>huangtiandi / 123456</code>　管理员：<code>admin / admin123456</code></p>
  </div>

  <div class="card">
    <h2>🧩 主要接口</h2>
    <ul class="api-list">
      <li><code>POST /api/auth/login</code></li>
      <li><code>POST /api/auth/register</code></li>
      <li><code>GET /api/home</code></li>
      <li><code>GET /api/news</code></li>
      <li><code>GET /api/news/:id</code></li>
      <li><code>GET /api/posts</code></li>
      <li><code>GET /api/posts/:id</code></li>
      <li><code>POST /api/posts</code></li>
      <li><code>GET /api/user/profile</code></li>
      <li><code>GET /api/admin/dashboard</code></li>
    </ul>
    <p>完整接口见项目 <code>README.md</code>。</p>
  </div>
</div>
</body>
</html>
"""
        return html, 200

    # ---------- 统一错误处理 ----------
    @app.errorhandler(400)
    def bad_request(e):
        return fail('请求参数错误', 400)

    @app.errorhandler(404)
    def not_found(e):
        return fail('资源不存在', 404)

    @app.errorhandler(405)
    def method_not_allowed(e):
        return fail('请求方法不允许', 405)

    @app.errorhandler(413)
    def too_large(e):
        return fail('文件过大，最大支持 10MB', 413)

    @app.errorhandler(500)
    def server_error(e):
        return fail('服务器内部错误', 500)

    # ---------- JWT 统一错误 ----------
    @jwt.unauthorized_loader
    def unauthorized(reason):
        return fail('请先登录', 401)

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return fail('登录凭证无效，请重新登录', 401)

    @jwt.expired_token_loader
    def expired_token(jwt_header, jwt_payload):
        return fail('登录已过期，请重新登录', 401)

    # ---------- 数据库初始化 + 种子数据（含 OneDrive 只读容错重试） ----------
    _init_database_with_retry(app)

    # ---------- 每日社区内容（补齐历史 + 启动定时线程） ----------
    _ensure_daily_content(app)

    # ---------- 频道练习农友（好友/会话准备 + 自动回复线程） ----------
    _ensure_channel(app)

    return app


def _pin_db_file(db_path):
    """标记文件为 OneDrive 本地保留（PINNED），避免同步导致 SQLite 间歇只读"""
    try:
        import ctypes
        k = ctypes.windll.kernel32
        if not os.path.exists(db_path):
            with open(db_path, "a"):
                pass
        attrs = k.GetFileAttributesW(db_path)
        if attrs != -1:
            k.SetFileAttributesW(db_path, attrs | 0x00080000)
    except Exception:
        pass


def _migrate_schema(app):
    """轻量迁移：为已存在的表补充新增列（SQLite）"""
    import sqlite3
    db_path = DB_PATH
    try:
        if not os.path.exists(db_path):
            return
        conn = sqlite3.connect(db_path)
        cols = [r[1] for r in conn.execute('PRAGMA table_info(detect_records)').fetchall()]
        if 'favorite' not in cols:
            conn.execute('ALTER TABLE detect_records ADD COLUMN favorite BOOLEAN DEFAULT 0')
            conn.commit()
            print('[migrate] detect_records 增加 favorite 列')
        conn.close()
    except Exception as e:
        print('[migrate] 跳过迁移: %s' % e)


def _ensure_channel(app):
    """准备频道练习农友（幂等），并启动自动回复线程"""
    try:
        from utils import channel_demo
        with app.app_context():
            try:
                r = channel_demo.ensure_demo_friends()
                print('[channel] 练习农友就绪：新增好友 %s 条，聊天记录 %s 条' % (r.get('friends'), r.get('messages')))
            except Exception as e:
                print('[channel] 练习农友初始化失败: %s' % str(e)[:160])
                try:
                    db.session.rollback()
                except Exception:
                    pass
        channel_demo.start_channel_scheduler(app)
    except Exception as e:
        print('[channel] 初始化失败: %s' % str(e)[:160])


def _ensure_daily_content(app):
    """启动时补齐最近几天的社区内容，并启动每日生成线程"""
    try:
        from config import Config
        from utils import daily_content
        if not Config.DAILY_CONTENT_ENABLED:
            print('[daily] 每日内容生成已关闭')
            return
        with app.app_context():
            try:
                n = daily_content.generate_days_backfill(Config.DAILY_BACKFILL_DAYS)
                if n:
                    print('[daily] 已补齐 %d 条社区内容' % n)
            except Exception as e:
                print('[daily] 补齐失败: %s' % str(e)[:160])
                try:
                    db.session.rollback()
                except Exception:
                    pass
        daily_content.start_scheduler(app)
    except Exception as e:
        print('[daily] 初始化失败: %s' % str(e)[:160])


def _init_database_with_retry(app, attempts=12):
    db_path = DB_PATH
    for i in range(attempts):
        _pin_db_file(db_path)
        try:
            if os.path.exists(db_path):
                os.chmod(db_path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IWGRP | stat.S_IROTH | stat.S_IWOTH)
        except Exception:
            pass
        try:
            with app.app_context():
                db.create_all()
                _migrate_schema(app)
                from utils.seed import seed_all
                seed_all()
            return
        except Exception as e:
            msg = str(e).lower()
            if "readonly" in msg or "locked" in msg or "unable to open" in msg:
                print("[init] 数据库写入被临时占用（可能为 OneDrive 同步），重试 %d/%d ..." % (i + 1, attempts))
                time.sleep(1.5)
                continue
            raise
    raise RuntimeError("数据库初始化多次重试仍失败")


app = create_app()

if __name__ == '__main__':
    print('农业信息综合服务平台后端启动中...')
    print(f'地址: http://{Config.HOST}:{Config.PORT}')
    app.run(host=Config.HOST, port=Config.PORT, debug=True, use_reloader=False)




