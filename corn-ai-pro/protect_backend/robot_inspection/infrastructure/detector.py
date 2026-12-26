"""YOLO 推理适配层。模型和 torch 在模块加载时不导入。"""
import os

from ..config import BOX_COLORS, CLASS_NAMES, IMAGE_SIZE, MODEL_PATH


class YoloEngine:
    def __init__(self, model_path=MODEL_PATH):
        self.model_path = str(model_path)
        self.model = None
        self.error = ""
        self.device = "cpu"

    def load(self):
        try:
            import torch
            from ultralytics import YOLO
            self.device = "0" if torch.cuda.is_available() else "cpu"
            if not os.path.isfile(self.model_path):
                raise FileNotFoundError(f"模型文件不存在: {self.model_path}")
            self.model = YOLO(self.model_path)
            return True
        except Exception as exc:
            self.error = str(exc)
            return False

    @property
    def loaded(self):
        return self.model is not None

    def predict(self, frame, conf=0.25):
        if not self.loaded:
            return []
        try:
            result = self.model.predict(source=frame, conf=conf, imgsz=IMAGE_SIZE, device=self.device, verbose=False)[0]
        except Exception:
            return []
        detections = []
        if result.boxes is not None:
            for box in result.boxes:
                class_en = result.names[int(box.cls[0])]
                detections.append({
                    "class": CLASS_NAMES.get(class_en, class_en),
                    "class_en": class_en,
                    "confidence": round(float(box.conf[0]), 4),
                    "bbox": [round(float(v), 1) for v in box.xyxy[0].tolist()],
                })
        return detections

    def draw(self, frame, detections):
        import cv2
        image = frame.copy()
        for i, item in enumerate(detections):
            x1, y1, x2, y2 = [int(v) for v in item["bbox"]]
            color = BOX_COLORS[i % len(BOX_COLORS)]
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
            label = f"{item['class']} {item['confidence']:.2f}"
            (width, height), baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            ty = y1 - 8 if y1 - 8 > height + 4 else y1 + height + 6
            cv2.rectangle(image, (x1, ty - height - 4), (x1 + width + 8, ty + baseline + 2), color, -1)
            cv2.putText(image, label, (x1 + 4, ty), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)
        return image
