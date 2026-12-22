-- Exercise: dim_dates
--
-- Grain: one row per day, from 2020-01-01 to 2020-03-31, 91 rows. A day with no bookings still
-- has a row, so a chart shows zero instead of skipping the day.
--
-- Your task: return
--   date_day      date
--   month_start   date, the first day of that month
--   day_name      text, such as Saturday
--   is_weekend    true on Saturday and Sunday
-- range(start, stop, interval 1 day) makes a list and leaves `stop` out. unnest() turns the list
-- into rows. Look at date_trunc, dayname and isodow (Monday is 1, Sunday is 7).
--
-- Try it, from stack/transform:   uv run dbt build --select dim_dates

select cast(unnest(range(date '2020-01-01', date '2020-01-08', interval 1 day)) as date) as date_day
