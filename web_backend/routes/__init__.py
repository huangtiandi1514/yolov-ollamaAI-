from routes.admin import admin_bp
from routes.auth import auth_bp
from routes.news import news_bp
from routes.posts import posts_bp
from routes.upload import upload_bp
from routes.user import user_bp

__all__ = ['auth_bp', 'user_bp', 'news_bp', 'posts_bp', 'admin_bp', 'upload_bp']
