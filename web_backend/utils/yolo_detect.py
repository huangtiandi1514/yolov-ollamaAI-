# -*- coding: utf-8 -*-
"""YOLO 玉米病害检测引擎（懒加载，避免拖慢后端启动）"""
import os
import threading

CLASS_CN = {
    "Cercospora_Leaf_Spot_Gray_Leaf_Spot": "玉米灰斑病",
    "Common_Rust": "玉米锈病",
    "Northern_Leaf_Blight": "玉米大斑病",
    "Healthy": "健康",
}

BOX_COLORS = [
    (236, 72, 153), (59, 130, 246), (16, 185, 129),
    (245, 158, 11), (239, 68, 68), (168, 85, 247), (6, 182, 212),
]

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          'models', 'yolo_best.pt')

_engine = None
_lock = threading.Lock()


def get_engine():
    """懒加载 YOLO 模型（线程安全）"""
    global _engine
    if _engine is None:
        with _lock:
            if _engine is None:
                if not os.path.exists(MODEL_PATH):
                    raise RuntimeError('YOLO 模型不存在: %s' % MODEL_PATH)
                from ultralytics import YOLO
                _engine = YOLO(MODEL_PATH)
    return _engine


def detect_image(frame, conf=0.25, imgsz=640):
    """对单张图像（BGR ndarray 或路径）推理，返回 (detections, names)"""
    import torch
    engine = get_engine()
    device = '0' if torch.cuda.is_available() else 'cpu'
    res = engine.predict(source=frame, conf=conf, imgsz=imgsz, device=device, verbose=False)[0]
    detections = []
    if res.boxes is not None and len(res.boxes) > 0:
        for box in res.boxes:
            cls_id = int(box.cls[0])
            en = res.names[cls_id]
            detections.append({
                'class': CLASS_CN.get(en, en),
                'class_en': en,
                'confidence': round(float(box.conf[0]), 4),
                'bbox': [round(float(v), 1) for v in box.xyxy[0].tolist()],
            })
    return detections, dict(res.names)


def draw_boxes(img_bgr, detections):
    """在图像上绘制检测框与标签，返回标注图（BGR ndarray）"""
    import cv2
    out = img_bgr.copy()
    for i, d in enumerate(detections):
        x1, y1, x2, y2 = [int(v) for v in d['bbox']]
        color = BOX_COLORS[i % len(BOX_COLORS)]
        cv2.rectangle(out, (x1, y1), (x2, y2), color, 2)
        label = '%s %.2f' % (d['class'], d['confidence'])
        (tw, th), baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        ty = y1 - 8 if y1 - 8 > th + 4 else y1 + th + 6
        cv2.rectangle(out, (x1, ty - th - 4), (x1 + tw + 8, ty + baseline + 2), color, -1)
        cv2.putText(out, label, (x1 + 4, ty), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                    (255, 255, 255), 2, cv2.LINE_AA)
    return out
