import pandas as pd

from pipeline.warehouse import connect


def list_cities() -> list[str]:
    with connect(read_only=True) as con:
        return [row[0] for row in con.execute("select distinct city from analytics.dim_listings order by city").fetchall()]


def daily_revenue(city: str | None = None) -> pd.DataFrame:
    with connect(read_only=True) as con:
        rows = con.execute(
            """
            select date_day, sum(revenue) as revenue, sum(paid_bookings) as paid_bookings
            from analytics.mart_daily_revenue
            where ? is null or city = ?
            group by date_day
            order by date_day
            """,
            [city, city],
        ).fetchall()
    frame = pd.DataFrame(rows, columns=["date_day", "revenue", "paid_bookings"])
    return frame.astype({"revenue": float, "paid_bookings": int})
