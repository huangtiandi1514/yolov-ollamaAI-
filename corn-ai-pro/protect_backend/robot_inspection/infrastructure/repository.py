"""巡检记录 SQLite 持久化适配层。"""
import datetime
import json
import sqlite3

from ..config import DB_PATH, IMAGE_DIR


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    with _connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT, inspection_no TEXT, detect_time TEXT,
            class_name TEXT, confidence REAL, bbox TEXT, image_path TEXT, advice TEXT)""")


def add_record(class_name, confidence, bbox, image_path, advice=""):
    today = datetime.date.today().strftime("%Y%m%d")
    prefix = f"PJ-{today}"
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with _connect() as conn:
        count = conn.execute("SELECT COUNT(*) FROM detections WHERE inspection_no LIKE ?", (prefix + "%",)).fetchone()[0]
        inspection_no = f"{prefix}-{count + 1:04d}"
        cur = conn.execute("""INSERT INTO detections
            (inspection_no, detect_time, class_name, confidence, bbox, image_path, advice)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (inspection_no, now, class_name, confidence, json.dumps(bbox, ensure_ascii=False), image_path, advice))
        return cur.lastrowid, inspection_no


def get_records(limit=50):
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM detections ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        try:
            item["bbox"] = json.loads(item["bbox"] or "[]")
        except (TypeError, ValueError):
            item["bbox"] = []
        result.append(item)
    return result
