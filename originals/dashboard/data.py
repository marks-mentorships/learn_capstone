"""Exercise: Read the numbers for the dashboard

The dashboard never works out revenue. It reads analytics.mart_daily_revenue and adds it up.

Your task: finish both functions.
list_cities() returns the city names from analytics.dim_listings, each once, in alphabetical order.
daily_revenue(city) returns a DataFrame with one row per day, ordered by day, and the columns
date_day, revenue and paid_bookings. With city=None it adds up all cities.
Pass the city as a ? parameter. Never put it into the SQL text yourself.
Open the warehouse with connect(read_only=True), so an open dashboard cannot change it.

Try it, from the stack folder:   uv run python -c "from dashboard.data import *; print(list_cities(), daily_revenue().revenue.sum())"
You should see, with the whole quarter loaded:   ['Da Nang', 'Hanoi', 'Hoi An', 'Saigon'] 1200000.0
"""

import pandas as pd

from pipeline.warehouse import connect


def list_cities() -> list[str]:
    return []  # TODO


def daily_revenue(city: str | None = None) -> pd.DataFrame:
    rows = []  # TODO: con.execute(sql, [parameters]).fetchall()
    frame = pd.DataFrame(rows, columns=["date_day", "revenue", "paid_bookings"])
    return frame.astype({"revenue": float, "paid_bookings": int})  # DECIMAL to float, for the chart only
