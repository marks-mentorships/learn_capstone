# Grain, facts and dimensions

Hoa asks how many nights were booked in Hoi An. The nights are on the bookings. The city is on the listings. In this stage you put them in tables that are easy to join.

## Grain: what one row is. Write it down first

The **grain** of a table is what one row stands for. Write it down before you write the query.

| Table | Grain | Rows |
|---|---|---|
| `fct_bookings` | one row per booking | one per booking you have loaded |
| `dim_listings` | one row per listing | 120 |
| `dim_users` | one row per user | 1,500 |
| `dim_dates` | one row per day, 1 January to 31 March 2020 | 91 |

If you know the grain, you can test it. After you build `fct_bookings`, the two numbers here must be equal:

```sql
select count(*) as all_rows, count(distinct booking_id) as bookings from analytics.fct_bookings
```

```text
┌──────────┬──────────┐
│ all_rows │ bookings │
│  int64   │  int64   │
├──────────┼──────────┤
│      105 │      105 │
└──────────┴──────────┘
```

105 is the first week of bookings. If you loaded more days, your number is bigger.

## Facts and dimensions

A **fact** table holds events with numbers. A booking is an event. `nights`, `amount` and `revenue` are its numbers.

A **dimension** table describes the things in those events: the listing, the user and the day. You group and filter by its columns, such as `city` or `is_weekend`.

Here is booking 44 in `fct_bookings`:

```text
┌────────────┬─────────┬────────────┬──────────────┬────────────┬─────────┬────────┬───────────────┬───────────────┐
│ booking_id │ user_id │ listing_id │ created_date │ paid_date  │ status  │ nights │    amount     │    revenue    │
│   int32    │  int32  │   int32    │     date     │    date    │ varchar │ int32  │ decimal(12,2) │ decimal(12,2) │
├────────────┼─────────┼────────────┼──────────────┼────────────┼─────────┼────────┼───────────────┼───────────────┤
│         44 │       5 │          2 │ 2020-01-04   │ 2020-01-05 │ paid    │      2 │        244.26 │        244.26 │
└────────────┴─────────┴────────────┴──────────────┴────────────┴─────────┴────────┴───────────────┴───────────────┘
```

It holds keys (`user_id`, `listing_id`, two dates) and numbers. It holds no city. The city is in `dim_listings`, under the key `listing_id`.

`revenue` is the team's rule: the amount when the booking is paid, otherwise 0. It is written here and nowhere else. Later models only add up this column.

## Why a star

![fct_bookings in the middle with one row per booking and the values of booking 44. Arrows go to dim_listings on listing_id, to dim_users on user_id and to dim_dates on created_date or paid_date.](../../images/stage4/grain_and_star/01_star.png)

This shape is a **star schema**. The fact is in the middle and the dimensions are around it. Any question needs one join from the fact to each dimension it uses. An, the analyst, does not have to remember a chain of five tables.

## A date table, for days with no bookings

`fct_bookings` only has days on which something happened. A day with no sales has no row, so a chart would skip it. `dim_dates` has every day. Start from it and use a left join:

```sql
select d.date_day, d.day_name, d.is_weekend,
       count(f.booking_id) as paid_that_day, coalesce(sum(f.revenue), 0) as revenue
from analytics.dim_dates as d
left join analytics.fct_bookings as f on f.paid_date = d.date_day
where d.date_day between date '2020-01-01' and date '2020-01-10'
group by all
order by d.date_day
```

```text
┌────────────┬───────────┬────────────┬───────────────┬───────────────┐
│  date_day  │ day_name  │ is_weekend │ paid_that_day │    revenue    │
│    date    │  varchar  │  boolean   │     int64     │ decimal(38,2) │
├────────────┼───────────┼────────────┼───────────────┼───────────────┤
│ 2020-01-01 │ Wednesday │ false      │             9 │       2270.34 │
│ 2020-01-02 │ Thursday  │ false      │            10 │       1962.60 │
│ 2020-01-03 │ Friday    │ false      │            11 │       2686.60 │
│ 2020-01-04 │ Saturday  │ true       │            12 │       2451.12 │
│ 2020-01-05 │ Sunday    │ true       │            10 │       2014.08 │
│ 2020-01-06 │ Monday    │ false      │            15 │       3561.90 │
│ 2020-01-07 │ Tuesday   │ false      │            15 │       3809.38 │
│ 2020-01-08 │ Wednesday │ false      │             0 │          0.00 │
│ 2020-01-09 │ Thursday  │ false      │             0 │          0.00 │
│ 2020-01-10 │ Friday    │ false      │             0 │          0.00 │
└────────────┴───────────┴────────────┴───────────────┴───────────────┘
  10 rows                                                   5 columns
```

8 to 10 January show 0 because only the first week is loaded. The days are still there.

## Our keys come from the app

`booking_id`, `listing_id` and `user_id` are made by the app and never change. We use them as they are. Some keys do change, or clash between two systems. Then you make your own. The data modeling course explains when.

## Dimensions join later

`fct_bookings` joins nothing. It does not copy the city or the listing name. You join a dimension when a question needs it. If a listing gets a new name, only `dim_listings` changes.

## Worked example: nights in Hoi An

Run this after you finish the three exercises of this page. Your warehouse needs the three tables it reads. Save the query as `try.sql` in the `stack` folder:

```sql
select sum(f.nights) as nights
from analytics.fct_bookings as f
join analytics.dim_listings as d on d.listing_id = f.listing_id
where d.city = 'Hoi An'
```

From the `stack` folder:

```bash
uv run python tools/query.py try.sql
```

```text
┌────────┐
│ nights │
│ int128 │
├────────┤
│     58 │
└────────┘
```

One join and one `sum`. `join` finds the listing of each booking, `where` keeps Hoi An, `sum` adds the nights. 58 is for the first week only. Delete `try.sql` when you are done with this stage.

## Common mistakes

- **No grain in your head.** A table with "one row per booking per night" looks almost the same and gives bigger sums.
- **Writing the revenue rule again.** `sum(amount)` counts pending, cancelled and refunded bookings too. Add up `revenue`.
- **Counting days from the fact.** A day with no bookings is missing there. Start from `dim_dates`.

Press `n` and do the exercise.
