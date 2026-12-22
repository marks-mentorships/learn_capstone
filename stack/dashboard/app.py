"""Exercise: Build the dashboard

Streamlit runs this file from top to bottom each time somebody changes a filter.

Your task, below the title:
1. Call freshness(). Show the message with st.caption when the level is "ok", and with st.warning
   otherwise.
2. Add st.selectbox("City", ...) with "All cities" first, then list_cities().
3. Load daily_revenue() for the chosen city (None for "All cities").
4. Show st.metric("Revenue", ...) with the total as $1,200,000 (no cents) and
   st.metric("Paid bookings", ...) with the total as 4,779.
5. Show the daily revenue with st.line_chart(frame, x="date_day", y="revenue").
6. Say under the chart, with st.caption, what revenue means: which status counts, and on which
   day. The words "revenue" and "paid" must be in it.

Try it, from the stack folder:   uv run streamlit run dashboard/app.py
You should see:   the page at http://localhost:8501, with Revenue $1,200,000 and Paid bookings 4,779.
Stop it with Ctrl+C.
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so `pipeline` and `dashboard` import

from dashboard.data import daily_revenue, list_cities
from dashboard.freshness import freshness

st.title("Homestay revenue")

# TODO
