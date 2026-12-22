"""Exercise: Say how fresh the number is

A dashboard that shows yesterday's number without saying so is worse than one that shows an error.

Your task: finish freshness(). Read ops.pipeline_runs and return a level and a message:
  ("error", "No successful run yet")          when no run in the table has the status success
  ("ok", "Data through 2020-03-31")           when the run that started last succeeded
  ("warning", "Data through 2020-03-30. The last run, for 2020-03-31, did not finish")
                                              when the run that started last failed or is still running
The day after "Data through" is the latest run_day with the status success.
Open the warehouse with connect(read_only=True).
The table exists once you have run pipeline.run_daily or pipeline.backfill (Stage 6).

Try it, from the stack folder:   uv run python -c "from dashboard.freshness import freshness; print(freshness())"
You should see, with the whole quarter loaded:   ('ok', 'Data through 2020-03-31')
"""

from pipeline.warehouse import connect


def freshness() -> tuple[str, str]:
    return "ok", "Data is fresh"  # TODO
