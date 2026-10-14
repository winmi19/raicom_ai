#!/usr/bin/env python
"""Decision-to-action demo for SO101 color sorting.

This demo turns a detected color into a fixed pick-and-place action sequence.
It defaults to dry-run mode and only sends commands to the arm when --execute is
passed.
"""

import argparse
import json
import time
from pathlib import Path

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

COLOR_TO_ZONE = {
    "red": "A",
    "blue": "B",
    "green": "C",
    "yellow": "D",
}


def pose_keys() -> list[str]:
    return [f"{motor}.pos" for motor in MOTORS]


def load_poses(path: Path) -> dict[str, dict[str, float]]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return {
        name: {key: float(value) for key, value in pose.items() if key in pose_keys()}
        for name, pose in data.items()
    }


def save_poses(path: Path, poses: dict[str, dict[str, float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(poses, f, indent=2, sort_keys=True)
        f.write("\n")


def make_demo_poses() -> dict[str, dict[str, float]]:
    """Fake poses for dry-run explanation only. Do not execute them on hardware."""
    base = {
        "shoulder_pan.pos": 0.0,
        "shoulder_lift.pos": 0.0,
        "elbow_flex.pos": 0.0,
        "wrist_flex.pos": 0.0,
        "wrist_roll.pos": 0.0,
        "gripper.pos": 80.0,
    }
    poses = {
        "home": base,
        "pick_above": merge_pose(base, {"shoulder_pan.pos": -10.0, "shoulder_lift.pos": 15.0}),
        "pick_down": merge_pose(base, {"shoulder_pan.pos": -10.0, "shoulder_lift.pos": 25.0}),
    }
    for zone, pan in {"A": 25.0, "B": 40.0, "C": 55.0, "D": 70.0}.items():
        poses[f"place_{zone}_above"] = merge_pose(base, {"shoulder_pan.pos": pan, "shoulder_lift.pos": 15.0})
        poses[f"place_{zone}_down"] = merge_pose(base, {"shoulder_pan.pos": pan, "shoulder_lift.pos": 25.0})
    return poses


def make_robot(port: str, robot_id: str) -> SOFollower:
    cfg = SOFollowerRobotConfig(
        port=port,
        id=robot_id,
        use_degrees=True,
        max_relative_target={
            "shoulder_pan": 3.0,
            "shoulder_lift": 3.0,
            "elbow_flex": 3.0,
            "wrist_flex": 3.0,
            "wrist_roll": 3.0,
            "gripper": 5.0,
        },
    )
    return SOFollower(cfg)


def read_current_pose(robot: SOFollower) -> dict[str, float]:
    obs = robot.get_observation()
    return {key: float(obs[key]) for key in pose_keys()}


def merge_pose(base: dict[str, float], override: dict[str, float]) -> dict[str, float]:
    merged = dict(base)
    merged.update(override)
    return merged


def required_pose_names(zone: str) -> list[str]:
    return [
        "home",
        "pick_above",
        "pick_down",
        f"place_{zone}_above",
        f"place_{zone}_down",
    ]


def build_sequence(
    color: str,
    poses: dict[str, dict[str, float]],
    gripper_open: float,
    gripper_closed: float,
) -> list[tuple[str, dict[str, float]]]:
    zone = COLOR_TO_ZONE[color]
    missing = [name for name in required_pose_names(zone) if name not in poses]
    if missing:
        raise ValueError(
            "Missing poses: "
            + ", ".join(missing)
            + ". Record them first with --record-pose or add them to the pose JSON."
        )

    pick_down_closed = merge_pose(poses["pick_down"], {"gripper.pos": gripper_closed})
    pick_above_closed = merge_pose(poses["pick_above"], {"gripper.pos": gripper_closed})
    place_above_closed = merge_pose(poses[f"place_{zone}_above"], {"gripper.pos": gripper_closed})
    place_down_closed = merge_pose(poses[f"place_{zone}_down"], {"gripper.pos": gripper_closed})
    place_down_open = merge_pose(poses[f"place_{zone}_down"], {"gripper.pos": gripper_open})
    place_above_open = merge_pose(poses[f"place_{zone}_above"], {"gripper.pos": gripper_open})
    home_open = merge_pose(poses["home"], {"gripper.pos": gripper_open})

    return [
        ("home/open", home_open),
        ("move_above_pick", merge_pose(poses["pick_above"], {"gripper.pos": gripper_open})),
        ("descend_to_pick", merge_pose(poses["pick_down"], {"gripper.pos": gripper_open})),
        ("close_gripper", pick_down_closed),
        ("lift_object", pick_above_closed),
        (f"move_above_zone_{zone}", place_above_closed),
        (f"descend_zone_{zone}", place_down_closed),
        ("open_gripper", place_down_open),
        ("retreat", place_above_open),
        ("return_home", home_open),
    ]


def interpolate(
    start: dict[str, float],
    target: dict[str, float],
    max_delta: float,
) -> list[dict[str, float]]:
    max_steps = 1
    for key in pose_keys():
        delta = abs(target[key] - start[key])
        max_steps = max(max_steps, int(delta / max_delta) + 1)

    waypoints = []
    for i in range(1, max_steps + 1):
        ratio = i / max_steps
        waypoints.append({key: start[key] + (target[key] - start[key]) * ratio for key in pose_keys()})
    return waypoints


def execute_sequence(
    robot: SOFollower,
    sequence: list[tuple[str, dict[str, float]]],
    step_s: float,
    max_delta: float,
) -> None:
    current = read_current_pose(robot)
    for name, target in sequence:
        print(f"[EXEC] {name}")
        for waypoint in interpolate(current, target, max_delta=max_delta):
            sent = robot.send_action(waypoint)
            current.update(sent)
            time.sleep(step_s)
        time.sleep(0.2)


def print_sequence(color: str, sequence: list[tuple[str, dict[str, float]]]) -> None:
    zone = COLOR_TO_ZONE[color]
    print(f"Detected color: {color}")
    print(f"Decision: {color} -> zone {zone}")
    print("Planned action sequence:")
    for index, (name, pose) in enumerate(sequence, start=1):
        compact = ", ".join(f"{motor}={pose[motor + '.pos']:.1f}" for motor in MOTORS)
        print(f"  {index:02d}. {name}: {compact}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--color", choices=sorted(COLOR_TO_ZONE), default="red")
    parser.add_argument("--pose-file", default="decision_action_poses.json")
    parser.add_argument("--port", default="/dev/ttyACM0")
    parser.add_argument("--id", default="my_so_follower")
    parser.add_argument("--execute", action="store_true", help="Actually send actions to the SO101 arm.")
    parser.add_argument("--record-pose", help="Record the current robot pose under this name and exit.")
    parser.add_argument("--gripper-open", type=float, default=80.0)
    parser.add_argument("--gripper-closed", type=float, default=20.0)
    parser.add_argument("--step-s", type=float, default=0.04)
    parser.add_argument("--max-delta", type=float, default=2.0)
    args = parser.parse_args()

    pose_file = Path(args.pose_file)
    poses = load_poses(pose_file)
    using_demo_poses = False

    if args.record_pose:
        robot = make_robot(args.port, args.id)
        robot.connect(calibrate=True)
        try:
            poses[args.record_pose] = read_current_pose(robot)
            save_poses(pose_file, poses)
            print(f"Recorded pose '{args.record_pose}' to {pose_file}")
        finally:
            robot.disconnect()
        return

    if not poses and not args.execute:
        poses = make_demo_poses()
        using_demo_poses = True

    sequence = build_sequence(
        color=args.color,
        poses=poses,
        gripper_open=args.gripper_open,
        gripper_closed=args.gripper_closed,
    )
    if using_demo_poses:
        print("Using built-in fake poses for dry-run explanation only.")
    print_sequence(args.color, sequence)

    if not args.execute:
        print("\nDry-run only. Add --execute to send this sequence to the robot.")
        return

    robot = make_robot(args.port, args.id)
    robot.connect(calibrate=True)
    try:
        execute_sequence(robot, sequence, step_s=args.step_s, max_delta=args.max_delta)
    finally:
        robot.disconnect()


if __name__ == "__main__":
    main()
