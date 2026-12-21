# SO101 Teleop 常见问题总结

记录 2026-10-09 调试 SO101 follower + 双 Orbbec 相机时遇到的问题与解决方案。

硬件环境：

- follower 臂: `/dev/ttyACM2`（Feetech STS3215 舵机，Dynamixel SDK 协议）
- leader 臂: `/dev/ttyACM3`
- 相机: Orbbec Dabai DC1 × 2，`/dev/video2`（front）、`/dev/video4`（side），同一 USB 2.0 480M 总线
- 注意: 拔插 USB 后设备会重新枚举，端口号可能变化（旧进程曾用 ACM0/ACM1，现已不存在）。用 `lerobot-find-port` 确认

---

## 1. 双相机启动报 TimeoutError

**现象**

```
TimeoutError: Timed out waiting for frame from camera OpenCVCamera(4) after 1000 ms. Read thread alive: True.
```

**根因**

Orbbec 相机首帧慢：第一个相机 ~0.8s，第二个相机 ~1.6s，超过 lerobot 默认 `warmup_s=1`。

**解决**

相机配置里加 `warmup_s: 3`（连接多花 ~6s，换稳定）。MJPG 640x480@30 双相机带宽足够（实际 ~25fps；请求 15fps 时实际 ~11fps）。

---

## 2. Orbbec 相机卡死（重开 0 帧）

**现象**

流被中断（程序崩溃/强杀）后，该相机重新打开一直 0 帧，单独等 15s 也不恢复。

**规律**

- 同一时刻只有一台相机卡死
- 另一台相机推流时打开卡死的相机，0.5s 内恢复出图
- 恢复过一次之后，后续单独打开也正常

**解决**

`src/lerobot/robots/so_follower/so_follower.py` 的 `connect()` 已加自动恢复：连接失败 → 断开 → 先连其他相机 → 重试。使用其他工具（find-cameras、自定义脚本）遇到时，手动"先开另一台再开卡死的这台"。

---

## 3. 退出时报 Torque_Enable 写入失败

**现象**

```
ConnectionError: Failed to write 'Torque_Enable' on id_=1 with '0' after 6 tries. [TxRxResult] There is no status packet!
FATAL: exception not rethrown
Aborted (core dumped)
```

**定位**

`motors_bus.py:537`：`disconnect()` → `disable_torque(num_retry=5)`。**发生在程序退出时**，不是启动时。teleop/record 本身运行正常。

**根因**

先拔了机械臂（USB 或电源）再退出程序，退出清理时写"关闭力矩"收不到应答。

**解决**

- 正确顺序：先 Ctrl+C 退出程序，再拔线/断电
- 崩溃时力矩可能没关成（臂僵硬），下次正常启停会自动关
- 若臂未拔线仍报此错，检查 follower 电源/数据接头（SO-101 电源接口易松）

---

## 4. CLI 参数坑

### `--robot.cameras` 别写成三个横杠

`---robot.cameras=...` → `unrecognized arguments`。是两个 `-`。

### `--display-compressed-images` 必须带值

本版本脚本里是 `type=bool, required=True`：

```bash
--display-compressed-images 1
```

且 `type=bool` 有坑：传 `0`/`false` 也会被当成 True，无法真正关闭。

### `lerobot-replay` 的 repo_id 和 root 不要混用

`root` 和 `repo_id` 会拼成 `root/repo_id`：

- 错误: `--dataset.repo_id=seeedstudio123/min1 --dataset.root=~/.cache/huggingface/lerobot/seeedstudio123`
  → 找 `.../seeedstudio123/seeedstudio123/min1`，本地没有 → 转去 Hub 下载 → 网络不通卡死
- 正确: 不带 root，`--dataset.repo_id=seeedstudio123/min1` 默认找 `~/.cache/huggingface/lerobot/`

---

## 5. 可视化查看器不弹出

**现象**

viz 命令跑完（进度条 10/10）但没有窗口。

**原因**

之前崩溃的 session 残留 rerun 查看器占着 9876 端口，新数据流进了旧窗口（旧窗口可能被挡住/在其他工作区）。

**解决**

```bash
pgrep -af rerun   # 找到残留进程
kill <pid> <pid>  # 杀掉后重跑 viz
```

---

## 6. 正确的命令集

### 双相机遥操作

```bash
lerobot-teleoperate \
  --robot.type=so101_follower \
  --robot.port=/dev/ttyACM2 \
  --robot.id=my_awesome_follower_arm \
  --robot.cameras='{ front: {type: opencv, index_or_path: 2, width: 640, height: 480, fps: 30, fourcc: "MJPG", warmup_s: 3}, side: {type: opencv, index_or_path: 4, width: 640, height: 480, fps: 30, fourcc: "MJPG", warmup_s: 3} }' \
  --teleop.type=so101_leader \
  --teleop.port=/dev/ttyACM3 \
  --teleop.id=my_awesome_leader_arm \
  --display_data=true
```

### 录制数据集（本地保存）

```bash
lerobot-record \
  --robot.type=so101_follower \
  --robot.port=/dev/ttyACM2 \
  --robot.id=my_awesome_follower_arm \
  --robot.cameras='{ front: {type: opencv, index_or_path: 2, width: 640, height: 480, fps: 30, fourcc: "MJPG", warmup_s: 3}, side: {type: opencv, index_or_path: 4, width: 640, height: 480, fps: 30, fourcc: "MJPG", warmup_s: 3} }' \
  --teleop.type=so101_leader \
  --teleop.port=/dev/ttyACM3 \
  --teleop.id=my_awesome_leader_arm \
  --display_data=true \
  --dataset.repo_id=seeedstudio123/min1 \
  --dataset.num_episodes=2 \
  --dataset.single_task="Grab the black cube" \
  --dataset.push_to_hub=false \
  --dataset.episode_time_s=10 \
  --dataset.reset_time_s=2
```

数据集落在 `~/.cache/huggingface/lerobot/seeedstudio123/min1`。

### 可视化

```bash
lerobot-dataset-viz --repo-id seeedstudio123/min1 --episode-index 0 --display-compressed-images 1
```

### 回放（真实机械臂复现轨迹）

```bash
lerobot-replay \
  --robot.type=so101_follower \
  --robot.port=/dev/ttyACM2 \
  --robot.id=my_awesome_follower_arm \
  --dataset.repo_id=seeedstudio123/min1 \
  --dataset.episode=0
```

**安全注意**：

1. 回放第一帧动作会从当前位姿直接跳过去——先手动把臂摆到录制起始姿势（在 viz 里看第 0 帧关节位置）
2. 清空周围空间，手放在电源开关旁随时断电
3. 启动弹校准提示时按 ENTER 用已有校准文件
