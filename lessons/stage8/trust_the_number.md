# A number people can trust

Hoa and Bao now agree that the quarter made $1,200,000. Next week Bao opens the page again. Can he believe what he sees?

## Three questions every reader has

1. **What does the number mean?**
2. **How old is it?**
3. **Does it match the other page?**

A large number alone answers none of them.

![The same $1,200,000 on two pages. The left page shows only the number. The right page also shows Data through 2020-03-31 and the sentence that revenue counts paid bookings on the day they were paid. The two lines are highlighted.](../../images/stage8/trust_the_number/01_two_pages.png)

## Say the definition on the page

Write it under the number, in words the reader uses:

> Revenue is the amount of bookings whose status is paid, counted on the day they were paid.

Without it, An may add the pending bookings and get $1,350,000. Both people then think the other one is wrong.

## Say through which day the data goes

The obvious idea is to take the newest date in the mart. **That gives a wrong answer without any error.**

The mart has one row for every day and city of the quarter, also for days with no data. Here the pipeline loaded 1 January to 30 March, and the run for 31 March failed. The query was run from Python with `connect(read_only=True)`:

```text
select city, revenue, paid_bookings from analytics.mart_daily_revenue
where date_day = '2020-03-31' order by city

[('Da Nang', Decimal('0.00'), 0), ('Hanoi', Decimal('0.00'), 0), ('Hoi An', Decimal('0.00'), 0), ('Saigon', Decimal('0.00'), 0)]
```

So `max(date_day)` in the mart says `2020-03-31`, although nothing was loaded for that day. The zeros look like a day without sales.

The pipeline already writes what happened in `ops.pipeline_runs`, the **run log**. Read that instead.

The log has two limits:

- A backfill logs only the ingest of each day. If the `load` or dbt step at its end fails, the days still say `success`. So read the end of every backfill's output.
- A run in Airflow writes its row in its last task, `transform`. If `ingest` or `load` fails there, the log gets no row, and the page still shows the last good day without a warning. You see that failure in Airflow.

## The run log after a failed 31 March

The newest run comes first. Your own log looks different, because your dates and results are your own:

```text
select run_day, status from ops.pipeline_runs order by started_at desc limit 3

(datetime.date(2020, 3, 31), 'failed')
(datetime.date(2020, 3, 30), 'success')
(datetime.date(2020, 3, 29), 'success')
```

At that moment the page should say:

> Data through 2020-03-30. The last run, for 2020-03-31, did not finish

Revenue through 30 March was $1,177,396. That number is still correct for what it covers. So **keep the old number and say that it is old**. Do not hide the page, and do not show the number as if it were complete.

After the run for 31 March succeeded, the same page showed $1,200,000 and `Data through 2020-03-31`.

## The last run and the newest day are two things

Somebody may load an old day again, for example 10 January. That run is the newest one in the log. The data still goes through 31 March.

- **How did the last run go?** Look at the run that *started* last (`started_at`).
- **Through which day do we have data?** Look at the latest *day* that succeeded (`run_day`).

## Read the shared table

The dashboard reads `analytics.mart_daily_revenue` and adds it up. It does not work revenue out again from the bookings.

If the page had its own formula, one day it would differ from the mart. Then Hoa and Bao would have two numbers again. With one shared table, a change to the definition happens in one place.

## Common mistakes

- **Taking the date from the mart.** It has rows for days that were never loaded.
- **Showing today's date.** The page was opened today. The data may be from last week.
- **Hiding a failed run.** The reader thinks the number is complete.
- **Working out revenue in the page.** Read the mart.

Press `n` and do the exercise.
