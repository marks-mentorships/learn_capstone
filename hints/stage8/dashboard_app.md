## Hint 1

Work from the top of the list and look at the page after each step. Streamlit offers to run it again when you save.

## Hint 2

`st.selectbox` returns the choice. Turn "All cities" into `None` before you call `daily_revenue`. `[*a, *b]` joins two lists.

## Hint 3

`choice = st.selectbox("City", ["All cities", *list_cities()])`, `frame = daily_revenue(None if choice == "All cities" else choice)`, `st.metric("Revenue", f"${frame['revenue'].sum():,.0f}")`. The bookings use `:,` without `.0f`.
