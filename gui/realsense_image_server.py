#!/usr/bin/env python
"""
RealSense D405 图像发布服务器 — 独占相机硬件，通过 ZMQ PUB 广播 JPEG 帧。
协议兼容 LeRobot ImageServer，可用 ZMQCamera 直接订阅。

启动示例:
  python realsense_image_server.py \
      --serial 352122273923 \
      --camera_name front \
      --width 640 --height 480 --fps 30 \
      --port 5555
"""

import argparse
import base64
import json
import time
from collections import deque

import cv2
import numpy as np
import zmq
import pyrealsense2 as rs


def encode_image(image: np.ndarray, quality: int = 80) -> str:
    """RGB 图像编码为 base64 JPEG 字符串"""
    _, buf = cv2.imencode(".jpg", image, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    return base64.b64encode(buf).decode("utf-8")


def main():
    parser = argparse.ArgumentParser(description="RealSense ZMQ Image Server")
    parser.add_argument("--serial", required=True, help="RealSense 序列号")
    parser.add_argument("--camera_name", default="front", help="相机名称（用于 ZMQ 消息 key）")
    parser.add_argument("--width", type=int, default=640)
    parser.add_argument("--height", type=int, default=480)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--port", type=int, default=5555)
    parser.add_argument("--quality", type=int, default=80, help="JPEG 质量 (1-100)")
    args = parser.parse_args()

    # ── 初始化 RealSense ──
    print(f"[Server] 正在连接 RealSense (SN: {args.serial})...")
    pipeline = rs.pipeline()
    config = rs.config()
    config.enable_device(args.serial)
    config.enable_stream(
        rs.stream.color, args.width, args.height, rs.format.rgb8, args.fps
    )
    pipeline.start(config)
    print(f"[Server] RealSense 启动成功: {args.width}x{args.height} @ {args.fps}fps")

    # ── 初始化 ZMQ PUB ──
    ctx = zmq.Context()
    socket = ctx.socket(zmq.PUB)
    socket.setsockopt(zmq.SNDHWM, 20)
    socket.setsockopt(zmq.LINGER, 0)
    socket.bind(f"tcp://*:{args.port}")
    print(f"[Server] ZMQ PUB 已绑定 tcp://*:{args.port}, camera_name={args.camera_name}")

    # ── 主循环 ──
    frame_times = deque(maxlen=60)
    frame_count = 0

    try:
        while True:
            t0 = time.time()

            frames = pipeline.wait_for_frames(timeout_ms=5000)
            color_frame = frames.get_color_frame()
            if not color_frame:
                continue

            img_rgb = np.asanyarray(color_frame.get_data())  # RGB
            img_bgr = img_rgb[:, :, ::-1]  # RGB → BGR (JPEG 编解码在 BGR 空间保持颜色正确)

            message = {
                "timestamps": {args.camera_name: time.time()},
                "images": {args.camera_name: encode_image(img_bgr, args.quality)},
            }

            try:
                socket.send_string(json.dumps(message), zmq.NOBLOCK)
            except zmq.Again:
                pass  # 缓冲区满则丢帧

            frame_count += 1
            frame_times.append(time.time() - t0)

            if frame_count % 60 == 0:
                avg_fps = len(frame_times) / sum(frame_times) if frame_times else 0
                print(f"[Server] 已发送 {frame_count} 帧, 实际 FPS: {avg_fps:.1f}")

            sleep_t = (1.0 / args.fps) - (time.time() - t0)
            if sleep_t > 0:
                time.sleep(sleep_t)

    except KeyboardInterrupt:
        print("\n[Server] 正在关闭...")
    finally:
        pipeline.stop()
        socket.close()
        ctx.term()
        print("[Server] 已关闭")


if __name__ == "__main__":
    main()
