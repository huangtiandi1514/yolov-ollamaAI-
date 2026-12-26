"""机器人巡检用例：组织摄像头、YOLO、诊断与记录。"""
import threading
import time

from .. import config
from ..infrastructure.camera import ESP32Camera
from ..infrastructure.detector import YoloEngine
from ..infrastructure import repository


class InspectionService:
    def __init__(self):
        self.engine = YoloEngine()
        self.engine.load()
        self.camera = ESP32Camera(config.STREAM_URLS)
        self._lock = threading.RLock()
        self._worker = None
        self._stop = threading.Event()
        self.runtime_error = ""
        self.latest = {"jpeg": None, "raw": None, "detections": [], "fps": 0.0, "time": ""}
        repository.init_db()

    def start(self):
        if self._worker and self._worker.is_alive():
            return
        self._stop.clear()
        self._worker = threading.Thread(target=self._run, name="robot-inspection", daemon=True)
        self._worker.start()

    def _run(self):
        try:
            import cv2
        except Exception as exc:
            self.runtime_error = f"OpenCV 不可用：{exc}"
            return
        fps_count, fps_start = 0, time.time()
        while not self._stop.is_set():
            if not self.camera.is_online:
                try:
                    self.camera.connect()
                except Exception:
                    pass
                self._stop.wait(2)
                continue
            frame = self.camera.read()
            if frame is None:
                self._stop.wait(0.05)
                continue
            detections = self.engine.predict(frame, config.DETECT_CONF) if self.engine.loaded else []
            annotated = self.engine.draw(frame, detections) if self.engine.loaded else frame
            ok, encoded = cv2.imencode(".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 80])
            if not ok:
                continue
            fps_count += 1
            now = time.time()
            with self._lock:
                self.latest.update(jpeg=encoded.tobytes(), raw=frame.copy(), detections=detections,
                                   time=time.strftime("%Y-%m-%d %H:%M:%S"))
                if now - fps_start >= 1:
                    self.latest["fps"] = fps_count / (now - fps_start)
                    fps_count, fps_start = 0, now
            self._stop.wait(0.01)

    def status(self):
        try:
            resolution = self.camera.resolution() if self.camera.is_online else (0, 0)
        except Exception:
            resolution = (0, 0)
        with self._lock:
            fps = round(self.latest["fps"], 1)
        return {"camera": "online" if self.camera.is_online else "offline",
                "model": "loaded" if self.engine.loaded else "not_loaded",
                "device": self.engine.device, "model_error": self.engine.error,
                "runtime_error": self.runtime_error,
                "resolution": list(resolution), "fps": fps, "stream_urls": [],
                "stream_count": len(self.camera.urls)}

    def latest_result(self):
        with self._lock:
            return {"time": self.latest["time"], "fps": round(self.latest["fps"], 1),
                    "count": len(self.latest["detections"]), "detections": list(self.latest["detections"])}

    def frame_snapshot(self):
        with self._lock:
            return self.latest["jpeg"], self.latest["raw"].copy() if self.latest["raw"] is not None else None, list(self.latest["detections"])

    def record(self, advice=""):
        import cv2
        _, raw, detections = self.frame_snapshot()
        if raw is None:
            return None
        top = detections[0] if detections else None
        annotated = self.engine.draw(raw, detections) if self.engine.loaded else raw
        stamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"record_{stamp}.jpg"
        config.IMAGE_DIR.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(config.IMAGE_DIR / filename), annotated)
        class_name = top["class"] if top else "未检测到病害"
        confidence = top["confidence"] if top else 0.0
        bbox = top["bbox"] if top else []
        rid, inspection_no = repository.add_record(class_name, confidence, bbox, f"record_images/{filename}", advice)
        return {"success": True, "id": rid, "inspection_no": inspection_no,
                "class": class_name, "confidence": confidence, "bbox": bbox,
                "image": f"/api/robot/record_image/{filename}"}


_service = None
_service_lock = threading.Lock()


def get_service():
    global _service
    with _service_lock:
        if _service is None:
            _service = InspectionService()
        return _service
