"""Exercise: Upsert the bookings

A booking changes: pending on Monday, paid on Tuesday. raw.bookings keeps one row per booking,
its latest version.

Your task: finish the UPSERT statement, so that
1. a new booking_id is inserted,
2. an existing booking_id has all its other columns updated from the new row, _loaded_at included,
3. an older version never overwrites a newer one. Compare updated_at. The API always writes it as
   YYYY-MM-DDTHH:MM:SSZ, so comparing the text compares the times.
Rule 3 matters when you load an old day again: booking 44 was pending on 4 January and is paid now.

In DuckDB: insert ... on conflict (booking_id) do update set column = excluded.column, ... where ...
`excluded` is the new row. The row already in the table is `bookings`.
excluded._loaded_at holds the time of this load: the insert does not name the column, so the new row
gets its default. A bare current_timestamp fails here, because DuckDB reads it as a column name.

There is nothing to run yet: press v. The next exercise is the first to use this statement.
"""

COLUMNS = ["booking_id", "user_id", "listing_id", "check_in", "nights", "amount",
           "status", "created_at", "paid_at", "updated_at"]

CREATE_TABLE = """
create table if not exists raw.bookings (
    booking_id integer primary key,
    user_id    integer,
    listing_id integer,
    check_in   varchar,
    nights     integer,
    amount     varchar,
    status     varchar,
    created_at varchar,
    paid_at    varchar,
    updated_at varchar,
    _loaded_at timestamp with time zone default current_timestamp
)
"""

UPSERT = """
insert into raw.bookings
    (booking_id, user_id, listing_id, check_in, nights, amount, status, created_at, paid_at, updated_at)
values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
on conflict (booking_id) do nothing
"""  # TODO: replace the last line


def upsert_bookings(con, rows: list[dict]) -> None:
    con.execute(CREATE_TABLE)
    if rows:
        con.executemany(UPSERT, [[row[c] for c in COLUMNS] for row in rows])
