# LeRobot 目录架构详解

`LeRobot` 是 HuggingFace 团队开发的机器人学习框架，提供数据采集、训练、评估的完整流水线。以下是对整个仓库的详细分析。

---

## 1. 顶层目录结构

| 路径 | 功能 |
|---|---|
| `src/lerobot/` | **核心源码**，所有功能模块 |
| `tests/` | 测试代码，覆盖 robots/cameras/motors/policies/datasets 等 |
| `examples/` | 使用示例（数据集录制、模型推理、遥操作等） |
| `docs/` | 文档源代码 |
| `docker/` | Docker 镜像构建 |
| `benchmarks/` | 视频场景 benchmark |
| `media/` | README 等媒体资源 |
| `pyproject.toml` / `setup.py` | 包构建配置 |
| `Makefile` | 常用命令快捷方式 |

---

## 2. `src/lerobot/` 核心源码模块

### 2.1 `cameras/` — 相机抽象层

| 文件 | 功能 |
|---|---|
| `camera.py` | 相机**抽象基类** `Camera`，定义 `connect()` / `read()` / `async_read()` / `read_latest()` / `disconnect()` 接口 |
| `configs.py` | 相机配置基类 `CameraConfig`，定义 `fps` / `width` / `height` 及颜色模式 `ColorMode` (RGB/BGR)、旋转 `Cv2Rotation` |
| `utils.py` | `make_cameras_from_configs()` 工厂函数，根据配置创建相机实例 |
| `opencv/` | **OpenCV 相机**实现，支持 USB 摄像头，通过 `index_or_path` 标识设备 |
| `realsense/` | **Intel RealSense** 相机实现，通过序列号标识，支持深度图 (`read_depth()`) 和后台线程异步读取 |
| `zmq/` | **ZMQ 网络相机**，通过 ZMQ 协议远程获取图像 |
| `reachy2_camera/` | Reachy2 机器人内置相机 |

**关键点**：相机模块**只负责图像采集**，没有内参/外参标定功能。

### 2.2 `robots/` — 机器人抽象层

| 文件 | 功能 |
|---|---|
| `robot.py` | 机器人**抽象基类** `Robot`，定义核心接口 |
| `config.py` | 机器人配置基类 `RobotConfig` |

核心抽象接口：
- `connect()` / `disconnect()` — 连接/断开
- `calibrate()` — **电机标定**（零点/偏移校准）
- `get_observation()` — 获取观测（关节角+相机图像）
- `send_action()` — 发送动作指令
- `observation_features` / `action_features` — 声明观测/动作空间

支持的机器人（每个子目录一个实现）：
- `so_follower/` — SO-100/101 单臂
- `bi_so_follower/` — SO-100 双臂
- `koch_follower/` — Koch 臂
- `openarm_follower/` / `bi_openarm_follower/` — OpenArm 单/双臂
- `omx_follower/` — OpenManipulator-X
- `lekiwi/` — LeKiwi 移动机器人
- `hope_jr/` — HOPE Jr 机器人
- `reachy2/` — Reachy2 机器人（双臂+头）
- `unitree_g1/` — 宇树 G1 人形机器人
- `earthrover_mini_plus/` — EarthRover 移动机器人

### 2.3 `teleoperators/` — 遥操作设备

| 文件 | 功能 |
|---|---|
| `teleoperator.py` | 遥操作设备**抽象基类**，接口与 Robot 类似 |
| `config.py` | 配置基类 |

支持的主端（leader）设备：
- `so_leader/` / `bi_so_leader/` — SO-100 主臂
- `koch_leader/` — Koch 主臂
- `openarm_leader/` / `bi_openarm_leader/` — OpenArm 主臂
- `omx_leader/` — OMX 主臂
- `phone/` — **手机遥操作**（通过手机 IMU+触屏控制机器人）
- `gamepad/` — 游戏手柄
- `keyboard/` — 键盘
- `homunculus/` — Homunculus 手套+外骨骼
- `unitree_g1/` — 宇树 G1 外骨骼
- `reachy2_teleoperator/` — Reachy2 遥操作

### 2.4 `motors/` — 电机驱动层

| 文件 | 功能 |
|---|---|
| `motors_bus.py` | 电机总线抽象基类 `MotorsBus`，管理一组电机的读写，包含 `MotorCalibration` 数据结构（零点偏移/方向） |
| `dynamixel/` | Dynamixel 舵机驱动 |
| `feetech/` | Feetech 舵机驱动（SO-100/101 使用） |
| `damiao/` | 达妙电机驱动 |
| `calibration_gui.py` | **PyGame 图形化标定界面**，用于手动校准舵机零点 |

`MotorCalibration` 数据结构：
```python
@dataclass
class MotorCalibration:
    offset: float       # 零点偏移量
    direction: int      # 旋转方向 (+1/-1)
    homing_offset: float
```

### 2.5 `datasets/` — 数据集系统

LeRobot 的核心数据集格式是 LeRobotDataset v3.0，基于 HuggingFace `datasets` 库，支持：
- 流式加载大容量数据
- 视频编码（AV1/H264/H265）
- 数据统计归一化（均值和标准差）
- 数据集拆分/合并/编辑
- 上传到 HuggingFace Hub

关键文件：`lerobot_dataset.py`, `dataset_tools.py`, `video_utils.py`, `compute_stats.py`, `aggregate.py`

### 2.6 `policies/` — 策略模型

支持的算法：

| 子目录 | 算法 | 说明 |
|---|---|---|
| `act/` | ACT (Action Chunking Transformer) | 模仿学习经典算法 |
| `diffusion/` | Diffusion Policy | 扩散策略 |
| `tdmpc/` | TD-MPC | 基于模型的 RL |
| `vqbet/` | VQ-BeT | 基于 VQ-VAE 的行为克隆 |
| `pi0/` / `pi05/` / `pi0_fast/` | π₀ (Physical Intelligence) | PI 的通用操作模型 |
| `groot/` | GR00T | NVIDIA 机器人基础模型 |
| `smolvla/` | SmolVLA | 小型视觉-语言-动作模型 |
| `xvla/` | XVLA | |
| `sarm/` | SARM | |
| `rtc/` | RTC | 实时纠正策略 |
| `sac/` | SAC | 强化学习算法 |
| `wall_x/` | Wall-X | |

### 2.7 `processor/` — 数据处理流水线

数据在机器人观测 ↔ 策略输入/输出之间流转的处理层：

| 文件 | 功能 |
|---|---|
| `pipeline.py` | 核心流水线框架 — `DataProcessorPipeline` 类，链式执行多个 `ProcessorStep` |
| `normalize_processor.py` | 数据归一化/反归一化 |
| `tokenizer_processor.py` | 动作 Tokenizer（离散化动作） |
| `hil_processor.py` | 人机交互处理（干预动作、奖励分类、图像裁剪缩放） |
| `observation_processor.py` | 观测基本处理 |
| `delta_action_processor.py` | 增量动作映射 |
| `device_processor.py` | CPU/GPU 设备迁移 |
| `rename_processor.py` | 键名重命名 |
| `policy_robot_bridge.py` | 策略动作 ↔ 机器人动作转换 |
| `converters.py` | 批次 ↔ 单步转换 |

### 2.8 `scripts/` — 命令行工具

| 脚本 | 功能 |
|---|---|
| `lerobot_record.py` | **录制数据集** — 通过遥操作或策略驱动机器人并记录数据 |
| `lerobot_replay.py` | **回放数据集** — 将录制的动作重新在机器人上执行 |
| `lerobot_train.py` | **训练策略** — 从数据集训练模型 |
| `lerobot_eval.py` | **评估策略** — 评估训练好的模型 |
| `lerobot_calibrate.py` | **标定机器人/遥操作设备** — 执行电机零点校准 |
| `lerobot_teleoperate.py` | **遥操作** — 主从控制（不录制） |
| `lerobot_find_cameras.py` | **查找相机** — 检测系统中的 OpenCV/RealSense 相机并拍照 |
| `lerobot_find_joint_limits.py` | **查找关节限位** |
| `lerobot_find_port.py` | **查找串口** |
| `lerobot_setup_can.py` | **配置 CAN 总线** |
| `lerobot_setup_motors.py` | **配置电机参数** |
| `lerobot_edit_dataset.py` | **编辑数据集** — 删除/拆分/合并数据集 |
| `lerobot_dataset_viz.py` | **可视化数据集** |
| `lerobot_imgtransform_viz.py` | **可视化图像变换** |
| `lerobot_info.py` | **显示系统信息** |

### 2.9 其他模块

| 目录 | 功能 |
|---|---|
| `configs/` | 训练/评估/策略配置的数据类定义 |
| `rl/` | 强化学习相关（环境交互、奖励计算） |
| `envs/` | Gym 环境（Aloha, PushT） |
| `transport/` | 网络传输层（ZMQ 等） |
| `async_inference/` | 异步推理支持 |
| `utils/` | 工具函数（常量、错误处理、Hub 交互） |

---

## 3. 手眼标定 (Hand-Eye Calibration) API 分析

**结论：LeRobot 目前没有手眼标定 API。**

详细分析如下：

1. **`lerobot_calibrate.py`** 中的 "calibrate" 指的是**电机/舵机零点标定**（homing offset），不是相机-机器人坐标系之间的手眼标定。它调用的是 `Robot.calibrate()` 或 `Teleoperator.calibrate()` 方法，只会确定每个电机的零位偏移和转动方向。

2. **`calibration_gui.py`** 是一个 PyGame 图形界面，用于**手动调整舵机零点**（拖动滑块到机械零位），与相机无关。

3. **`MotorCalibration`** 数据结构只包含 `offset`、`direction`、`homing_offset`，没有任何 `extrinsic`、`T_cam_to_base` 等相机外参字段。

4. **唯一的 `camera_extrinsics` 引用**出现在 `examples/port_datasets/port_droid.py` 中——这是在**从 DROID 数据集迁移数据时**保留的外参信息（以 `[x, y, z, roll, pitch, yaw]` 格式存储在数据集特征中），但 LeRobot **没有提供计算或使用这些外参的工具**。

5. 相机模块 (`cameras/`) **纯粹是图像采集层**，不包含任何内参 (`K`, `dist_coeffs`) 或外参估计功能。

**如果需要手眼标定功能**，你需要自行实现或用第三方库（如 OpenCV 的 `cv2.calibrateHandEye()`），需要：
- 先标定相机内参（棋盘格/ChArUco 标定板）
- 采集多组机器人末端位姿 + 标定板在相机中的位姿
- 调用 Tsai/Park/Horaud 等方法求解 `T_base_to_camera`
