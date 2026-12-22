"""Exercise: Test the pipeline from end to end

The `stack` fixture gives each test an empty temporary warehouse and a running API. It has
    stack.run_day("2020-01-04")   runs your whole daily pipeline for that day
    stack.query("select ...")     returns the rows, as a list of tuples

Your task: write two tests.
1. test_rerun_changes_nothing: run 2020-01-04, note the number of rows and the sum of revenue in
   analytics.fct_bookings, run the same day again, and check that both are the same.
2. test_only_paid_bookings_count: run 2020-01-04, and check that the sum of revenue in
   analytics.mart_daily_revenue equals the sum of amount in raw.bookings for the status paid.
   amount is text there: cast(amount as decimal(12, 2)).

The check runs your tests against a good stack, where they must pass, and against two broken ones,
where the right test must fail.

Try it, from the stack folder:   uv run pytest tests/test_pipeline.py
You should see:   2 passed
"""


def test_rerun_changes_nothing(stack):
    raise NotImplementedError  # TODO


def test_only_paid_bookings_count(stack):
    raise NotImplementedError  # TODO
