# Which day does a run load?

A scheduled run starts at some time. It must load one day of bookings. These are not the same date.

## A day can only be loaded when it is over

On 10 January at 00:00, the 10th has only begun. Bao can still sell a booking at 23:00. A run can load the 10th completely only after the 10th ends. So the run that loads 10 January starts on 11 January.

## The data interval

A schedule is a clock that ticks. The **data interval** of a run goes from the previous tick to this one. The run starts when its interval **ends**.

Your DAG uses this schedule:

```python
CronDataIntervalTimetable("0 1 * * *", timezone="UTC")
```

`"0 1 * * *"` is **cron** text: minute 0, hour 1, every day. So the clock ticks at 01:00 UTC.

The run that starts on 11 January at 01:00 covers 10 January 01:00 to 11 January 01:00. **`ds`** is the date where the interval starts, as text: `2020-01-10`.

![A time line with ticks at 01:00 on 10, 11 and 12 January. The interval from the 10th to the 11th is highlighted. The run starts at its end, and ds is the date at its start: 2020-01-10.](../../images/stage7/which_day/01_data_interval.png)

The interval only picks the date. Your pipeline does not load "01:00 to 01:00". `ingest --day 2020-01-10` asks the API for the calendar day 10 January.

## The trap: `"@daily"` and plain cron text

In Airflow 3, `schedule="@daily"` and `schedule="0 1 * * *"` make runs **without** an interval. Start and end are the same moment. `ds` is the day the run starts.

So a run that starts on 11 January loads the 11th, which has only begun. The run is green and the bookings of the day are missing. No error message tells you.

In Airflow 2, the same text gave the day before. Old examples on the internet still assume that, so they mislead.

## `{{ ds }}`, not today's date

`{{ ds }}` is a placeholder in the command. Airflow fills it in when the task runs:

```python
bash_command="python -m pipeline.steps ingest --day {{ ds }}"
```

Each run keeps its own `ds`. If Tuan reruns the run for 10 January a week later, `ds` is still `2020-01-10`.

`date.today()` gives the date of the computer now. A rerun would load a different day each time. Here is the same step for a date with no bookings in our data. Run it from `~/learn_capstone/stack`, with the API running:

```bash
uv run python -m pipeline.steps ingest --day 2026-12-22
```

```text
2026-12-22: 0 bookings changed
```

The exit code is 0, so a scheduler counts this as a success. If the run was meant to load 10 January, that day is still missing, and nothing failed.

## `catchup=False` and `max_active_runs=1`

With `catchup=True`, a scheduler creates one run for every missed tick since `start_date`. For this DAG that is 91 runs. With `catchup=False`, it skips the old ticks and goes on from the latest one.

Your DAG also has an `end_date` in 2020, because the data ends there. With `catchup=False`, switching it on in a scheduler today would create no runs.

`max_active_runs=1` allows one run of this DAG at a time. A DuckDB file lets only one program write, so two runs at once would fail.

## Worked example

Two schedules, both ticking at 01:00. We asked Airflow 3.4.1 for the run that starts on 11 January at 01:00:

| Schedule | Run starts | Interval start | `ds` |
|---|---|---|---|
| `CronDataIntervalTimetable("0 1 * * *", timezone="UTC")` | 11 Jan 01:00 | 10 Jan 01:00 | `2020-01-10` |
| `"0 1 * * *"` (plain text) | 11 Jan 01:00 | 11 Jan 01:00 | `2020-01-11` |

`"@daily"` behaves like the second row, but ticks at 00:00. Its run that starts on 11 January at 00:00 has `ds` `2020-01-11`.

## Common mistakes

- Writing `schedule="@daily"` because an old example does.
- Thinking `ds` is the day the run starts. With your timetable it is the day before.
- Calling `date.today()` in a DAG or a pipeline step.
- Writing `{{ ds }}` inside an f-string. Python turns `{{` into `{`, and Airflow no longer sees the placeholder.

Press `n` and do the exercise.
