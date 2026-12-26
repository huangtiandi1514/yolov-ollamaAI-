# -*- coding: utf-8 -*-
"""统一异常体系：业务异常 ApiError + 全局错误处理器。"""
import logging
import traceback

from flask import jsonify

logger = logging.getLogger("corn.error")


class ApiError(Exception):
    """业务异常：携带业务码、提示信息与 HTTP 状态码。"""

    def __init__(self, message="请求失败", code=500, http_status=500):
        super().__init__(message)
        self.message = message
        self.code = code
        self.http_status = http_status


class ServiceError(ApiError):
    """AI / 外部服务不可用导致的异常。"""

    def __init__(self, message="服务暂不可用，请稍后重试", code=503, http_status=503):
        super().__init__(message=message, code=code, http_status=http_status)


class NotFoundError(ApiError):
    def __init__(self, message="资源不存在"):
        super().__init__(message=message, code=404, http_status=404)


def _json_body(code, msg, data=None):
    body = {"code": code, "msg": msg}
    if data is not None:
        body["data"] = data
    return body


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(err):
        return jsonify(_json_body(err.code, err.message)), err.http_status

    @app.errorhandler(404)
    def handle_not_found(err):
        return jsonify(_json_body(404, "接口不存在")), 404

    @app.errorhandler(413)
    def handle_too_large(err):
        return jsonify(_json_body(413, "上传文件过大，单次请求不能超过 32MB")), 413

    @app.errorhandler(500)
    def handle_500(err):
        logger.error("未捕获异常：%s", err)
        traceback.print_exc()
        return jsonify(_json_body(500, "服务器内部错误，请稍后重试")), 500
