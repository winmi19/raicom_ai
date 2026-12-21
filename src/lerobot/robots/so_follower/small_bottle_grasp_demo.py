#!/usr/bin/env python
"""Small-amplitude SO101 grasp demo.

This script assumes the gripper is already near a small bottle. It performs a
tiny relative approach, closes the gripper, lifts back by reversing the approach,
lowers back down, opens the gripper, and returns to the start pose.

It defaults to dry-run mode. Pass --execute to move the arm.
"""

import argparse
import time

from lerobot.robots.so_follower.config_so_follower import SOFollowerRobotConfig
from lerobot.robots.so_follower.so_follower import SOFollower


MOTORS = [
    "shoulder_pan",
    "shoulder_lift",
    "elbow_flex",
    "wrist_flex",
    "wrist_roll",
    "gripper",
]


def make_robot(port: str, robot_id: str) -> SOFollower:
    cfg = SOFollowerRobotConfig(
        port=port,
        id=robot_id,
        use_degrees=True,
        max_relative_target={
            "shoulder_pan": 1.0,
            "shoulder_lift": 1.0,
            "elbow_flex": 1.0,
            "wrist_flex": 1.0,
            "wrist_roll": 1.0,
            "gripper": 3.0,
        },
    )
    return SOFollower(cfg)


def pose_keys() -> list[str]:
    return [f"{motor}.pos" for motor in MOTORS]


def read_pose(robot: SOFollower) -> dict[str, float]:
    obs = robot.get_observation()
    return {key: float(obs[key]) for key in pose_keys()}


def add_delta(pose: dict[str, float], deltas: dict[str, float]) -> dict[str, float]:
    next_pose = dict(pose)
    for motor, delta in deltas.items():
        next_pose[f"{motor}.pos"] += delta
    return next_pose


def set_gripper(pose: dict[str, float], value: float) -> dict[str, float]:
    next_pose = dict(pose)
    next_pose["gripper.pos"] = value
    return next_pose


def interpolate(
    start: dict[str, float],
    target: dict[str, float],
    max_step: float,
) -> list[dict[str, float]]:
    steps = 1
    for key in pose_keys():
        steps = max(steps, int(abs(target[key] - start[key]) / max_step) + 1)

    return [
        {key: start[key] + (target[key] - start[key]) * (i / steps) for key in pose_keys()}
        for i in range(1, steps + 1)
    ]


def step_limit_for_key(key: str, joint_max_step: float, gripper_max_step: float) -> float:
    if key == "gripper.pos":
        return gripper_max_step
    return joint_max_step


def changed_keys(
    current: dict[str, float],
    target: dict[str, float],
    joint_max_step: float,
    gripper_max_step: float,
) -> list[str]:
    keys = []
    for key in pose_keys():
        tolerance = step_limit_for_key(key, joint_max_step, gripper_max_step) * 0.6
        if abs(target[key] - current[key]) > tolerance:
            keys.append(key)
    return keys


def build_sequence(args: argparse.Namespace, start: dict[str, float]) -> list[tuple[str, dict[str, float]]]:
    approach_delta = {
        "shoulder_lift": args.shoulder_lift_delta,
        "elbow_flex": args.elbow_flex_delta,
        "wrist_flex": args.wrist_flex_delta,
    }

    start_open = set_gripper(start, args.gripper_open)
    approach_open = add_delta(start_open, approach_delta)
    approach_closed = set_gripper(approach_open, args.gripper_closed)
    lift_closed = set_gripper(start, args.gripper_closed)
    lower_closed = approach_closed
    lower_open = approach_open
    return_open = start_open

    return [
        ("open_gripper_at_start", start_open),
        ("tiny_approach", approach_open),
        ("close_gripper", approach_closed),
        ("lift_back_to_start_height", lift_closed),
        ("lower_to_put_down", lower_closed),
        ("open_gripper_to_release", lower_open),
        ("return_to_start", return_open),
    ]


def print_pose(name: str, pose: dict[str, float]) -> None:
    values = ", ".join(f"{motor}={pose[motor + '.pos']:.2f}" for motor in MOTORS)
    print(f"{name}: {values}")


def dry_run(sequence: list[tuple[str, dict[str, float]]]) -> None:
    print("Planned small grasp sequence:")
    for i, (name, pose) in enumerate(sequence, start=1):
        print_pose(f"{i:02d}. {name}", pose)


def execute(
    robot: SOFollower,
    sequence: list[tuple[str, dict[str, float]]],
    joint_max_step: float,
    gripper_max_step: float,
    step_s: float,
) -> None:
    for name, target in sequence:
        print(f"[EXEC] {name}")
        while True:
            current = read_pose(robot)
            keys = changed_keys(
                current,
                target,
                joint_max_step=joint_max_step,
                gripper_max_step=gripper_max_step,
            )
            if not keys:
                break

            command = dict(current)
            for key in keys:
                max_step = step_limit_for_key(key, joint_max_step, gripper_max_step)
                delta = target[key] - current[key]
                if delta > max_step:
                    delta = max_step
                elif delta < -max_step:
                    delta = -max_step
                command[key] = current[key] + delta

            robot.send_action(command)
            time.sleep(step_s)
        time.sleep(0.25)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", default="/dev/ttyACM0")
    parser.add_argument("--id", default="my_so_follower")
    parser.add_argument("--execute", action="store_true", help="Actually move the arm.")
    parser.add_argument("--yes", action="store_true", help="Skip the safety confirmation prompt.")
    parser.add_argument("--gripper-open", type=float, default=80.0)
    parser.add_argument("--gripper-closed", type=float, default=30.0)
    parser.add_argument("--shoulder-lift-delta", type=float, default=2.0)
    parser.add_argument("--elbow-flex-delta", type=float, default=-2.0)
    parser.add_argument("--wrist-flex-delta", type=float, default=0.0)
    parser.add_argument("--max-step", type=float, default=0.5, help="Max body joint step in degrees.")
    parser.add_argument("--gripper-max-step", type=float, default=3.0, help="Max gripper step in 0..100 units.")
    parser.add_argument("--step-s", type=float, default=0.06)
    args = parser.parse_args()

    if not args.execute:
        fake_start = {key: 0.0 for key in pose_keys()}
        fake_start["gripper.pos"] = args.gripper_open
        sequence = build_sequence(args, fake_start)
        dry_run(sequence)
        print("\nDry-run only. Add --execute to connect to the SO101 and run with the current pose.")
        return

    robot = make_robot(args.port, args.id)
    robot.connect(calibrate=True)
    try:
        start = read_pose(robot)
        print_pose("current_start_pose", start)
        sequence = build_sequence(args, start)
        dry_run(sequence)

        if not args.yes:
            input(
                "\nPlace the gripper close to the small bottle. "
                "This demo only moves a few degrees. Press ENTER to execute, Ctrl+C to cancel."
            )

        execute(
            robot,
            sequence,
            joint_max_step=args.max_step,
            gripper_max_step=args.gripper_max_step,
            step_s=args.step_s,
        )
    finally:
        robot.disconnect()


if __name__ == "__main__":
    main()
