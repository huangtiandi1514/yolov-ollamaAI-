from flask import Blueprint, request
from flask_jwt_extended import create_access_token
from sqlalchemy import or_

from extensions import db
from models.user import User
from utils.response import fail, success

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


def make_token(user):
    token = create_access_token(
        identity=str(user.id),
        additional_claims={'role': user.role, 'username': user.username},
    )
    return {'token': token, 'user': user.to_dict()}


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''
    confirm_password = data.get('confirm_password') or ''
    nickname = (data.get('nickname') or '').strip()
    email = (data.get('email') or '').strip()

    if not username or not password:
        return fail('用户名和密码不能为空', 400)
    if len(username) < 3 or len(username) > 32:
        return fail('用户名长度需为 3-32 个字符', 400)
    if len(password) < 6:
        return fail('密码长度至少 6 位', 400)
    if confirm_password and password != confirm_password:
        return fail('两次输入的密码不一致', 400)
    if User.query.filter_by(username=username).first():
        return fail('用户名已被注册', 400)
    if email and User.query.filter_by(email=email).first():
        return fail('邮箱已被使用', 400)

    user = User(
        username=username,
        nickname=nickname or username,
        email=email,
        role='user',
        status='active',
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return success(make_token(user), '注册成功', 200)


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''

    if not username or not password:
        return fail('用户名和密码不能为空', 400)

    user = User.query.filter(or_(User.username == username, User.email == username)).first()
    if not user or not user.check_password(password):
        return fail('用户名或密码错误', 400)
    if user.status != 'active':
        return fail('账号已被禁用，请联系管理员', 403)

    return success(make_token(user), '登录成功', 200)
