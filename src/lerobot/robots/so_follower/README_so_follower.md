# SO Follower 目录说明与夹取测试

这份文档只说明当前目录下文件的作用，以及如何跑通一个夹爪夹取 demo 来做负载测试。

## 文件作用

- `__init__.py`：对外导出本目录的配置类和机器人类。
- `config_so_follower.py`：机器人配置定义，包含串口、校准、相机、相对位移限幅等参数；注册了 `so100_follower` 和 `so101_follower`。
- `so_follower.py`：底层机械臂驱动实现。负责连接电机总线、校准、读关节、发关节目标位置、断开连接。
- `robot_kinematic_processor.py`：运动学处理器，主要给上层策略、遥操作、数据处理用，不是最底层驱动。
- `manual_jog_so_follower.py`：终端键盘点动脚本，适合首次上电、校准后手动挪到初始位姿。
- `small_bottle_grasp_demo.py`：推荐的夹取 demo。默认 dry-run；加 `--execute` 才会真正驱动机械臂。动作幅度很小，适合抓小物体和做轻量负载测试。
- `decision_action_demo.py`：颜色识别到固定动作序列的演示脚本。更偏流程展示，不如 `small_bottle_grasp_demo.py` 适合直接做夹取测试。
- `ai视觉赛道.pdf`：赛题/设备背景文档。

## 跑通前提

1. 机械臂已接好电源和串口线。
2. 你知道实际串口名，例如 `/dev/ttyACM0` 或 `/dev/ttyUSB0`。
3. 电机 ID、波特率、校准都已经正确；如果不确定，先走一次 setup 和 calibration。
4. 运行时建议先设置 `PYTHONPATH=/disk2/lerobot/src`，保证能导入 `lerobot` 包。

## 首次上手顺序

### 1. 确认电机配置

如果你还没给电机写过 ID 或波特率，先做电机设置。

```bash
PYTHONPATH=/disk2/lerobot/src python /disk2/lerobot/src/lerobot/scripts/lerobot_setup_motors.py \
  --robot.type=so101_follower \
  --robot.port=/dev/ttyACM0 \
  --robot.id=my_so_follower
```

如果你的硬件是 SO100，把 `so101_follower` 换成 `so100_follower`。

### 2. 做校准

```bash
PYTHONPATH=/disk2/lerobot/src python /disk2/lerobot/src/lerobot/scripts/lerobot_calibrate.py \
  --robot.type=so101_follower \
  --robot.port=/dev/ttyACM0 \
  --robot.id=my_so_follower
```

如果你的硬件是 SO100，把 `so101_follower` 换成 `so100_follower`。

### 3. 先用点动把末端放到物体附近

```bash
PYTHONPATH=/disk2/lerobot/src python /disk2/lerobot/src/lerobot/robots/so_follower/manual_jog_so_follower.py \
  --port /dev/ttyACM0 \
  --id my_so_follower
```

按脚本里的按键说明，把夹爪移动到小瓶/测试物体附近，再退出。

## 夹爪夹取与负载测试

### 先看 dry-run

```bash
PYTHONPATH=/disk2/lerobot/src python /disk2/lerobot/src/lerobot/robots/so_follower/small_bottle_grasp_demo.py \
  --port /dev/ttyACM0 \
  --id my_so_follower
```

这一步只打印动作序列，不会动机械臂。

### 再真正执行

```bash
PYTHONPATH=/disk2/lerobot/src python /disk2/lerobot/src/lerobot/robots/so_follower/small_bottle_grasp_demo.py \
  --port /dev/ttyACM0 \
  --id my_so_follower \
  --execute \
  --yes
```

脚本逻辑是：

1. 读取当前关节位姿。
2. 以当前位姿为起点，做很小的靠近动作。
3. 夹紧夹爪。
4. 抬起。
5. 再放下、张开、回到起始位姿。

## 负载测试怎么做

这个目录里没有“自动测负载”的专用程序，实际做法是用上面的夹取 demo 反复试不同重量的物体。

建议流程：

1. 先用空夹跑通。
2. 再用轻物体，比如小瓶、泡沫块、纸杯。
3. 每次只增加一点重量，记录是否能稳定夹住并抬起。
4. 观察是否打滑、掉落、抖动、过热或过载。
5. 以“能夹住、能抬起、能保持数秒、不明显打滑”为通过标准。

可调参数：

- `--gripper-open`：张开位置。
- `--gripper-closed`：闭合位置。
- `--shoulder-lift-delta` / `--elbow-flex-delta` / `--wrist-flex-delta`：靠近物体时的微调幅度。
- `--max-step`：身体关节每步最大变化。
- `--gripper-max-step`：夹爪每步最大变化。
- `--step-s`：每步之间的等待时间。

## 建议

- 第一次执行时，旁边保留急停或断电手段。
- 先 dry-run，再真执行。
- 负载测试不要一开始就上重物，先把动作链路确认通，再逐档加重。
- 如果你只是要先验证“能不能抓住”，`small_bottle_grasp_demo.py` 比 `decision_action_demo.py` 更直接。
