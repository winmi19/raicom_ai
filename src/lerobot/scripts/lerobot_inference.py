#!/usr/bin/env python
"""Real robot inference with a trained ACT policy on SO-101/100.

Usage:
  PYTHONPATH=/disk2/lerobot/src python src/lerobot/scripts/lerobot_inference.py \
    --robot_port=/dev/ttyACM0 \
    --robot_id=my_awesome_follower_arm \
    --cam_type=realsense \
    --cam_serial=352122273923
"""

import argparse
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from lerobot.policies.act.modeling_act import ACTPolicy
from lerobot.policies.factory import make_pre_post_processors
from lerobot.robots.so_follower.config_so_follower import SOFollowerRobotConfig
from lerobot.robots.so_follower.so_follower import SOFollower
from lerobot.cameras.opencv.configuration_opencv import OpenCVCameraConfig
from lerobot.cameras.realsense.configuration_realsense import RealSenseCameraConfig

MOTOR_ORDER = [
    "shoulder_pan",
    "shoulder_lift",
    "elbow_flex",
    "wrist_flex",
    "wrist_roll",
    "gripper",
]


def load_policy(policy_path: str, device: str = "cpu"):
    print(f"Loading policy from {policy_path} (device={device})...")
    policy = ACTPolicy.from_pretrained(policy_path)
    policy.to(device)

    preprocessor, postprocessor = make_pre_post_processors(
        policy_cfg=policy.config,
        pretrained_path=policy_path,
        preprocessor_overrides={"device_processor": {"device": device}},
        postprocessor_overrides={"device_processor": {"device": "cpu"}},
    )
    print("Policy loaded successfully.")
    print(f"  Input features: {list(policy.config.input_features.keys())}")
    print(f"  Output features: {list(policy.config.output_features.keys())}")
    return policy, preprocessor, postprocessor


def build_observation(robot_obs: dict, camera_name: str = "front") -> dict:
    state = np.array(
        [robot_obs[f"{m}.pos"] for m in MOTOR_ORDER], dtype=np.float32
    )
    # Camera returns (H, W, C) uint8. Convert to (C, H, W) float32 in [0,1].
    img = np.transpose(robot_obs[camera_name].astype(np.float32) / 255.0, (2, 0, 1))

    return {
        "observation.state": state,
        "observation.images.front": img,
    }


def action_to_robot(action: np.ndarray) -> dict:
    return {f"{m}.pos": float(action[i]) for i, m in enumerate(MOTOR_ORDER)}


def main():
    parser = argparse.ArgumentParser(description="ACT policy inference on SO-101 robot")
    parser.add_argument(
        "--policy_path",
        default="/home/xuwenmin/disk2/lerobot/outputs/train/act_so101_cottentest1/checkpoints/005000/pretrained_model",
        help="Path to pretrained policy checkpoint",
    )
    parser.add_argument("--robot_port", default="/dev/ttyACM0")
    parser.add_argument("--robot_id", default="my_awesome_follower_arm")
    parser.add_argument("--cam_type", choices=["opencv", "realsense"], default="realsense")
    parser.add_argument("--cam_index", type=int, default=0,
                        help="OpenCV camera index (ignored for realsense)")
    parser.add_argument("--cam_serial", default="352122273923",
                        help="RealSense serial number (ignored for opencv)")
    parser.add_argument("--cam_width", type=int, default=640)
    parser.add_argument("--cam_height", type=int, default=480)
    parser.add_argument("--cam_fps", type=int, default=30)
    parser.add_argument("--device", default="cpu",
                        help="cpu or cuda (RTX 5060 needs PyTorch upgrade for CUDA)")
    parser.add_argument("--hz", type=int, default=10)
    parser.add_argument("--episode_steps", type=int, default=500)
    parser.add_argument("--dry_run", action="store_true",
                        help="Only load policy, don't connect to robot")
    args = parser.parse_args()

    # 1. Load policy and processors
    policy, preprocessor, postprocessor = load_policy(args.policy_path, args.device)

    if args.dry_run:
        print("\nDry run OK. Remove --dry_run to run on the real robot.")
        return

    # 2. Build camera config
    if args.cam_type == "realsense":
        cam_cfg = RealSenseCameraConfig(
            serial_number_or_name=args.cam_serial,
            width=args.cam_width,
            height=args.cam_height,
            fps=args.cam_fps,
        )
    else:
        cam_cfg = OpenCVCameraConfig(
            index_or_path=args.cam_index,
            width=args.cam_width,
            height=args.cam_height,
            fps=args.cam_fps,
        )

    # 3. Connect to robot
    print(f"\nConnecting to robot on {args.robot_port} (id={args.robot_id})...")
    robot_cfg = SOFollowerRobotConfig(
        port=args.robot_port,
        id=args.robot_id,
        use_degrees=True,
        max_relative_target={
            "shoulder_pan": 2.0,
            "shoulder_lift": 2.0,
            "elbow_flex": 2.0,
            "wrist_flex": 2.0,
            "wrist_roll": 2.0,
            "gripper": 5.0,
        },
        cameras={"front": cam_cfg},
    )
    robot = SOFollower(robot_cfg)
    robot.connect(calibrate=True)
    print("Robot connected.")

    # 4. Inference loop
    print(f"\nStarting inference loop ({args.hz} Hz). Press Ctrl+C to stop.")
    period = 1.0 / args.hz

    try:
        for step in range(args.episode_steps):
            t_start = time.perf_counter()

            robot_obs = robot.get_observation()
            obs = build_observation(robot_obs)

            # Preprocess (normalize + to tensor, but does NOT add batch dim)
            batch = preprocessor(obs)
            # Manually add batch dim since preprocessor doesn't do it for single obs
            batch = {
                k: v.unsqueeze(0) if isinstance(v, torch.Tensor) else v
                for k, v in batch.items()
            }

            # Policy inference (returns (batch_size, action_dim))
            action = policy.select_action(batch)

            # Postprocess (unnormalize + to cpu)
            action = postprocessor(action)

            action_np = action.squeeze(0).cpu().numpy()
            robot.send_action(action_to_robot(action_np))

            elapsed = time.perf_counter() - t_start
            sleep_time = period - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

            if step % 50 == 0:
                print(f"Step {step}/{args.episode_steps} "
                      f"({elapsed*1e3:.0f}ms) joints: {[f'{v:.1f}' for v in action_np]}")

    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    finally:
        robot.disconnect()
        print("Robot disconnected.")


if __name__ == "__main__":
    main()
