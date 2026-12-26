# -*- coding: utf-8 -*-
"""YOLO 玉米病害检测服务。

负责模型加载、单图 / 批量检测、标注图生成、模型精度评估，
统一输出结构化结果，供各接口复用。
"""
import io
import logging
import os
import threading

import cv2
import numpy as np
from PIL import Image

from config import Config
from ..errors import ServiceError
from ..utils.files import make_temp_path, safe_remove
from ..utils.text import safe_float

logger = logging.getLogger("corn.service.detector")


class DetectorService:
    """封装 YOLO 检测能力的单例服务。"""

    def __init__(self):
        self.model = None
        self._lock = threading.Lock()
        self._device = Config.DEVICE

    # ---------- 生命周期 ----------
    @property
    def ready(self) -> bool:
        return self.model is not None

    def load(self):
        """加载模型（幂等）。"""
        if self.model is not None:
            return
        with self._lock:
            if self.model is not None:
                return
            model_path = Config.resolve_model_path()
            if not model_path:
                raise ServiceError(
                    "未找到 YOLO 模型文件，请在 backend/.env 中配置 YOLO_MODEL_PATH",
                    code=500,
                    http_status=500,
                )
            try:
                from ultralytics import YOLO
            except ImportError as exc:
                raise ServiceError("未安装 ultralytics，请执行 pip install ultralytics") from exc

            import torch

            if not self._device:
                self._device = "0" if torch.cuda.is_available() else "cpu"
            logger.info("加载 YOLO 模型：%s（device=%s）", model_path, self._device)
            self.model = YOLO(model_path)
            logger.info("YOLO 模型加载完成")

    def _require_model(self):
        self.load()
        if self.model is None:
            raise ServiceError("YOLO 模型未加载，请检查服务端配置")

    # ---------- 检测 ----------
    def predict(self, image_path: str, conf: float = Config.DEFAULT_CONF):
        """执行单图检测，返回结构化结果。"""
        self._require_model()
        conf = safe_float(conf)
        try:
            results = self.model.predict(
                source=image_path, conf=conf, imgsz=Config.IMG_SIZE, device=self._device
            )
        except Exception as exc:
            logger.exception("YOLO 预测失败")
            raise ServiceError(f"模型预测失败：{exc}") from exc
        res = results[0]

        counts = {}
        conf_sum = {}
        total = 0
        healthy_count = 0
        if len(res.boxes) > 0:
            for box in res.boxes:
                cls_name = res.names[int(box.cls[0])]
                if self._is_healthy_class(cls_name):
                    healthy_count += 1
                    total += 1
                    continue
                counts[cls_name] = counts.get(cls_name, 0) + 1
                conf_sum[cls_name] = conf_sum.get(cls_name, 0.0) + float(box.conf[0])
                total += 1

        # 各类病害平均置信度（国赛可视化亮点）
        confidences = {
            name: round(conf_sum[name] / count, 4) for name, count in counts.items()
        }

        disease_total = sum(counts.values())
        detect_text = self._build_detect_text(counts, disease_total, healthy_count)
        level, risk = self._evaluate_level(disease_total)
        return {
            "counts": counts,
            "confidences": confidences,
            "total": total,
            "healthy_count": healthy_count,
            "disease_total": disease_total,
            "detect_text": detect_text,
            "level": level,
            "risk": risk,
        }

    def annotate(self, image_path: str, conf: float = Config.DEFAULT_CONF) -> bytes:
        """生成检测标注图，返回 JPEG 字节。"""
        self._require_model()
        conf = safe_float(conf)
        try:
            results = self.model.predict(
                source=image_path, conf=conf, imgsz=Config.IMG_SIZE, device=self._device
            )
            plot = results[0].plot()
            rgb = cv2.cvtColor(plot, cv2.COLOR_BGR2RGB)
            buf = io.BytesIO()
            Image.fromarray(rgb).save(buf, format="JPEG", quality=92)
            return buf.getvalue()
        except Exception as exc:
            logger.exception("标注图生成失败")
            raise ServiceError(f"标注图生成失败：{exc}") from exc

    def batch(self, image_paths, conf: float = Config.DEFAULT_CONF) -> list:
        """批量检测：逐张执行并返回完整结果列表。"""
        self._require_model()
        conf = safe_float(conf)
        summary = []
        for idx, image_path in enumerate(image_paths):
            try:
                detail = self.predict(image_path, conf)
                summary.append({"index": idx, "success": True, **detail})
            except Exception as exc:
                logger.exception("批量检测第 %s 张失败", idx + 1)
                summary.append(
                    {"index": idx, "success": False, "error": str(exc)}
                )
        return summary

    def evaluate(self):
        """运行模型精度评估，返回 mAP 指标。"""
        self._require_model()
        data_yaml = Config.DATA_YAML
        if not os.path.exists(data_yaml):
            raise ServiceError("data.yaml 不存在，无法评估", code=500, http_status=500)
        try:
            metrics = self.model.val(data=data_yaml, split="val", batch=1, device=self._device)
            return {
                "map50": round(self._clean(metrics.box.map50), 4),
                "map50_95": round(self._clean(metrics.box.map), 4),
            }
        except Exception as exc:
            logger.exception("模型评估失败")
            raise ServiceError(f"模型评估失败：{exc}") from exc

    # ---------- 内部工具 ----------
    @staticmethod
    def _clean(val):
        if isinstance(val, (np.integer, np.int64, np.int32)):
            return int(val)
        if isinstance(val, (np.floating, np.float64, np.float32)):
            return float(val)
        return val

    @staticmethod
    def _is_healthy_class(class_name) -> bool:
        """识别模型中的健康类别，避免把健康植株当作轻度病害。"""
        normalized = " ".join(
            str(class_name).replace("_", " ").replace("-", " ").lower().split()
        )
        return normalized in {"healthy", "health", "normal", "健康", "正常", "无病害"} \
            or normalized.startswith("healthy ")

    @staticmethod
    def _build_detect_text(counts: dict, total: int, healthy_count: int = 0) -> str:
        if total == 0:
            if healthy_count:
                return f"检测到健康植株 {healthy_count} 处，未发现玉米病害。"
            return "未检测到玉米病害，植株状态健康。"
        lines = [f"检测到【{name}】: {count} 处" for name, count in counts.items()]
        return "\n".join(lines)

    @staticmethod
    def _evaluate_level(total: int):
        """根据检出数量划分危害等级与风险指数。"""
        if total == 0:
            return "健康", 0
        if total <= 2:
            return "轻度", 30
        if total <= 5:
            return "中度", 60
        return "重度", 90
