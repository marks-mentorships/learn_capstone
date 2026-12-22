# Homestay analytics stack

A daily pipeline that turns a homestay app's bookings into one revenue number the whole team uses.

## How the data flows

1. Python loads three CSV files and one day of bookings from the API into DuckDB, schema `raw`.
2. dbt builds typed staging models, a star schema and `mart_daily_revenue`, and tests them.
3. Airflow runs both steps every day at 01:00 UTC. `pipeline.run_daily` does the same by hand.
4. Streamlit shows the revenue per day and city.

## Run it

```bash
uv venv --python 3.12
uv pip install -r requirements.txt
uv run python source_api/server.py    # leave it running, and use a second tab for the rest
uv run python -m pipeline.backfill --from 2020-01-01 --to 2020-03-31
uv run streamlit run dashboard/app.py
```

## What revenue means

The amount of bookings whose status is `paid`, counted on the day they were paid. Pending, cancelled and refunded bookings count as 0.
