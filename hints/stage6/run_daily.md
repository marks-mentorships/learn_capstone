## Hint 1

Two lines around one call: a `with` and a `for`. `run_step` raises an error when a step fails, and an error leaves both.

## Hint 2

Do not write `try` inside `run_daily`. The `except` at the bottom is the place, and it has to end the program with `sys.exit(...)`.

## Hint 3

`with record_run(day):`, inside it `for step in STEPS:`, inside it `print(f"[{day}] {step}", flush=True)` and `run_step(step, day.isoformat())`. At the bottom, replace `print(` with `sys.exit(`.
