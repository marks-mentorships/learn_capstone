# Glossary

Words used in this course. The words every course shares (stage, item, lesson, exercise) are in the [engine glossary](https://github.com/marks-mentorships/learn_engine/blob/main/GLOSSARY.md).

## The course

**Stack**:
The set of tools that move data from the app to a number on a page. In this course it is also the folder `stack/`, which holds your whole project.

**Given file**:
A file of the project that is already finished. You read it and use it, but you do not edit it.

**Checkpoint**:
The exercise at the end of a stage. Most checkpoints look at your own files and your own warehouse, not at a temporary copy.

## Loading data

**Warehouse**:
The database that holds the data for analysis. Here it is one DuckDB file, `stack/warehouse/homestay.duckdb`.

**Raw layer**:
The tables that hold the data as it arrived, before any cleaning. When a later step has a mistake, you can build everything again from here.

**API**:
An address that a program calls to get data. The booking API answers with JSON.

**Page**:
One part of a long API answer. The booking API sends 10 bookings per page, so you ask for page after page until there is no next one.

**Window**:
The period you ask for, with a start that is included and an end that is not. One day is the window from that day to the next day.

**Retry**:
Sending a failed request again after a short wait. It helps with a server error such as 503, and not with a wrong request such as 400.

**Transaction**:
A group of changes that happen all together or not at all. If one of them fails, the database goes back to how it was.

**Upsert**:
Update the row if its key is already in the table, and insert it if it is not. It keeps one row per booking when a booking arrives again.

**Idempotent**:
Safe to run again. The second run leaves the same rows as the first.

## Modeling

**Model**:
A `select` in a `.sql` file. dbt runs it and saves the result as a table or a view.

**Source**:
A table that dbt reads but does not build. The raw tables are the sources of this project.

**Staging model**:
A view over one raw table that fixes names, types and spelling. Later models read staging, not raw.

**Grain**:
What one row of a table stands for. The grain of `fct_bookings` is one booking.

**Fact table**:
A table of events with numbers you can add up. Here it is `fct_bookings`.

**Dimension**:
A table that describes the things in the facts, such as listings, users and dates. You group and filter by its columns.

**Star schema**:
One fact table in the middle, joined to its dimensions by key.

**Fan-out**:
A join that repeats rows because the key is not unique on the other side. Sums get too big, and there is no error message.

**Mart**:
A table built for one question, ready for a dashboard. `mart_daily_revenue` holds the revenue of each city on each day.

**Data test**:
A query that looks for bad rows. dbt reports a failure when the query finds any.

**Revenue**:
The amount of the bookings with status `paid`, counted on the day they were paid. Pending, cancelled and refunded bookings do not count.

## Running it

**Run log**:
A table with one row for every run: which day, when it started and ended, and whether it worked. Here it is `ops.pipeline_runs`.

**Backfill**:
Running the pipeline for days in the past, one day after the other.

**DAG**:
A list of tasks and the order they run in, with no circles. Airflow reads it from a Python file.

**Scheduler**:
The program that starts a DAG at its planned times. In this course that program is part of Airflow.

**Freshness**:
How recent the data is. The dashboard shows it as the last day that was loaded.

**CI** (continuous integration):
A computer that runs your checks on every push. Here GitHub Actions does it.

**Fresh clone**:
A new copy of a repo from Git, with nothing extra from your laptop. If the project works there, nothing is missing from the repo.
