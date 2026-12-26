# -*- coding: utf-8 -*-
"""临时文件工具。"""
import os
import time


def make_temp_path(temp_dir: str, prefix: str, suffix: str = ".tmp") -> str:
    """生成带时间戳的唯一临时文件路径。"""
    return os.path.join(temp_dir, f"{prefix}_{time.time()}_{os.getpid()}{suffix}")


def safe_remove(path: str) -> None:
    """安全删除文件，忽略不存在等异常。"""
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        pass
