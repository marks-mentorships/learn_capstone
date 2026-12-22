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
on conflict (booking_id) do update set
    user_id    = excluded.user_id,
    listing_id = excluded.listing_id,
    check_in   = excluded.check_in,
    nights     = excluded.nights,
    amount     = excluded.amount,
    status     = excluded.status,
    created_at = excluded.created_at,
    paid_at    = excluded.paid_at,
    updated_at = excluded.updated_at,
    _loaded_at = excluded._loaded_at
where excluded.updated_at >= bookings.updated_at
"""


def upsert_bookings(con, rows: list[dict]) -> None:
    con.execute(CREATE_TABLE)
    if rows:
        con.executemany(UPSERT, [[row[c] for c in COLUMNS] for row in rows])
