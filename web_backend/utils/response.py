from flask import jsonify


def success(data=None, message='success', code=200):
    """统一成功返回"""
    return jsonify({'code': code, 'message': message, 'data': data}), code


def fail(message='error', code=400, data=None):
    """统一失败返回"""
    return jsonify({'code': code, 'message': message, 'data': data}), code
