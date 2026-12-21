# ============================================================
#  model.py — YOLOv11 推理模块
#  换模型只需修改 config.py 中的 MODEL_PATH，此文件不用改
# ============================================================
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from ultralytics import YOLO
from config import (
    MODEL_PATH, CONFIDENCE_THRESHOLD, IOU_THRESHOLD,
    DEVICE, CLASS_NAMES, CLASS_COLORS
)

# 中文字体（改路径为系统存在的字体文件）
_CJK_FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"


class MedicalWasteDetector:
    def __init__(self):
        print(f"[模型] 加载中: {MODEL_PATH}")
        self.model = YOLO(MODEL_PATH)
        self.model.to(DEVICE)
        print(f"[模型] 加载完成，运行设备: {DEVICE}")

    def infer(self, frame: np.ndarray) -> tuple[np.ndarray, list[dict]]:
        """
        对单帧图像进行推理。

        Args:
            frame: OpenCV BGR 格式的 numpy 数组

        Returns:
            annotated_frame: 画好检测框的图像
            detections: 检测结果列表，每项包含：
                {
                    "class_name": "针筒",
                    "confidence": 0.92,
                    "box": [x1, y1, x2, y2],   # 像素坐标
                    "center": [cx, cy],          # 中心点坐标
                }
        """
        results = self.model(
            frame,
            conf=CONFIDENCE_THRESHOLD,
            iou=IOU_THRESHOLD,
            device=DEVICE,
            verbose=False
        )

        detections = []
        annotated_frame = frame.copy()
        label_overlays = []  # 收集待绘制的文本标签

        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])

                if cls_id < len(CLASS_NAMES):
                    class_name = CLASS_NAMES[cls_id]
                else:
                    class_name = result.names.get(cls_id, f"类别{cls_id}")

                cx = (x1 + x2) // 2
                cy = (y1 + y2) // 2

                detections.append({
                    "class_name": class_name,
                    "confidence": round(conf, 4),
                    "box": [x1, y1, x2, y2],
                    "center": [cx, cy],
                })

                # ── cv2 画框 + 中心点 ──
                color_bgr = CLASS_COLORS.get(class_name, (200, 200, 200))
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color_bgr, 2)
                cv2.circle(annotated_frame, (cx, cy), 4, color_bgr, -1)

                # 收集标签信息，稍后用 PIL 画中文
                label = f"{class_name} {conf:.0%}"
                # BGR → RGB（PIL 用 RGB）
                color_rgb = (color_bgr[2], color_bgr[1], color_bgr[0])
                label_overlays.append({
                    "label": label,
                    "pos": (x1, y1 - 6),
                    "color": color_rgb,
                })

        # ── PIL 绘制中文标签 ──
        if label_overlays:
            img_pil = Image.fromarray(annotated_frame[:, :, ::-1])  # BGR → RGB PIL
            draw = ImageDraw.Draw(img_pil)
            try:
                font = ImageFont.truetype(_CJK_FONT_PATH, 20)
            except Exception:
                font = ImageFont.load_default()

            for lo in label_overlays:
                x, y = lo["pos"]
                text = lo["label"]
                color = lo["color"]

                bbox = draw.textbbox((0, 0), text, font=font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                label_y = max(0, y - th - 4)

                # 标签背景
                draw.rectangle(
                    [x, label_y, x + tw + 6, label_y + th + 6],
                    fill=color,
                )
                # 标签文字（白色）
                draw.text((x + 3, label_y + 2), text, fill=(255, 255, 255), font=font)

            annotated_frame = np.array(img_pil)[:, :, ::-1]  # RGB → BGR

        return annotated_frame, detections
