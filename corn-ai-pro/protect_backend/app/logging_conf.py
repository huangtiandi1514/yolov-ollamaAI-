# -*- coding: utf-8 -*-
"""日志配置：控制台 + 按天滚动文件，统一格式。"""
import logging
import os
from logging.handlers import TimedRotatingFileHandler

_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


def setup_logging(config, level=logging.INFO):
    """初始化全局日志。重复调用不会重复添加 handler。"""
    root = logging.getLogger()
    if getattr(root, "_corn_configured", False):
        return
    root.setLevel(level)

    formatter = logging.Formatter(_FORMAT)

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    root.addHandler(console)

    try:
        log_file = os.path.join(config.LOG_DIR, "corn-backend.log")
        file_handler = TimedRotatingFileHandler(
            log_file, when="midnight", backupCount=14, encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        root.addHandler(file_handler)
    except Exception:
        pass  # 日志文件不可写时仅保留控制台输出

    root._corn_configured = True
