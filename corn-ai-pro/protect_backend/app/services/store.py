# -*- coding: utf-8 -*-
"""JSON 文件存储服务（线程安全 + 原子写入）。

数据文件位于 backend/data/ 下，包括：
- detect_records.json  检测记录
- favorite_schemes.json 收藏的防治方案
- task_logs.json       操作日志
"""
import json
import os
import threading
import time


class JsonStore:
    """基于 JSON 文件的轻量存储，带互斥锁与原子写入。"""

    def __init__(self, file_path: str):
        self.file_path = file_path
        self._lock = threading.RLock()

    # ---------- 基础读写 ----------
    def _read(self, default):
        if not os.path.exists(self.file_path):
            return default
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            # 文件损坏时备份并重置，避免服务不可用
            try:
                os.replace(self.file_path, self.file_path + f".corrupt-{int(time.time())}")
            except OSError:
                pass
            return default

    def _write(self, data) -> None:
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        tmp_path = self.file_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, self.file_path)

    # ---------- 检测记录 ----------
    def list_records(self):
        with self._lock:
            return self._read([])

    def delete_record(self, index: int) -> bool:
        with self._lock:
            records = self._read([])
            if 0 <= index < len(records):
                records.pop(index)
                self._write(records)
                return True
            return False

    def delete_record_item(self, item: dict) -> bool:
        """按记录内容删除，避免前端列表序号过期后误删其他记录。"""
        with self._lock:
            records = self._read([])
            try:
                index = records.index(item)
            except ValueError:
                return False
            records.pop(index)
            self._write(records)
            return True

    def add_record(self, img_name: str, summary: str, report: str,
                    level: str = "正常", risk: int = 0, counts=None, location=None) -> dict:
        with self._lock:
            records = self._read([])
            item = {
                "time": time.strftime("%Y-%m-%d %H:%M:%S"),
                "img_name": img_name,
                "summary": summary,
                "report": report,
                "level": level,
                "risk": risk,
                "counts": counts or {},
                "location": location or {},
            }
            records.insert(0, item)
            records = records[:200]  # 只保留最近 200 条，防止无限膨胀
            self._write(records)
            return item

    # ---------- 收藏方案 ----------
    def list_favorites(self):
        with self._lock:
            return self._read([])

    def add_favorite(self, title: str, content: str) -> dict:
        with self._lock:
            favorites = self._read([])
            item = {
                "title": title,
                "content": content,
                "add_time": time.strftime("%Y-%m-%d %H:%M:%S"),
            }
            favorites.insert(0, item)
            self._write(favorites)
            return item

    def delete_favorite(self, index: int) -> bool:
        with self._lock:
            favorites = self._read([])
            if 0 <= index < len(favorites):
                favorites.pop(index)
                self._write(favorites)
                return True
            return False

    # ---------- 任务日志 ----------
    def add_task_log(self, task_type: str, info: str) -> None:
        with self._lock:
            logs = self._read([])
            logs.insert(
                0,
                {
                    "task_time": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "task_type": task_type,
                    "info": info,
                },
            )
            logs = logs[:500]
            self._write(logs)
