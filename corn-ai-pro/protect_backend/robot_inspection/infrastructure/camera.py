"""ESP32-S3 摄像头 I/O 适配层。"""
import threading
import time
import urllib.request


class ESP32Camera:
    def __init__(self, urls, poll_delay=0.08):
        self.urls = urls
        self.poll_delay = poll_delay
        self.active_url = None
        self.cap = None
        self.capture_mode = False
        self._lock = threading.Lock()
        self._cv2 = None
        self._np = None

    def _libraries(self):
        if self._cv2 is None:
            import cv2
            import numpy as np
            self._cv2, self._np = cv2, np
        return self._cv2, self._np

    @staticmethod
    def _http_ok(url, timeout=3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                resp.read(1)
            return True
        except Exception:
            return False

    def connect(self):
        cv2, _ = self._libraries()
        for url in self.urls:
            if not self._http_ok(url):
                continue
            if url.rstrip("/").endswith("/capture"):
                if self.read_capture(url) is not None:
                    self.active_url, self.capture_mode = url, True
                    return True
                continue
            cap = cv2.VideoCapture(url + ("?dummy=" if "?" not in url else "&dummy=") + str(int(time.time())), cv2.CAP_FFMPEG)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            ok, frame = cap.read()
            if ok and frame is not None:
                with self._lock:
                    if self.cap is not None:
                        self.cap.release()
                    self.cap = cap
                self.active_url, self.capture_mode = url, False
                return True
            cap.release()
        return False

    def read_capture(self, url):
        try:
            cv2, np = self._libraries()
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=2) as resp:
                data = resp.read()
            return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
        except Exception:
            return None

    def read(self):
        if self.capture_mode and self.active_url:
            return self.read_capture(self.active_url)
        with self._lock:
            if self.cap is None:
                return None
            ok, frame = self.cap.read()
            return frame if ok else None

    @property
    def is_online(self):
        return self.active_url is not None

    def resolution(self):
        frame = self.read()
        return (frame.shape[1], frame.shape[0]) if frame is not None else (0, 0)

    def release(self):
        with self._lock:
            if self.cap is not None:
                self.cap.release()
                self.cap = None
        self.active_url = None
