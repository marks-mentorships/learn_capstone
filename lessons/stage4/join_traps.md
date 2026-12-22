# Joins that change the total

A join can change a total without any error. The query runs, the number looks normal, and it is wrong.

## Fan-out: one row matches two

A **fan-out** happens when one row on the left matches two or more rows on the right. The left row is repeated, once for each match. Every number on it is added again.

The city sheet has Hanoi three times: `Hanoi`, `Hanio` and `Hanoi`. Clean the spelling but keep all three rows, and each Hanoi listing matches three times:

![Listing 2 in Hanoi matches three sheet rows and becomes three result rows. Booking 44, revenue 244.26, now adds up to 732.78.](../../images/stage4/join_traps/01_fan_out.png)

## The fan-out, measured

These queries only read. They rebuild the mistake inside the query, so your models stay as they are. Save the first one as `try.sql` in the `stack` folder (delete it when you are done) and run `uv run python tools/query.py try.sql` there. `sheet` is the city sheet with names cleaned and duplicates kept:

```sql
with sheet as (
    select case trim(city) when 'Hanio' then 'Hanoi' else trim(city) end as city, region
    from raw.city_sheet
)
select count(*) as listings_after_join, count(distinct l.listing_id) as real_listings
from analytics.stg_listings as l
left join sheet as s on s.city = l.city
```

```text
┌─────────────────────┬───────────────┐
│ listings_after_join │ real_listings │
│        int64        │     int64     │
├─────────────────────┼───────────────┤
│                 212 │           120 │
└─────────────────────┴───────────────┘
```

212 rows for 120 listings: Hanoi's 46 listings appear three times. Now join the bookings to those 212 rows:

```sql
with sheet as (
    select case trim(city) when 'Hanio' then 'Hanoi' else trim(city) end as city, region
    from raw.city_sheet
),
wide_listings as (
    select l.listing_id, l.city
    from analytics.stg_listings as l
    left join sheet as s on s.city = l.city
)
select count(*) as rows_counted, sum(f.revenue) as revenue
from analytics.fct_bookings as f
join wide_listings as w on w.listing_id = f.listing_id
```

For the whole quarter, which you load in Stage 6:

```text
┌──────────────┬───────────────┐
│ rows_counted │    revenue    │
│    int64     │ decimal(38,2) │
├──────────────┼───────────────┤
│        10745 │    2123354.64 │
└──────────────┴───────────────┘
```

The true total is 1,200,000.00 from 6,059 bookings. The join reports 2,123,354.64. Hoa would plan next quarter on 900,000 dollars that do not exist.

With only the first week loaded, you get 181 rows and 32249.02. The true values are 105 rows and 18756.02.

Your `stg_cities` prevents this. It uses `select distinct` after cleaning, so each city has one row.

## Lost rows: an inner join and a missing key

An **inner join** keeps only rows that match. Suppose someone deletes Hoi An from the sheet:

```sql
with sheet as (
    select * from analytics.stg_cities where city <> 'Hoi An'
)
select
    (select count(*) from analytics.stg_listings join sheet using (city)) as inner_join,
    (select count(*) from analytics.stg_listings left join sheet using (city)) as left_join
```

```text
┌────────────┬───────────┐
│ inner_join │ left_join │
│   int64    │   int64   │
├────────────┼───────────┤
│        105 │       120 │
└────────────┴───────────┘
```

The inner join drops 15 listings. Their bookings drop out of every report that joins through them. In the whole quarter, revenue falls from 1,200,000.00 to 1,042,288.14.

A left join keeps all 120. Hoi An then has an empty region, which you can see and fix.

## Count the rows before and after every join

This is the habit that catches both mistakes. Count the left table. Join. Count again.

- More rows than before: the right side has duplicate keys.
- Fewer rows than before: the join dropped rows with no match.

`count(*)` against `count(distinct booking_id)` also shows a fan-out.

## Fix the dimension, do not hide it

It is tempting to put `distinct` on the result. Do not. Here is `sum(distinct f.revenue)` on the fanned-out join, for the whole quarter:

```text
┌───────────────┐
│    revenue    │
│ decimal(38,2) │
├───────────────┤
│      77348.71 │
└───────────────┘
```

`distinct` removes equal **amounts**, also from different bookings. The answer went from too big to far too small.

Fix the table that has the duplicates, so that it has one row per key. The project already watches `listing_id` in `dim_listings` with a `unique` test. If the duplicate sheet rows reach `dim_listings`, `dbt build` fails:

```text
3 of 4 OK created sql table model analytics.dim_listings ....................... [OK 212 in 0.09s]
4 of 4 FAIL 46 unique_dim_listings_listing_id .................................. [FAIL 46 in 0.04s]
```

The table was built with 212 rows. The test then found 46 listing ids that appear more than once. You write more tests like this in Stage 5.

## Common mistakes

- **`join` where you need `left join`.** Plain `join` is an inner join.
- **Trusting a hand-made sheet.** It can hold the same city twice, or spell it in two ways.
- **Checking only that the query runs.** Both traps run without an error.

Press `n` and do the exercise.
