from functools import wraps

from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from models.user import User
from utils.response import fail


def get_current_user():
    """获取当前登录用户（未登录返回 None）"""
    try:
        verify_jwt_in_request()
    except Exception:
        return None
    user_id = get_jwt_identity()
    if user_id is None:
        return None
    return User.query.get(int(user_id))


def login_required(fn):
    """要求登录"""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user = get_current_user()
        if not user:
            return fail('登录已失效，请重新登录', 401)
        if user.status != 'active':
            return fail('账号已被禁用，请联系管理员', 403)
        return fn(user, *args, **kwargs)

    return wrapper


def admin_required(fn):
    """要求管理员权限"""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user = get_current_user()
        if not user:
            return fail('登录已失效，请重新登录', 401)
        if user.status != 'active':
            return fail('账号已被禁用，请联系管理员', 403)
        if user.role != 'admin':
            return fail('无权限操作，仅管理员可访问', 403)
        return fn(user, *args, **kwargs)

    return wrapper
