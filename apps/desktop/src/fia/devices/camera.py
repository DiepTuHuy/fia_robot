"""Phát hiện khuôn mặt từ webcam."""
import sys
import threading
import time

import cv2

from fia.log import log

LOST_FACE_SECONDS = 2.0
BACKENDS = {"win32": cv2.CAP_DSHOW, "darwin": cv2.CAP_AVFOUNDATION}


class FaceCamera:
    def __init__(self):
        self.face_detected = False
        self._running = False
        self._thread = None

    def start(self):
        # Mở camera ở luồng chính: macOS cần vậy để hỏi quyền truy cập
        capture = cv2.VideoCapture(0, BACKENDS.get(sys.platform, cv2.CAP_ANY))
        if not capture.isOpened():
            log("CAMERA", "Không mở được camera. Fia vẫn chạy nhưng không thấy khuôn mặt.")
            return
        self._running = True
        self._thread = threading.Thread(target=self._run, args=(capture,), daemon=True)
        self._thread.start()

    def _run(self, capture):
        cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        last_seen = 0.0
        while self._running:
            ok, frame = capture.read()
            if ok:
                gray = cv2.cvtColor(cv2.resize(frame, (320, 240)), cv2.COLOR_BGR2GRAY)
                if len(cascade.detectMultiScale(gray, 1.3, 5)) > 0:
                    last_seen = time.monotonic()
                    self.face_detected = True
            if time.monotonic() - last_seen > LOST_FACE_SECONDS:
                self.face_detected = False
            time.sleep(0.05)
        capture.release()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
