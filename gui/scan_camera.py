# ============================================================
#  scan_camera.py — 运行此脚本查看可用摄像头编号
#  用法：python scan_camera.py
# ============================================================
import cv2

print("正在扫描摄像头...")
print("-" * 30)

found = []
for i in range(6):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"  ✓ 摄像头编号 {i} 可用  分辨率: {w}x{h}")
        found.append(i)
        cap.release()
    else:
        print(f"  ✗ 摄像头编号 {i} 不可用")

print("-" * 30)
if found:
    print(f"建议在 config.py 中将 CAMERA_INDEX 设为: {found[-1]}（通常最后一个是USB外接）")
else:
    print("未找到任何摄像头，请检查USB连接")
