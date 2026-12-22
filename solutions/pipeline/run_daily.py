import argparse
import subprocess
import sys
from datetime import date

from pipeline.run_log import record_run
from pipeline.steps import STEPS, run_step


def run_daily(day: date) -> None:
    with record_run(day):
        for step in STEPS:
            print(f"[{day}] {step}", flush=True)
            run_step(step, day.isoformat())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=date.fromisoformat, required=True, help="YYYY-MM-DD")
    args = parser.parse_args()
    try:
        run_daily(args.day)
    except subprocess.CalledProcessError as error:
        sys.exit(f"Run for {args.day} failed: {error}")
