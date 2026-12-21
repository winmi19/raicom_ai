```
cd /disk2/lerobot/
conda activate lerobot
```


终端一：启动相机
```
python gui/realsense_image_server.py       --serial 352122273923       --camera_name front       --width 640 --height 480 --fps 30       --port 5555

```


终端二：gui
```
cd gui
python main.py
```

http://127.0.0.1:8000/


222加入路端相机之后
```
python gui/realsense_image_server.py       --serial 352122273923       --camera_name front       --width 640 --height 480 --fps 15       --port 5555
```




终端三：机械臂
```
lerobot-record \
  --robot.type=so101_follower \
  --robot.port=/dev/ttyACM0 \
  --robot.cameras='{"front":{"type":"zmq","server_address":"127.0.0.1","port":5555,"camera_name":"front","width":640,"height":480,"fps":30}}' \
  --robot.id=my_awesome_follower_arm \
  --display_data=false \
  --dataset.repo_id=xwm/eval_sort_trash11 \
  --dataset.single_task="pick and place the tetris block" \
  --policy.path=/home/xuwenmin/disk2/lerobot/outputs/train/both_sort1_smal/checkpoints/020000/pretrained_model
```


```
lerobot-record \
    --robot.type=so101_follower \
    --robot.port=/dev/ttyACM0 \
    --robot.cameras='{"front":{"type":"zmq","server_address":"127.0.0.1","port":5555,"camera_name":"front","width":640,"height":480,"fps":30}}' \
    --robot.id=my_awesome_follower_arm \
    --display_data=false \
    --dataset.repo_id=xwm/eval_sort_trash11 \
    --dataset.single_task="pick and place the tetris block" \
    --policy.path=/home/xuwenmin/disk2/lerobot/outputs/train/both_sort1_smal/checkpoints/020000/pretrained_model
```

22222  加入旁路摄像头后
```
lerobot-record \
  --robot.type=so101_follower \
  --robot.port=/dev/ttyACM0 \
  --robot.cameras='{"front":{"type":"zmq","server_address":"127.0.0.1","port":5555,"camera_name":"front","width":640,"height":480,"fps":15},"side":{"type":"opencv","index_or_path":8,"width":1344,"height":376,"fps":15}}' \
  --robot.id=my_awesome_follower_arm \
  --display_data=false \
  --dataset.repo_id=xwm/eval_sort_trash2 \
  --dataset.episode_time_s=180 \
  --dataset.single_task="pick and place the rubbish" \
  --policy.path=/home/xuwenmin/disk2/lerobot/outputs/train/sort_trash_smolvla67/checkpoints/020000/pretrained_model
```

Calibration saved to /home/xuwenmin/.cache/huggingface/lerobot/calibration/robots/so_follower/my_awesome_follower_arm.json


## 单纯机械臂启动


```
lerobot-record \
  --robot.type=so101_follower \
  --robot.port=/dev/ttyACM0 \
  --robot.cameras='{"front": {"type": "intelrealsense", "serial_number_or_name": "352122273923", "width": 640, "height": 480, "fps": 15}, "side": {"type": "opencv", "index_or_path": 8, "width": 1344, "height": 376, "fps": 15}}' \
  --robot.id=my_awesome_follower_arm \
  --display_data=false \
  --dataset.repo_id=xwm/eval_sort_trash2 \
  --dataset.episode_time_s=180 \
  --dataset.single_task="pick and place the rubbish" \
  --policy.path=/home/xuwenmin/disk2/lerobot/outputs/train/sort_trash_smolvla67/checkpoints/020000/pretrained_model
```
# 医疗废物智能分拣系统 — 技术总览

## 硬件清单

| 设备 | 型号/标识 | 连接 | 备注 |
|------|-----------|------|------|
| 执行臂 | SO-ARM101 Follower | `/dev/ttyACM0` | 6DOF, STS3215 舵机 |
| 主臂 | SO-ARM101 Leader | `/dev/ttyACM1` | 遥操作采数据用 |
| 腕部相机 | RealSense D405 (SN: 352122273923) | USB 3.0 | 640x480@15fps |
| 全局相机 | ZED 双目 | USB 3.0 `/dev/video2` | 1344x376@15fps |
| GPU | RTX 3050 | - | 推理 + 训练 |

D405 和 ZED 共用同一个 USB 3.0 Hub，两路都降到 15fps 才不丢帧。

---

## 模块架构

```
+---------------------------------------------------------------------+
|                         相机图像发布服务                              |
|  multi_camera_server.py                                             |
|  - D405: pyrealsense2 SDK, RGB8, 640x480@15, JPEG→base64            |
|  - ZED: OpenCV V4L2, YUYV, 1344x376@15, JPEG→base64                |
|  - ZMQ PUB tcp://*:5555, 单帧含两路图像                              |
+---------------------------------------------------------------------+
                |                          |
          ZMQ SUB                    ZMQ SUB
                |                          |
                v                          v
+------------------------------+  +-----------------------------------+
|          GUI 进程             |  |        LeRobot 控制进程            |
|------------------------------|  |-----------------------------------|
| main.py (FastAPI)            |  | lerobot-record                    |
|                              |  |                                   |
| camera.py → ZMQ SUB → BGR    |  | ZMQCamera ×2 → 订阅双路图          |
| model.py → YOLOv11 (best.pt) |  | 策略网络 → 端到端推理动作块          |
|                              |  | 串口下发关节指令 → /dev/ttyACM0     |
| Web UI ← WebSocket 推流      |  | 编码器回传关节状态 → 闭环修正         |
| ← http://localhost:8000       |  |                                   |
+------------------------------+  +-----------------------------------+
          |                                    |
          v                                    v
    浏览器展示                          SO101 Follower 物理执行
  (实时画面+检测框+标签)               (抓取→移动→投放)
```

---

## 节点拓扑

```
[USB D405] ─┐
            ├─ multi_camera_server.py ── ZMQ PUB :5555
[USB ZED ] ─┘                                  │
                              ┌─────────────────┴──────────────────┐
                              │                                    │
                         ZMQ SUB                             ZMQ SUB
                              │                                    │
                              v                                    v
                    GUI 进程 (main.py)                  LeRobot 进程 (lerobot-record)
                    - YOLO 检测                          - ACT/SmolVLA 策略网络
                    - WebSocket 推流                     - 订阅 front(D405) + side(ZED)
                    - FastAPI REST                      - 读关节状态 → 推动作块
                              │                                    │
                              v                                    v
                        localhost:8000                    /dev/ttyACM0 → SO101 舵机
                        浏览器 Web UI                                 │
                                                                     v
                                                          编码器反馈 → 策略网络
                                                                  (闭环)
```

串口线独立，不经过 ZMQ：
```
Leader 臂 (/dev/ttyACM1) → lerobot-record (遥操作模式, teleop输入)
```

---

## 操作流程

### 一、数据采集（主从臂遥操作）

```
1. 启动相机服务      python multi_camera_server.py ...
2. 启动 lerobot-record (采集模式, 不加载policy)
                    cameras: intelrealsense(D405) + opencv(ZED)
                    teleop: so101_leader@/dev/ttyACM1
3. 人手持 Leader 臂  做完整分拣动作
                    Follower 臂实时同步
4. 系统自动记录      双路图 + 六轴关节状态 → dataset
5. 重复             每条轨迹 12s 操作 + 10s 复位
                    目标 200+ 条 (已采 ~100)
```

数据流：`Leader(人) → serial → Follower(同步) → 记录{image, state}`

### 二、策略训练

```
采集的 dataset → LeRobot 训练脚本 → SmolVLA/ACT 权重
最后存在: outputs/train/both_sort1_smal/checkpoints/020000/pretrained_model
```

### 三、自动分拣（策略推理）

```
1. 启动相机服务      python multi_camera_server.py ...
2. 启动 GUI          python main.py → 浏览器确认画面正常
3. 启动 lerobot-record (推理模式, 加载policy)
                    cameras: zmq ×2 (D405+ZED)
                    policy.path = pretrained_model
4. 废物放工作台      YOLO 检测 → Web UI 显示
                    策略网络推理 → 机械臂自动抓取投放
```

数据流：`Cameras → ZMQ → [GUI展示 + 策略推理] → serial → SO101 抓取投放`

### 四、仅展示模式（无机械臂）

```
1. 启动相机服务       python realsense_image_server.py ...
2. 启动 GUI           python main.py → 浏览器查看
```

适用于调试检测模型、评审展示。

---

## 关键文件索引

| 文件 | 作用 |
|------|------|
| `gui/main.py` | FastAPI 后端 + WebSocket 推流 |
| `gui/model.py` | YOLOv11 推理封装（PIL 中文标签） |
| `gui/camera.py` | ZMQ SUB 订阅相机图像 |
| `gui/config.py` | 模型路径、类别名、阈值、颜色 |
| `gui/best.pt` | 自训 YOLO 权重（3类） |
| `gui/multi_camera_server.py` | 双相机 ZMQ 发布服务 |
| `gui/realsense_image_server.py` | 单 D405 ZMQ 发布服务 |
| `src/lerobot/cameras/zmq/` | LeRobot 内置 ZMQ 相机（服务端/客户端） |
| `src/lerobot/robots/so_follower/` | SO101 机器人驱动 |
| `src/lerobot/scripts/lerobot_record.py` | 录制/推理入口 |

---

## 常见问题速查

| 问题 | 原因 | 解决 |
|------|------|------|
| 相机打开失败 / timeout | USB 带宽不够（两路 30fps 抢 Hub） | 降到 15fps |
| `select() timeout` | 同上 | 同上 |
| GUI 标签显示 `?????` | OpenCV 不支持中文 | 已改用 PIL+Noto字体 |
| 标签名反了（棉球↔安瓿瓶） | config.py CLASS_NAMES 顺序与模型不一致 | 对齐模型 cls_id 顺序 |
| 录制时 D405 和 ZED 冲突 | 两进程抢同一 USB 设备 | 走 ZMQ 图像服务器，硬件独占 |
| 主臂不动 / 没反应 | 串口端口不对 | 确认 `/dev/ttyACM1` 存在且 udev 有权限 |
