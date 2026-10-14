# AI 医疗废物视觉检测系统 — 启动指南

## 目录结构
```
ai_vision_system/
├── config.py          ← ★ 所有可配置项（摄像头、模型路径等）
├── main.py            ← FastAPI 后端主程序
├── model.py           ← YOLOv11 推理模块
├── camera.py          ← USB 摄像头读取
├── scan_camera.py     ← 查找摄像头编号的辅助脚本
├── requirements.txt   ← 依赖列表
├── static/
│   └── index.html     ← 前端界面（浏览器打开）
├── captures/          ← 保存截图（自动创建）
└── models/
    └── best.pt        ← ★ 放入你训练好的权重文件
```

## 第一次安装

```bash
# 1. 创建虚拟环境（推荐）
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 2. 安装依赖
pip install -r requirements.txt

# 3. 安装 PyTorch（GPU版，CUDA 11.8）
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
# 如果是 CUDA 12.x：
# pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

## 每次启动

```bash
# 1. 查找 USB 摄像头编号
python scan_camera.py

# 2. 修改 config.py 中 CAMERA_INDEX 和 MODEL_PATH

# 3. 启动服务
python main.py

# 4. 浏览器打开
# http://localhost:8000
```

## 更换自己的微调模型

1. 训练完成后将 `best.pt` 复制到 `models/` 目录
2. 打开 `config.py`，修改：
   ```python
   MODEL_PATH = "models/best.pt"   # 改成你的文件名
   CLASS_NAMES = ["安瓿瓶", "棉球", "针筒"]  # 确保与 data.yaml 顺序一致
   ```
3. 重启服务即可

## 比赛当天操作流程

1. 启动服务 → 浏览器打开界面
2. 点击「开始推理」→ 计时器自动开始（180秒）
3. 点击「自动抓图」或手动点「手动抓图」收集 20 张
4. 20 张收集完成后点击历史区图片 → 评委逐张判定「✓正确」「✗错误」
5. 系统自动累计得分
6. 完成后点「导出评分报告」
