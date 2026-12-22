import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so `pipeline` and `dashboard` import

from dashboard.data import daily_revenue, list_cities
from dashboard.freshness import freshness

st.title("Homestay revenue")

level, message = freshness()
if level == "ok":
    st.caption(message)
else:
    st.warning(message)

choice = st.selectbox("City", ["All cities", *list_cities()])
frame = daily_revenue(None if choice == "All cities" else choice)

left, right = st.columns(2)
left.metric("Revenue", f"${frame['revenue'].sum():,.0f}")
right.metric("Paid bookings", f"{frame['paid_bookings'].sum():,}")
st.line_chart(frame, x="date_day", y="revenue")
st.caption("Revenue is the amount of bookings whose status is paid, counted on the day they were paid.")
