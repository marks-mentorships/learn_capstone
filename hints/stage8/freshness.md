## Hint 1

Two different questions: which is the latest day that worked, and how did the last run go? One is about `run_day`, the other about `started_at`.

## Hint 2

Fetch all runs with `order by started_at desc`. The first row is the last run. For the day, take `max()` of the days with the status `success`.

## Hint 3

`loaded = [day for day, status in runs if status == "success"]`. If it is empty, return the error. `through = f"Data through {max(loaded)}"`. If `runs[0][1] == "success"`, return `"ok", through`. Otherwise add `. The last run, for {runs[0][0]}, did not finish`.
