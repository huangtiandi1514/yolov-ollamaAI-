import os
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _data_dir():
    """OneDrive/云同步目录会让 SQLite 间歇只读，数据库与上传目录改放本地非同步位置"""
    if 'onedrive' in BASE_DIR.lower():
        local = os.environ.get('LOCALAPPDATA') or os.path.expanduser('~')
        folder = os.path.join(local, 'agriculture-platform')
        os.makedirs(folder, exist_ok=True)
        return folder
    return BASE_DIR


DATA_DIR = _data_dir()
DB_PATH = os.path.join(DATA_DIR, 'agriculture.db')
UPLOAD_FOLDER = os.path.join(DATA_DIR, 'uploads')


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///' + DB_PATH)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'connect_args': {'timeout': 30, 'check_same_thread': False}
    }

    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or secrets.token_hex(32)
    JWT_ACCESS_TOKEN_EXPIRES = 60 * 60 * 24 * 7  # 7 天

    UPLOAD_FOLDER = UPLOAD_FOLDER
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}
    # ---------------- 每日社区内容自动生成（演示/运营） ----------------
    # 每天自动生成 DAILY_MIN ~ DAILY_MAX 条社区内容（新用户或已有用户发布）
    DAILY_CONTENT_ENABLED = os.environ.get('ENABLE_DEMO_CONTENT') == '1'
    DAILY_MIN = 1
    DAILY_MAX = 10
    DAILY_INTERVAL_MINUTES = 25     # 后台检查间隔（分钟）
    DAILY_BACKFILL_DAYS = 7         # 启动时最多补齐最近多少天

    HOST = '0.0.0.0'
    PORT = 5000
