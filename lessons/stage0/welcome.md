# What you will build

## The company

A company in Hanoi runs a **homestay** app. A homestay is a room or a home that a guest rents for a few nights. Guests book a **listing** (one place to stay) in the app. Every booking is a row.

Five people use those rows:

| Who | Job |
|---|---|
| Linh | Founder |
| Tuan | Engineer |
| An | Analyst |
| Hoa | Marketing |
| Bao | Sales |

The data covers the first quarter of 2020: January, February and March. Amounts are in US dollars.

## The question

Linh asks: "What was our revenue this quarter?"

Marketing answers 1.20M. Sales answers 1.35M. Both read the same bookings. They count different ones:

| Status of the booking | Amount | Marketing counts it | Sales counts it |
|---|---|---|---|
| paid | 1,200,000.00 | yes | yes |
| pending (booked, not paid yet) | 150,000.00 | no | yes |

No tool shows an error. There is just no agreed definition. In this project, **revenue** is the amount of bookings with status `paid`, counted on the day the guest paid.

## What you will build

![Data flows from the booking API and three files into raw tables, staging, a star schema and mart_daily_revenue inside one DuckDB file, then to a dashboard. Airflow starts it every day.](../../images/stage0/welcome/01_whole_stack.png)

The seven parts:

1. **Ingestion:** Python copies three files and the booking API into your database.
2. **Raw tables:** DuckDB, a database in one file, keeps the data as it arrived.
3. **Staging:** dbt, a tool that builds tables from SQL files, cleans the data and gives it types.
4. **Star schema:** one table of bookings, with tables that describe the listings, users and dates.
5. **Revenue table:** `mart_daily_revenue` holds revenue per day and city, and tests check it.
6. **Daily run:** one command loads a day, and Airflow, a scheduler, starts it every day.
7. **Dashboard:** a Streamlit page shows the number, its definition and how fresh it is.

## Follow one booking

User 5 books listing 2 on 2020-01-04 and pays the next day. This is booking 44. You will see it through the whole project. The output below comes from a finished copy of the project. You do not run these queries now.

**1. The booking API.** On 4 January the app's API (a program that answers requests for data) describes the booking like this:

```json
{
  "booking_id": 44,
  "user_id": 5,
  "listing_id": 2,
  "check_in": "2020-03-04",
  "nights": 2,
  "amount": "244.26",
  "status": "pending",
  "created_at": "2020-01-04T10:03:49Z",
  "paid_at": null,
  "updated_at": "2020-01-04T10:03:49Z"
}
```

**2. The three files.** They say who user 5 is and what listing 2 is:

```text
listings.csv    2,Rooftop Studio 2,Hanoi,112.00,2019-11-03
users.csv       5,guest_0005,VN,2019-11-15
city_sheet.csv  Hanoi;North;12.5
```

The city sheet is made by hand. It also has a row for `Hanio`, a typing mistake, with `12,5` in place of `12.5`.

**3. Raw.** After the guest pays on 5 January, the pipeline loads the change. The same row now says `paid`. It is still one row:

```text
┌────────────┬─────────┬────────────┬─────────┬─────────┬──────────────────────┐
│ booking_id │ user_id │ listing_id │ amount  │ status  │       paid_at        │
│   int32    │  int32  │   int32    │ varchar │ varchar │       varchar        │
├────────────┼─────────┼────────────┼─────────┼─────────┼──────────────────────┤
│         44 │       5 │          2 │ 244.26  │ paid    │ 2020-01-05T10:03:49Z │
└────────────┴─────────┴────────────┴─────────┴─────────┴──────────────────────┘
```

**4. Staging.** `amount` and `paid_at` were text (`varchar`). Now they are a number and a time:

```text
┌────────────┬───────────────┬─────────┬─────────────────────┐
│ booking_id │    amount     │ status  │       paid_at       │
│   int32    │ decimal(12,2) │ varchar │      timestamp      │
├────────────┼───────────────┼─────────┼─────────────────────┤
│         44 │        244.26 │ paid    │ 2020-01-05 10:03:49 │
└────────────┴───────────────┴─────────┴─────────────────────┘
```

**5. Star schema.** The booking table gets a `revenue` column. Listing 2 is described in its own table:

```text
┌────────────┬─────────┬────────────┬────────────┬───────────────┐
│ booking_id │ user_id │ listing_id │ paid_date  │    revenue    │
│   int32    │  int32  │   int32    │    date    │ decimal(12,2) │
├────────────┼─────────┼────────────┼────────────┼───────────────┤
│         44 │       5 │          2 │ 2020-01-05 │        244.26 │
└────────────┴─────────┴────────────┴────────────┴───────────────┘
┌────────────┬──────────────────┬─────────┐
│ listing_id │   listing_name   │  city   │
│   int32    │     varchar      │ varchar │
├────────────┼──────────────────┼─────────┤
│          2 │ Rooftop Studio 2 │ Hanoi   │
└────────────┴──────────────────┴─────────┘
```

**6. Revenue table.** Booking 44 is one of the two paid bookings behind Hanoi's number for 5 January:

```text
┌────────────┬─────────┬───────────────┬───────────────┐
│  date_day  │  city   │    revenue    │ paid_bookings │
│    date    │ varchar │ decimal(38,2) │     int64     │
├────────────┼─────────┼───────────────┼───────────────┤
│ 2020-01-05 │ Hanoi   │        402.52 │             2 │
└────────────┴─────────┴───────────────┴───────────────┘
```

**7. Dashboard.** It reads this table. The 244.26 is now part of the quarter's 1,200,000.00.

## What you need to know first

You need to do four things already. Each link is a course that teaches it:

- Use a terminal: [learn_terminal](https://github.com/marks-mentorships/learn_terminal).
- Commit with Git: [learn_git_github](https://github.com/marks-mentorships/learn_git_github).
- Write a `select` with a join: [learn_sql](https://github.com/marks-mentorships/learn_sql).
- Read a short Python function: [learn_python](https://github.com/marks-mentorships/learn_python).

You do not need to know DuckDB, dbt, Airflow or Streamlit. This course teaches what the project needs.

## How long it takes and what you keep

The course has 10 stages, numbered 0 to 9: 20 lessons and 40 exercises. You can quit at any time and the course remembers your place.

At the end you have a Git repo of your own with the whole stack in it. You can show it to other people.

## Common mistakes

- **Counting pending bookings as revenue.** It gives 1,350,000.00 in place of 1,200,000.00, with no error message.
- **Counting booking 44 on 4 January.** The guest paid on 5 January, so the money counts on 5 January.
- **Trying to learn every tool first.** Start the project. Each lesson teaches what the next exercise needs.

Press `n` to move on.
