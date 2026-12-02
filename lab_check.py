"""Read-only lab check of the real ASRS. Never moves the robot.

    python lab_check.py            # status, position, and every stream for 3 s
    python lab_check.py --watch    # print status + position every second (Ctrl+C to stop)

Close SCORBASE first: only one program can hold the controller.
"""
from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

from usbc import Controller

LOG_DIR = Path(__file__).resolve().parent / "logs"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--watch", action="store_true",
                        help="print status and position every second")
    parser.add_argument("--sim", action="store_true", help="dry run in simulation")
    args = parser.parse_args()

    with Controller(mode="sim" if args.sim else "online") as asrs:   # read-only
        print(f"Mode {asrs.mode}, online OK {asrs.online}, emergency {asrs.emergency}")
        print(f"Config {asrs.config}")
        pos = asrs.position()
        print(f"Encoders {pos.encoders}\nJoints   {pos.joints}\nXYZ      {pos.xyz}")

        if args.watch:
            try:
                while True:
                    p = asrs.position()
                    print(f"{time.strftime('%H:%M:%S')}  emergency={asrs.emergency!s:5}  "
                          f"joints={p.joints}  errors={len(asrs.errors)}")
                    asrs.wait(1)
            except KeyboardInterrupt:
                pass
            return

        LOG_DIR.mkdir(exist_ok=True)
        log_file = LOG_DIR / time.strftime("lab_check_%Y%m%d_%H%M%S.csv")
        with open(log_file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["stream", "time", "values..."])
            for kind in ("joints", "encoders", "xyz", "position_error", "torque"):
                try:
                    samples = list(asrs.stream(kind, seconds=3))
                except Exception as exc:
                    print(f"{kind:15} FAILED: {exc}")
                    continue
                rate = len(samples) / 3
                last = samples[-1].values if samples else None
                print(f"{kind:15} {len(samples):3d} samples ({rate:4.1f}/s)  last={last}")
                for s in samples:
                    writer.writerow([kind, f"{s.time:.3f}", *s.values])
        print(f"Saved to {log_file}")
        if asrs.errors:
            print("Controller errors:", *asrs.errors, sep="\n  ")


if __name__ == "__main__":
    main()