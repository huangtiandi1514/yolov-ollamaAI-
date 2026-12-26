# -*- coding: utf-8 -*-
"""蓝图注册中心。"""
from flask import Blueprint


def _make_blueprint(name, url_prefix=""):
    return Blueprint(name, __name__, url_prefix=url_prefix)


def register_blueprints(app):
    from .system import bp as system_bp
    from .detect import bp as detect_bp
    from .chat import bp as chat_bp
    from .speech import bp as speech_bp
    from .records import bp as records_bp
    from .favorites import bp as favorites_bp
    from .map import bp as map_bp
    from .stats import bp as stats_bp
    from .knowledge import bp as knowledge_bp

    for bp in (system_bp, detect_bp, chat_bp, speech_bp, records_bp, favorites_bp, map_bp, stats_bp, knowledge_bp):
        app.register_blueprint(bp, url_prefix="/api")
