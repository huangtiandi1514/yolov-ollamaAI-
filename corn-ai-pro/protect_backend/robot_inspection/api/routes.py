"""机器人巡检 HTTP 接口层；所有 API 使用 /api/robot 前缀。"""
import time
from pathlib import Path

from flask import Blueprint, Response, jsonify, request, send_from_directory

from .. import config
from ..infrastructure import repository
from ..services.advice import get_ai_advice
from ..services.inspection import get_service

robot_api = Blueprint("robot_inspection", __name__)


@robot_api.get("/robot")
def console():
    return send_from_directory(str(config.STATIC_DIR), "index.html")


@robot_api.get("/robot/static/<path:filename>")
def static_files(filename):
    return send_from_directory(str(config.STATIC_DIR), filename)


@robot_api.get("/api/robot/status")
def status():
    return jsonify(get_service().status())


@robot_api.post("/api/robot/detect")
def detect_upload():
    service = get_service()
    if not service.engine.loaded:
        return jsonify({"success": False, "error": service.engine.error or "模型未加载"}), 503
    file = request.files.get("file") or request.files.get("image")
    data = file.read() if file else request.get_data()
    if not data:
        return jsonify({"success": False, "error": "未接收到图片"}), 400
    try:
        import cv2
        import numpy as np
        frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    except Exception as exc:
        return jsonify({"success": False, "error": f"图像处理依赖不可用：{exc}"}), 503
    if frame is None:
        return jsonify({"success": False, "error": "图片解码失败"}), 400
    try:
        conf = min(0.95, max(0.05, float(request.form.get("conf", config.DETECT_CONF))))
    except (TypeError, ValueError):
        conf = config.DETECT_CONF
    detections = service.engine.predict(frame, conf=conf)
    top = detections[0] if detections else None
    return jsonify({"success": True, "count": len(detections),
                    "class": top["class"] if top else None,
                    "confidence": top["confidence"] if top else None,
                    "bbox": top["bbox"] if top else None, "detections": detections})


@robot_api.get("/api/robot/video_feed")
def video_feed():
    service = get_service()
    service.start()

    def generate():
        while True:
            jpg, _, _ = service.frame_snapshot()
            if jpg is None:
                try:
                    import cv2
                    import numpy as np
                    frame = np.zeros((480, 640, 3), dtype=np.uint8)
                    frame[:] = (18, 22, 30)
                    cv2.putText(frame, "ESP32-S3 offline / waiting for camera", (28, 235),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 150), 2, cv2.LINE_AA)
                    ok, buf = cv2.imencode(".jpg", frame)
                    jpg = buf.tobytes() if ok else b""
                except Exception:
                    jpg = b""
            yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg + b"\r\n"
            time.sleep(0.08)

    return Response(generate(), mimetype="multipart/x-mixed-replace; boundary=frame")


@robot_api.get("/api/robot/latest")
def latest():
    return jsonify(get_service().latest_result())


@robot_api.post("/api/robot/ai_advice")
def ai_advice():
    body = request.get_json(silent=True) or {}
    class_name = str(body.get("class_name") or "未知病害")[:100]
    try:
        confidence = min(1.0, max(0.0, float(body.get("confidence", 0))))
    except (TypeError, ValueError):
        confidence = 0.0
    return jsonify({"advice": get_ai_advice(class_name, confidence), "model": config.OLLAMA_MODEL})


@robot_api.get("/api/robot/records")
def records():
    return jsonify({"records": repository.get_records(limit=50)})


@robot_api.post("/api/robot/record")
def record():
    body = request.get_json(silent=True) or {}
    result = get_service().record(str(body.get("advice", ""))[:2000])
    if result is None:
        return jsonify({"success": False, "error": "暂无画面，请确认摄像头在线"}), 400
    return jsonify(result)


@robot_api.get("/api/robot/record_image/<path:filename>")
def record_image(filename):
    return send_from_directory(str(config.IMAGE_DIR), Path(filename).name)


def register_robot_module(app):
    """把机器人扩展挂载到已创建的 corn-ai-pro Flask 应用。"""
    app.register_blueprint(robot_api)
    get_service().start()
