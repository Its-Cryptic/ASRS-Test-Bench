"""ASRS test bench demo: home, move each axis out and back, and log what the
controller reports to a CSV file.

    python asrs_demo.py                          # simulation
    python asrs_demo.py --online                 # real ASRS, read-only
    python asrs_demo.py --online --allow-motion  # real ASRS with motion
                                                 # (permission + someone at the e-stop)
"""
from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

from usbc import Controller, Sample

TEST_MOVES = {1: 10000, 2: 5000, 3: 2000}

LOG_DIR = Path(__file__).resolve().parent / "logs"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--online", action="store_true", help="use the real ASRS")
    parser.add_argument("--allow-motion", action="store_true",
                        help="allow moving the real ASRS")
    parser.add_argument("--speed", type=int, default=30, help="speed percent (default 30)")
    args = parser.parse_args()

    rows: list[tuple[str, Sample]] = []   # (test step, joint sample)
    step = "idle"

    with Controller(mode="online" if args.online else "sim",
                    allow_motion=args.allow_motion) as asrs:
        print(f"Connected: {asrs.mode} mode, {asrs.num_axes} axes, "
              f"emergency stop {'ON' if asrs.emergency else 'off'}")
        print(f"Position:  {asrs.position().joints}")
        asrs.on_joints(lambda sample: rows.append((step, sample)))

        if asrs.allow_motion:
            asrs.control_on()
            step = "home"
            started = time.time()
            asrs.home()
            home = asrs.position().joints
            print(f"Homed in {time.time() - started:.1f} s at {home}")
            asrs.speed(args.speed)

            for axis, distance in TEST_MOVES.items():
                for direction, delta in (("out", distance), ("back", -distance)):
                    step = f"axis{axis}_{direction}"
                    count_before, started = len(rows), time.time()
                    asrs.move_relative(axis, delta)
                    elapsed = time.time() - started
                    updates = len(rows) - count_before
                    print(f"Axis {axis} {direction:>4} {delta:+7d}: {elapsed:5.2f} s, "
                          f"{updates} updates, at {asrs.position().joints}")

            drift = [now - then for now, then in zip(asrs.position().joints, home)]
            print(f"Back at home, offset from start: {drift}")
        else:
            print("Read-only: skipping motion (add --allow-motion to move the robot).")

        step = "stream"
        samples = list(asrs.stream("joints", seconds=3))
        print(f"Streamed {len(samples)} joint samples in 3 s "
              f"({len(samples) / 3:.1f} per second)")
        rows.extend(("stream", s) for s in samples)

    LOG_DIR.mkdir(exist_ok=True)
    log_file = LOG_DIR / time.strftime("asrs_%Y%m%d_%H%M%S.csv")
    with open(log_file, "w", newline="") as f:
        writer = csv.writer(f)
        width = max((len(s.values) for _, s in rows), default=0)
        writer.writerow(["time", "step"] + [f"joint{i + 1}" for i in range(width)])
        for label, sample in rows:
            writer.writerow([f"{sample.time:.3f}", label] + sample.values)
    print(f"Logged {len(rows)} samples to {log_file}")


if __name__ == "__main__":
    main()