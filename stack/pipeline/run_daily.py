"""Exercise: Run the day in order

Your task: finish run_daily(). It must
1. wrap the work in `with record_run(day):`,
2. for every step in STEPS, in order: print(f"[{day}] {step}", flush=True), so you see where it is,
   then call run_step(step, day.isoformat()),
3. stop at the first step that fails. run_step raises an error, so do not catch it here.
And finish the bottom of the file: when a step fails, the program must end with an exit code that
is not 0. A scheduler reads the exit code, not your messages. sys.exit("message") ends with 1.

The API must be running in another tab.
Try it, from the stack folder:   uv run python -m pipeline.run_daily --day 2020-01-08
You should see first:
    [2020-01-08] ingest
    2020-01-08: 26 bookings changed
    [2020-01-08] load
Then the output of dbt. Its last line has PASS=18 and ERROR=0.
"""

import argparse
import subprocess
import sys
from datetime import date

from pipeline.run_log import record_run
from pipeline.steps import STEPS, run_step


def run_daily(day: date) -> None:
    raise NotImplementedError("write run_daily()")  # TODO


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=date.fromisoformat, required=True, help="YYYY-MM-DD")
    args = parser.parse_args()
    try:
        run_daily(args.day)
    except (subprocess.CalledProcessError, NotImplementedError) as error:
        print(f"Run for {args.day} failed: {error}")  # TODO: a failed run must not exit with 0
