# -*- coding: utf-8 -*-
"""应用工厂：负责装配 Flask 应用、注册蓝图与全局错误处理。"""
import logging

from flask import Flask
from flask_cors import CORS

from config import Config
from .logging_conf import setup_logging
from .responses import ok
from . import errors

logger = logging.getLogger("corn.app")


def create_app(config: Config = Config) -> Flask:
    """创建并配置 Flask 应用实例。"""
    setup_logging(config)

    app = Flask(
        __name__,
        static_folder=config.BASE_DIR + "/static",
        static_url_path="/static",
    )
    app.config["JSON_AS_ASCII"] = False
    app.config["MAX_CONTENT_LENGTH"] = 32 * 1024 * 1024  # 上传体积上限 32MB

    # 跨域支持（自动处理 OPTIONS 预检）
    CORS(
        app,
        supports_credentials=True,
        resources={r"/*": {"origins": config.CORS_ORIGINS}},
        methods=["GET", "POST", "OPTIONS"],
        allow_headers="*",
    )

    # 注册蓝图
    from .api import register_blueprints
    register_blueprints(app)

    # 全局异常处理
    errors.register_error_handlers(app)

    # 预热 AI 服务（失败不阻塞启动）
    from .services import warm_up
    warm_up(app)

    @app.route("/", methods=["GET"])
    def index():
        from .services import get_services_status
        return ok(get_services_status(), msg="玉米病害智能检测系统后端")

    return app
