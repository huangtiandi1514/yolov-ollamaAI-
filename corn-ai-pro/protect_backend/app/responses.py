# -*- coding: utf-8 -*-
"""统一响应格式：{ code, msg, data? }，code=200 表示成功。"""
from flask import jsonify


def ok(data=None, msg="success"):
    """成功响应。"""
    body = {"code": 200, "msg": msg}
    if data is not None:
        body["data"] = data
    return jsonify(body)


def fail(message="请求失败", code=500, http_status=500, data=None):
    """失败响应（供控制器直接返回）。"""
    body = {"code": code, "msg": message}
    if data is not None:
        body["data"] = data
    return jsonify(body), http_status
