#!/usr/bin/env python
"""Manual terminal jog control for an SO follower arm.

Run from this repository with:
    PYTHONPATH=/disk2/lerobot/src python manual_jog_so_follower.py --port /dev/ttyACM0
"""

import argparse
import sys
import termios
import tty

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

KEYMAP = {
    "a": ("shoulder_pan", -1),
    "z": ("shoulder_pan", 1),
    "s": ("shoulder_lift", -1),
    "x": ("shoulder_lift", 1),
    "d": ("elbow_flex", -1),
    "c": ("elbow_flex", 1),
    "f": ("wrist_flex", -1),
    "v": ("wrist_flex", 1),
    "g": ("wrist_roll", -1),
    "b": ("wrist_roll", 1),
    "k": ("gripper", -1),
    "m": ("gripper", 1),
}


def read_key() -> str:
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        return sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


def print_help() -> None:
    print(
        "\nKeys:\n"
        "  a/z shoulder_pan  -/+\n"
        "  s/x shoulder_lift -/+\n"
        "  d/c elbow_flex    -/+\n"
        "  f/v wrist_flex    -/+\n"
        "  g/b wrist_roll    -/+\n"
        "  k/m gripper       close/open\n"
        "  r   read current positions\n"
        "  h   help\n"
        "  q   quit\n"
    )


def print_positions(action: dict[str, float]) -> None:
    print("Current target:")
    for motor in MOTORS:
        print(f"  {motor:13s} {action[motor + '.pos']:8.2f}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", required=True, help="Serial port, e.g. /dev/ttyACM0 or /dev/ttyUSB0")
    parser.add_argument("--id", default="manual_so_follower", help="Calibration id/name")
    parser.add_argument("--step", type=float, default=2.0, help="Joint jog step in degrees")
    parser.add_argument("--gripper-step", type=float, default=2.0, help="Gripper jog step in normalized 0..100 units")
    args = parser.parse_args()

    cfg = SOFollowerRobotConfig(
        port=args.port,
        id=args.id,
        use_degrees=True,
        max_relative_target={motor: args.gripper_step if motor == "gripper" else args.step for motor in MOTORS},
    )
    robot = SOFollower(cfg)

    print("Connecting. If this arm is not calibrated yet, the calibration prompts will appear now.")
    robot.connect(calibrate=True)
    try:
        obs = robot.get_observation()
        action = {key: float(obs[key]) for key in robot.action_features}
        print_help()
        print_positions(action)

        while True:
            key = read_key()
            if key in {"q", "\x03"}:
                print("\nQuitting.")
                return
            if key == "h":
                print_help()
                continue
            if key == "r":
                obs = robot.get_observation()
                action = {name + ".pos": float(obs[name + ".pos"]) for name in MOTORS}
                print_positions(action)
                continue
            if key not in KEYMAP:
                continue

            motor, direction = KEYMAP[key]
            step = args.gripper_step if motor == "gripper" else args.step
            action[motor + ".pos"] += direction * step
            sent = robot.send_action(action)
            action.update(sent)
            print(f"{motor}: {action[motor + '.pos']:.2f}")
    finally:
        robot.disconnect()


if __name__ == "__main__":
    main()
