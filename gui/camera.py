# camera.py — ZMQ 订阅版本（从 realsense_image_server 接收图像）
import base64
import json
import threading

import cv2
import numpy as np
import zmq


class Camera:
    def __init__(self, server_address="127.0.0.1", port=5555):
        self._server_address = server_address
        self._port = port
        self._frame = None
        self._lock = threading.Lock()
        self._running = False
        self._thread = None
        self._ctx = None
        self._socket = None

    def start(self):
        print(f"[摄像头] 正在连接 ZMQ 图像服务器 tcp://{self._server_address}:{self._port}...")
        self._ctx = zmq.Context()
        self._socket = self._ctx.socket(zmq.SUB)
        self._socket.setsockopt_string(zmq.SUBSCRIBE, "")
        self._socket.setsockopt(zmq.CONFLATE, True)
        self._socket.setsockopt(zmq.RCVTIMEO, 5000)
        self._socket.connect(f"tcp://{self._server_address}:{self._port}")

        self._running = True
        self._thread = threading.Thread(target=self._read_loop, daemon=True)
        self._thread.start()
        print("[摄像头] ZMQ 订阅启动成功")

    def _read_loop(self):
        while self._running:
            try:
                msg = self._socket.recv_string()
                data = json.loads(msg)
                images = data.get("images", {})
                if not images:
                    continue
                # 取第一个（也是唯一一个）相机图像
                img_b64 = next(iter(images.values()))
                img_bytes = base64.b64decode(img_b64)
                frame = cv2.imdecode(
                    np.frombuffer(img_bytes, np.uint8), cv2.IMREAD_COLOR
                )
                if frame is not None:
                    with self._lock:
                        self._frame = frame
            except Exception:
                continue

    def get_frame(self):
        with self._lock:
            if self._frame is None:
                return None
            return self._frame.copy()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
        if self._socket:
            self._socket.close()
        if self._ctx:
            self._ctx.term()
        print("[摄像头] ZMQ 已断开")

    @property
    def is_opened(self):
        return self._socket is not None
