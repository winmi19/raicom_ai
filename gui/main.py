# ============================================================
#  main.py — FastAPI 后端主程序
#  启动方式：python main.py
#  然后浏览器打开 http://localhost:8000
# ============================================================
import asyncio
import base64
import json
import os
import time
from datetime import datetime
from pathlib import Path

import cv2
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from camera import Camera
from config import (
    CAPTURE_DIR, CAPTURE_TARGET, HOST, MAX_FPS, PORT,
    SCORE_PER_IMAGE, TIMER_SECONDS
)
from model import MedicalWasteDetector

# ── 初始化 ────────────────────────────────────────────────────
app = FastAPI(title="AI医疗废物视觉检测系统")

camera   = Camera()
detector = MedicalWasteDetector()

Path(CAPTURE_DIR).mkdir(exist_ok=True)

# ── 全局状态 ──────────────────────────────────────────────────
state = {
    "inferring":     False,   # 是否正在推理
    "timer_start":   None,    # 计时开始时间 (float)
    "timer_active":  False,   # 计时器是否运行
    "timer_elapsed": 0,       # 计时停止时冻结的已用秒数
    "captures":      [],      # 已保存截图列表
    # 每项格式：{"filename": "xxx.jpg", "detections": [...], "verdict": None}
    # verdict: None=待判定  True=正确  False=错误
}

# ── 静态文件 & 页面 ──────────────────────────────────────────
app.mount("/captures", StaticFiles(directory=CAPTURE_DIR), name="captures")
app.mount("/static",   StaticFiles(directory="static"),    name="static")

@app.get("/")
async def index():
    return FileResponse("static/index.html")


# ── WebSocket 视频推流 ────────────────────────────────────────
@app.websocket("/ws/stream")
async def stream(ws: WebSocket):
    await ws.accept()
    interval = 1.0 / MAX_FPS
    print("[WS] 客户端已连接")
    try:
        while True:
            loop_start = time.time()
            frame = camera.get_frame()

            if frame is None:
                await asyncio.sleep(0.05)
                continue

            if state["inferring"]:
                annotated, detections = detector.infer(frame)
            else:
                annotated  = frame
                detections = []

            # 计时显示：运行中实时计算，已停止则用冻结值
            if state["timer_active"] and state["timer_start"]:
                elapsed_since_start = int(time.time() - state["timer_start"])
            else:
                elapsed_since_start = state["timer_elapsed"]
            timer_remaining = max(0, TIMER_SECONDS - elapsed_since_start)

            # 编码为 JPEG base64 推送给前端
            _, buf = cv2.imencode(
                ".jpg", annotated,
                [cv2.IMWRITE_JPEG_QUALITY, 80]
            )
            b64 = base64.b64encode(buf).decode()

            payload = {
                "image":      b64,
                "detections": detections,
                "timer":      timer_remaining,
                "captures":   len(state["captures"]),
            }
            await ws.send_text(json.dumps(payload))

            # 控制帧率
            sleep_t = interval - (time.time() - loop_start)
            if sleep_t > 0:
                await asyncio.sleep(sleep_t)

    except WebSocketDisconnect:
        print("[WS] 客户端断开")


# ── REST 接口 ─────────────────────────────────────────────────

@app.post("/api/start")
async def start_inferring():
    """开始推理 + 启动计时器"""
    state["inferring"]    = True
    state["timer_start"]  = time.time()
    state["timer_active"] = True
    return {"ok": True, "msg": "推理已开始"}


@app.post("/api/stop")
async def stop_inferring():
    """停止推理"""
    state["inferring"]     = False
    state["timer_active"]  = False
    if state["timer_start"]:
        state["timer_elapsed"] = int(time.time() - state["timer_start"])
    return {"ok": True, "msg": "推理已停止"}


@app.post("/api/capture")
async def capture():
    """手动抓图：保存当前帧（带检测框）"""
    if len(state["captures"]) >= CAPTURE_TARGET:
        return JSONResponse({"ok": False, "msg": f"已达到 {CAPTURE_TARGET} 张上限"})

    frame = camera.get_frame()
    if frame is None:
        return JSONResponse({"ok": False, "msg": "摄像头无画面"})

    annotated, detections = detector.infer(frame)

    ts       = datetime.now().strftime("%H%M%S_%f")[:12]
    filename = f"capture_{ts}.jpg"
    filepath = os.path.join(CAPTURE_DIR, filename)
    cv2.imwrite(filepath, annotated)

    state["captures"].append({
        "filename":   filename,
        "detections": detections,
        "verdict":    None,
        "timestamp":  datetime.now().isoformat(),
    })

    # 满额自动停止推理计时
    if len(state["captures"]) >= CAPTURE_TARGET:
        state["inferring"]     = False
        state["timer_active"]  = False
        if state["timer_start"]:
            state["timer_elapsed"] = int(time.time() - state["timer_start"])

    return {
        "ok":        True,
        "filename":  filename,
        "count":     len(state["captures"]),
        "detections": detections,
    }


@app.post("/api/auto_capture")
async def auto_capture():
    """
    自动抓图模式：每秒尝试抓一张，直到凑满20张。
    前端点击后触发，后台异步执行。
    """
    asyncio.create_task(_auto_capture_task())
    return {"ok": True, "msg": "自动抓图已启动"}


async def _auto_capture_task():
    while len(state["captures"]) < CAPTURE_TARGET:
        frame = camera.get_frame()
        if frame is not None:
            annotated, detections = detector.infer(frame)
            ts       = datetime.now().strftime("%H%M%S_%f")[:12]
            filename = f"capture_{ts}.jpg"
            filepath = os.path.join(CAPTURE_DIR, filename)
            cv2.imwrite(filepath, annotated)
            state["captures"].append({
                "filename":   filename,
                "detections": detections,
                "verdict":    None,
                "timestamp":  datetime.now().isoformat(),
            })
        await asyncio.sleep(1.2)   # 间隔1.2秒抓一张

    # 满 CAPTURE_TARGET 张后自动停止推理和计时
    state["inferring"]     = False
    state["timer_active"]  = False
    if state["timer_start"]:
        state["timer_elapsed"] = int(time.time() - state["timer_start"])


@app.get("/api/history")
async def get_history():
    """返回所有已保存截图及其状态"""
    return {
        "captures":      state["captures"],
        "total":         len(state["captures"]),
        "target":        CAPTURE_TARGET,
        "score_per_img": SCORE_PER_IMAGE,
    }


@app.post("/api/verdict/{index}")
async def set_verdict(index: int, body: dict):
    """
    专家判分接口
    body: {"verdict": true/false}
    """
    if index < 0 or index >= len(state["captures"]):
        return JSONResponse({"ok": False, "msg": "索引越界"}, status_code=400)

    verdict = body.get("verdict")
    if verdict not in (True, False):
        return JSONResponse({"ok": False, "msg": "verdict 必须为 true 或 false"}, status_code=400)

    state["captures"][index]["verdict"] = verdict

    correct = sum(1 for c in state["captures"] if c["verdict"] is True)
    score   = round(correct * SCORE_PER_IMAGE, 2)

    return {
        "ok":      True,
        "index":   index,
        "verdict": verdict,
        "correct": correct,
        "score":   score,
    }


@app.get("/api/score")
async def get_score():
    """返回当前评分汇总"""
    caps    = state["captures"]
    correct = sum(1 for c in caps if c["verdict"] is True)
    wrong   = sum(1 for c in caps if c["verdict"] is False)
    pending = sum(1 for c in caps if c["verdict"] is None)
    score   = round(correct * SCORE_PER_IMAGE, 2)

    # 计时信息：运行中实时计算，已停止则用冻结值
    if state["timer_active"] and state["timer_start"]:
        elapsed = int(time.time() - state["timer_start"])
    else:
        elapsed = state["timer_elapsed"]
    overtime = max(0, elapsed - TIMER_SECONDS)
    time_score = max(0, 15 - overtime * 0.5)  # 选拔赛推理时效分

    return {
        "correct":    correct,
        "wrong":      wrong,
        "pending":    pending,
        "total":      len(caps),
        "score":      score,
        "max_score":  round(CAPTURE_TARGET * SCORE_PER_IMAGE, 2),
        "elapsed":    elapsed,
        "overtime":   overtime,
        "time_score": round(time_score, 2),
    }


@app.post("/api/reset")
async def reset():
    """重置所有状态（重新开始一轮）"""
    state["inferring"]     = False
    state["timer_start"]   = None
    state["timer_active"]  = False
    state["timer_elapsed"] = 0
    # 清空截图记录（不删除磁盘文件，方便复查）
    state["captures"].clear()
    return {"ok": True, "msg": "已重置"}


@app.delete("/api/capture/{index}")
async def delete_capture(index: int):
    """删除单张截图（从内存和磁盘）"""
    if index < 0 or index >= len(state["captures"]):
        return JSONResponse({"ok": False, "msg": "索引越界"}, status_code=400)

    cap = state["captures"].pop(index)
    filepath = Path(CAPTURE_DIR) / cap["filename"]
    if filepath.exists():
        filepath.unlink()
    return {"ok": True, "msg": f"已删除 #{index+1}", "count": len(state["captures"])}


# ── 启动入口 ──────────────────────────────────────────────────
@app.on_event("startup")
async def startup():
    camera.start()
    print(f"[系统] 服务已启动，浏览器打开: http://127.0.0.1:{PORT}/")


@app.on_event("shutdown")
async def shutdown():
    camera.stop()


if __name__ == "__main__":
    uvicorn.run("main:app", host=HOST, port=PORT, reload=False)
