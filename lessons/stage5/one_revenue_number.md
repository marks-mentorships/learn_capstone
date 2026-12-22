# One revenue number

## Both queries were right

Hoa in marketing said the quarter made 1.20M dollars. Bao in sales said 1.35M. Linh asked which one is true.

Both queries ran without an error. Hoa added up **paid** bookings. Bao added up **paid and pending** bookings. Both called the result "revenue".

![Before: marketing sums paid bookings and shows 1.20M, sales sums paid and pending bookings and shows 1.35M, both from fct_bookings. After: both read mart_daily_revenue, where the rule is paid bookings on the day paid, and both show 1.20M](../../images/stage5/one_revenue_number/01_one_rule.png)

These totals are for the whole quarter, which you load in Stage 6. With only the first week loaded, the same two rules give 18756.02 and 23190.36.

## A metric is a rule

A **metric** is a number with a written rule. The rule says three things:

1. Which rows count.
2. Which column you add up.
3. Which date the number belongs to.

"Revenue" is only a name. Two people can give it two rules.

## Our rule

Revenue is the `amount` of bookings with the status `paid`, counted on the day of `paid_at`.

A pending booking is not revenue: no money has arrived. Booking 44 was made on 4 January and paid on 5 January. It counts on **5 January**.

## What a refund does

A refunded booking is no longer `paid`, so it leaves the total. It leaves the day it was **paid** on. An old day can go down.

Booking 31 paid 48.00 on 5 January and was refunded on 6 January. This is Hanoi on 5 January in `mart_daily_revenue`, before and after loading 6 January:

| Loaded up to | Status of booking 31 | revenue | paid_bookings |
|---|---|---|---|
| 5 January | paid | 550.52 | 4 |
| 6 January | refunded | 502.52 | 3 |

We accept this and we say so to the people who read the number. A report printed on the 5th does not match one printed on the 6th, and both are right for their day.

## Write the rule once

In Stage 4 you gave `fct_bookings` a `revenue` column:

```sql
case when status = 'paid' then amount else 0 end as revenue
```

Every later model adds up `revenue`. Nobody types the status rule again. A **mart** is a table built for readers. `mart_daily_revenue` has one row per day and city, and everybody reads it.

A day with no payments must still have its rows, with 0. So you start from all days and all cities, and attach the sums to them.

## Worked example: three rows, three sums

Three real rows from `fct_bookings`. They look the same with one week or the whole quarter loaded:

| booking_id | status | amount | revenue | paid_date |
|---|---|---|---|---|
| 31 | refunded | 48.00 | 0.00 | 2020-01-05 |
| 44 | paid | 244.26 | 244.26 | 2020-01-05 |
| 46 | pending | 147.14 | 0.00 | (empty) |

```sql
with three as (
    select * from analytics.fct_bookings where booking_id in (31, 44, 46)
)

select
    sum(amount) filter (where status = 'paid') as marketing,
    sum(amount) filter (where status in ('paid', 'pending')) as sales,
    sum(revenue) as agreed
from three
```

`filter (where ...)` makes one `sum` look at only some of the rows.

```
┌───────────────┬───────────────┬───────────────┐
│   marketing   │     sales     │    agreed     │
│ decimal(38,2) │ decimal(38,2) │ decimal(38,2) │
├───────────────┼───────────────┼───────────────┤
│        244.26 │        391.40 │        244.26 │
└───────────────┴───────────────┴───────────────┘
```

Sales is higher by 147.14, the pending booking. The refunded booking is in none of the three.

## Prove it: compare the end with the beginning

A join can double a booking. A filter can drop one. So the last test adds up the paid amounts in `raw.bookings`, adds up `revenue` in `mart_daily_revenue`, and fails when they differ. In raw, `amount` is text, so you cast it first.

## Common mistakes

- **Counting on `created_date`.** This is the quiet one. The total stays 18756.02 for the first week, so the raw-against-mart test **passes**. But the days are wrong: on 5 January Hanoi shows 346.52 instead of 502.52.
- Thinking the raw-against-mart test proves every row. It compares two totals only. Money on the wrong day or in the wrong city still passes.
- Using an inner join from days to payments. A day with no payments disappears from the chart.
- Writing `status = 'paid'` again in every query, instead of adding up `revenue`.

Press `n` and do the exercise.
