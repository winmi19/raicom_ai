# SO-101 从臂 + YOLO 视觉抓取放置：完整技术路线

基于对 LeRobot 代码库的深入分析，以下是完整的技术路线。**核心事实：LeRobot 没有 YOLO、没有手眼标定、没有视觉伺服抓取代码，这些都需要你从零构建。**

---

## 第一阶段：硬件连接与驱动

### 1.1 SO-101 硬件确认

SO-101 和 SO-100 在软件层面**完全相同**（代码中是类型别名）。SO-101 使用 6 个 Feetech STS3215 舵机：

| 电机名 | ID | 关节 |
|--------|----|------|
| `shoulder_pan` | 1 | 肩部旋转 |
| `shoulder_lift` | 2 | 肩部抬升 |
| `elbow_flex` | 3 | 肘部弯曲 |
| `wrist_flex` | 4 | 腕部俯仰 |
| `wrist_roll` | 5 | 腕部旋转 |
| `gripper` | 6 | 夹爪 (0=张开, 100=闭合) |

### 1.2 连接步骤

```bash
# 1. 安装 LeRobot
cd /disk2/lerobot
pip install -e .

# 2. 查找串口（先不插USB，记下已有设备；再插入，看新增的是哪个）
lerobot-find-port
# 典型输出：/dev/tty.usbmodem5A460814411

# 3. 查找相机
lerobot-find-cameras
# 记下相机 index 或 RealSense 序列号

# 4. 设置电机ID（仅新电机需要，一次性的）
lerobot-setup-motors \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodemXXXX

# 5. 标定机械臂（确定各关节零位和运动范围）
lerobot-calibrate \
    --robot.type=so101_follower \
    --robot.port=/dev/tty.usbmodemXXXX \
    --robot.id=my_arm
```

### 1.3 测试连接

```python
from lerobot.robots.so_follower import SO101Follower, SO101FollowerConfig
from lerobot.cameras.opencv.configuration_opencv import OpenCVCameraConfig
import cv2

config = SO101FollowerConfig(
    port="/dev/tty.usbmodemXXXX",
    id="my_arm",
    cameras={"front": OpenCVCameraConfig(index_or_path=0, width=640, height=480, fps=30)},
    use_degrees=True,  # 使用角度制，更直观
)
robot = SO101Follower(config)
robot.connect()

# 读一次观测
obs = robot.get_observation()
print(obs.keys())  # shoulder_pan.pos, shoulder_lift.pos, ..., gripper.pos, front
cv2.imwrite("test.jpg", obs["front"])

robot.disconnect()
```

---

## 第二阶段：架构设计总览

LeRobot 已有从臂驱动层（`SOFollower.send_action()` 接受关节角度），缺失的是中间的"视觉→抓取→动作"智能层。你需要构建以下模块：

```
┌──────────────┐    ┌──────────────────┐    ┌─────────────────────┐
│  YOLO 检测器  │───>│  手眼标定 + 3D定位 │───>│  抓取规划器          │
│ (物体类别+bbox)│    │ (像素→机器人坐标系) │    │ (物体位置→末端位姿)    │
└──────────────┘    └──────────────────┘    └──────────┬──────────┘
                                                       │
                                              ┌────────▼──────────┐
                                              │  逆运动学 (IK)      │
                                              │ (末端位姿→关节角度)  │
                                              └────────┬──────────┘
                                                       │
                                              ┌────────▼──────────┐
                                              │  SO101.send_action │
                                              │ (执行关节角度指令)   │
                                              └───────────────────┘
```

LeRobot 已有的部分：逆运动学 (`robot_kinematic_processor.py` 中的 `InverseKinematicsEEToJoints`，基于 placo) 和 `SO101Follower.send_action()`。

你需要新写的部分：YOLO 检测器、手眼标定、3D 定位、抓取规划器。

---

## 第三阶段：分步实现

### 3.1 安装额外依赖

```bash
pip install ultralytics opencv-python  # YOLO
pip install pyrealsense2              # 如果用 RealSense（推荐，有深度图）
pip install placo                     # 运动学（LeRobot 依赖）
```

### 3.2 手眼标定（Camera-to-Robot Calibration）

这是最关键的缺失环节。**建议使用 RealSense D435 等深度相机**，可以省去单目深度估计的麻烦。

**方案 A：眼在手外（Eye-to-Hand）**——相机固定在三脚架上，拍工作台

标定步骤：
1. 在机械臂末端固定一个 ArUco 标记
2. 移动机械臂到多个位置，记录：末端在机器人基坐标系中的位姿 + 标记在相机中的位姿
3. 用 OpenCV `cv2.calibrateHandEye()` 求解 `T_base_to_camera`

**方案 B：眼在手上（Eye-in-Hand）**——相机装在机械臂末端（更灵活）

标定步骤类似，但求解的是 `T_ee_to_camera`

```python
# 手眼标定的核心代码骨架
import cv2
import numpy as np

# 采集数据：移动机械臂到 N 个不同姿态（N >= 15）
R_base_to_ee = []  # 从机器人正运动学得到的旋转矩阵列表
t_base_to_ee = []  # 平移向量列表
R_cam_to_marker = []  # 从相机看到的 ArUco 标记旋转矩阵
t_cam_to_marker = []  # 平移向量列表

# 求解手眼标定
R_cam_to_base, t_cam_to_base = cv2.calibrateHandEye(
    R_base_to_ee, t_base_to_ee,
    R_cam_to_marker, t_cam_to_marker,
    method=cv2.CALIB_HAND_EYE_TSAI
)
```

### 3.3 物体 3D 定位

**如果用 RealSense（推荐）**：
```python
def get_object_3d_position(color_image, depth_image, yolo_result, camera_matrix,
                           cam_to_base_transform):
    """从 YOLO bbox + 深度图计算物体在机器人基坐标系中的 3D 位置"""
    for box in yolo_result.boxes:
        cls = box.cls  # 类别
        x1, y1, x2, y2 = box.xyxy[0]  # bbox
        cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)

        # 从深度图取中心点深度
        depth = depth_image[cy, cx] / 1000.0  # 毫米→米

        # 像素→相机坐标系（去畸变+内参反投影）
        fx, fy = camera_matrix[0,0], camera_matrix[1,1]
        cx_i, cy_i = camera_matrix[0,2], camera_matrix[1,2]
        x_cam = (cx - cx_i) * depth / fx
        y_cam = (cy - cy_i) * depth / fy
        z_cam = depth

        # 相机坐标系→机器人基坐标系
        point_cam = np.array([x_cam, y_cam, z_cam, 1])
        point_base = cam_to_base_transform @ point_cam

        yield {"class": cls, "position": point_base[:3], "bbox": (x1, y1, x2, y2)}
```

**如果只有普通 USB 相机**（无深度）：
- 需要额外做单目深度估计或假设物体在固定平面上（如桌面高度已知）

### 3.4 YOLO 检测器封装

```python
from ultralytics import YOLO

class ObjectDetector:
    def __init__(self, model_path="yolo11n.pt"):  # 或用 yolov8n.pt
        self.model = YOLO(model_path)

    def detect(self, image, target_classes=None):
        """检测物体，返回过滤后的结果"""
        results = self.model(image)[0]
        detections = []
        for box in results.boxes:
            cls_id = int(box.cls[0])
            cls_name = self.model.names[cls_id]
            if target_classes is None or cls_name in target_classes:
                detections.append({
                    "class": cls_name,
                    "bbox": box.xyxy[0].tolist(),
                    "confidence": float(box.conf[0]),
                })
        return detections
```

### 3.5 抓取规划器 + 主控制循环

```python
class PickAndPlaceController:
    def __init__(self, robot, detector, kinematics, cam_to_base):
        self.robot = robot
        self.detector = detector
        self.kinematics = kinematics  # RobotKinematics 实例
        self.cam_to_base = cam_to_base

    def pick_and_place(self, target_class, place_position):
        """抓取指定类别的物体并放置到目标位置"""
        obs = self.robot.get_observation()
        detections = self.detector.detect(obs["front"])

        # 1. 找到目标物体
        target = next((d for d in detections if d["class"] == target_class), None)
        if target is None:
            print(f"未检测到 {target_class}")
            return False

        # 2. 获取物体 3D 位置（在机器人基坐标系中）
        obj_pos = self.get_3d_position(obs, target)
        if obj_pos is None:
            return False

        # 3. 移动到物体上方（预抓取位置）
        pregrasp_pose = self.compute_pregrasp_pose(obj_pos)
        self.move_to_pose(pregrasp_pose)

        # 4. 下降到抓取位置
        grasp_pose = pregrasp_pose.copy()
        grasp_pose[2, 3] = obj_pos[2]  # Z 降到物体高度
        self.move_to_pose(grasp_pose)

        # 5. 闭合夹爪
        self.robot.send_action({"gripper.pos": 100})  # 闭合

        # 6. 抬起
        lift_pose = grasp_pose.copy()
        lift_pose[2, 3] += 0.15  # 抬 15cm
        self.move_to_pose(lift_pose)

        # 7. 移到放置位置
        place_pose = lift_pose.copy()
        place_pose[0, 3] = place_position[0]
        place_pose[1, 3] = place_position[1]
        self.move_to_pose(place_pose)

        # 8. 下降 + 张开
        place_pose[2, 3] = place_position[2]
        self.move_to_pose(place_pose)
        self.robot.send_action({"gripper.pos": 0})

        return True

    def move_to_pose(self, target_pose_4x4):
        """将末端执行器移动到目标位姿（使用 IK）"""
        obs = self.robot.get_observation()
        current_q = np.array([obs[f"{n}.pos"] for n in self.kinematics.joint_names])
        target_q = self.kinematics.inverse_kinematics(current_q, target_pose_4x4)

        action = {}
        for i, name in enumerate(self.kinematics.joint_names):
            if name != "gripper":
                action[f"{name}.pos"] = float(target_q[i])
        self.robot.send_action(action)
```

---

## 第四阶段：完整执行流程

```
1. 连接机械臂 → robot.connect()
2. 启动相机 → 通过 cameras 配置自动连接
3. 加载 YOLO 模型
4. 执行手眼标定（一次性，结果保存）
5. 主循环：
   a. 相机拍照 → robot.get_observation()
   b. YOLO 检测 → detector.detect(image)
   c. 查找目标物体 → 按类别筛选
   d. 3D 定位 → 深度图/Bbox → 机器人坐标
   e. 计算抓取位姿 → 物体上方 Approach Pose
   f. 逆运动学 → IK 求解关节角
   g. 执行动作 → robot.send_action()
   h. 重复直到任务完成
6. 断开连接 → robot.disconnect()
```

---

## 关键建议

1. **推荐硬件**：Intel RealSense D435（有深度图，省去做单目深度估计的麻烦）
2. **手眼标定用 ArUco**：在机械臂末端贴一个 ArUco 标记，移动 15-20 个姿态，用 `cv2.calibrateHandEye()` 的 TSAI 方法
3. **SO-101 URDF**：从 https://github.com/TheRobotStudio/SO-ARM100/blob/main/Simulation/SO101/so101_new_calib.urdf 下载，用于运动学求解
4. **安全第一**：配置 `max_relative_target` 限制每次动作幅度；先用低速测试；设置急停按键
5. **开发顺序**：先搞定硬件连接+标定 → 再写 YOLO 检测模块 → 再写手眼标定+3D定位 → 最后串联完整抓取流程
