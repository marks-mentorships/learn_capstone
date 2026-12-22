# The Streamlit you need for this project

Hoa (marketing) and Bao (sales) will not write SQL. They need a page. **Streamlit** is a Python library that turns a Python file into a web page. This lesson covers only what your dashboard uses.

## A page is a script

A Streamlit page is a normal Python file. Streamlit runs it from the top to the bottom and draws what it meets.

When somebody changes a filter, Streamlit **runs the whole script again from the top**. It does not call one small function for the filter. The filter simply returns the new choice on this run.

![On the left a browser page with a City filter set to Hanoi and the number 46 listings. On the right the script. A blue arrow goes from the filter back to line 1 of the script, with the words runs again from the top highlighted.](../../images/stage8/dashboard_minimum/01_rerun.png)

So a normal variable does not remember anything between two runs. Every run reads the data again.

## A page with one filter

This example counts listings in one city. It is not one of your exercises. Make the file `dashboard/try_it.py` inside the `stack` folder:

```python
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline.warehouse import connect

print("the script runs from the top")
city = st.selectbox("City", ["Da Nang", "Hanoi", "Hoi An", "Saigon"])
with connect(read_only=True) as con:
    count = con.execute("select count(*) from analytics.dim_listings where city = ?", [city]).fetchone()[0]
st.metric("Listings", count)
```

The `sys.path` line lets a file in `dashboard/` import from `pipeline/`. Run it from the `stack` folder:

```bash
uv run streamlit run dashboard/try_it.py
```

Streamlit prints an address such as `http://localhost:8501` and usually opens your browser.

**WSL:** if no browser opens, copy the address into your Windows browser.

The page shows `25` for Da Nang. Choose Hanoi and it shows `46`. Watch the terminal: it prints `the script runs from the top` again.

Stop the page with `Ctrl + C`. Then delete the file:

```bash
rm dashboard/try_it.py
```

## The pieces you will use

| Call | What it draws |
|---|---|
| `st.title("Listings")` | The heading of the page |
| `st.selectbox("City", choices)` | A drop-down list. It **returns** the chosen value |
| `st.metric("Listings", "120")` | One large number with a label |
| `st.line_chart(frame, x="day", y="bookings")` | A line chart from two columns of a DataFrame |
| `st.caption("...")` | Small grey text |
| `st.warning("...")` | A coloured box that the reader notices |

`st.columns(2)` puts things side by side. It returns one object for each column, and you call the same functions on them:

```python
left, right = st.columns(2)
left.metric("Listings", "120")
right.metric("Cities", "4")
```

## Keep SQL out of the page

Your project has two files for two jobs:

- `dashboard/data.py` asks the warehouse and returns plain values or a DataFrame.
- `dashboard/app.py` draws the page. It has no SQL.

You can then test the numbers without opening a page.

## Open, read, close

A DuckDB file has **one writer or many readers**, never both, across programs.

- `connect(read_only=True)` opens the file for reading. Several readers can share it.
- While a reader has the file open, the pipeline cannot write. It stops with a message like this:

```text
RuntimeError: .../stack/warehouse/homestay.duckdb is open in another program. Close it and try again.
```

The `with` block closes the file when the block ends. So a dashboard that opens, reads and closes blocks the pipeline only for a moment. A dashboard that keeps one connection open blocks it all day.

A read-only connection also cannot change data by mistake.

## Never paste a filter into SQL

A filter is input from a user. Treat it as data, never as SQL text. Put a `?` in the query and pass the value in a list:

```python
con.execute("select count(*) from analytics.dim_listings where city = ?", [city])
```

See what happens with the text `x' or '1'='1` as the city:

| How the query is built | Count |
|---|---|
| `f"... where city = '{city}'"` | `120`, every listing |
| `... where city = ?` with `[city]` | `0`, no city has that name |

The first query runs the user's text as SQL. The second one only compares it with city names.

## Format money

The warehouse returns a plain number. Format it for people with an f-string:

```python
total = 1234567.891
f"${total:,.0f}"    # '$1,234,568'
```

`,` adds the thousands separators. `.0f` drops the cents.

## Common mistakes

- **Expecting a variable to survive a filter change.** The script starts again, so the variable starts again too.
- **Keeping a connection open.** The next pipeline run fails because the file is in use.
- **Building SQL with an f-string.** Use `?` and a list.
- **Running `python dashboard/app.py`.** That does not open a page. Use `uv run streamlit run dashboard/app.py`.

To learn more about dashboards, see [learn_dashboards](https://github.com/marks-mentorships/learn_dashboards).

Press `n` and do the exercise.
