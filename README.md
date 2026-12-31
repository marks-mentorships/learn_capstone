# Capstone: one stack end to end

An interactive, rustlings-style course in your terminal. You build one small analytics stack, from an app's booking API to a dashboard, and finish with a repo of your own that you can show.

The company rents out homestays in Hanoi. Marketing says the quarter's revenue was 1.20M. Sales says 1.35M. You build the pipeline that gives everybody the same number, and you can prove where it comes from.

## Who it is for

Students and people at the start of a career as data analyst, analytics engineer or data engineer. You should be able to use a terminal, commit with Git, write a `select` with a join, and read a short Python function. You do not need to know DuckDB, dbt, Airflow or Streamlit: the course teaches what this project needs.

## What you will build

- **Ingestion** in plain Python: three files and a paged API into DuckDB, with retries, transactions and an upsert
- **Models** in dbt: staging, a star schema, data tests, and one table with the agreed revenue
- **A daily run** with a run log and backfills, then the same run as an Airflow DAG
- **A dashboard** in Streamlit that shows the number, its definition and how fresh it is
- **Tests and CI**, in a repo of your own that works from a fresh clone

Everything runs on your laptop. You need no cloud account and no Docker. The API is a small program in the repo.

## What you need

| | |
|---|---|
| Computer | A Mac, or Windows with WSL (Ubuntu). About 1 GB of free disk space |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | It installs Python 3.12 and every tool of the course |
| git | With your name and email set. [learn_terminal](https://github.com/marks-mentorships/learn_terminal) shows how |
| Free ports | 8765 for the booking API and 8501 for the dashboard |

## Start

```bash
cd ~
git clone https://github.com/marks-mentorships/learn_capstone.git
cd learn_capstone
uv sync
uv run capstone-learn
```

`uv sync` downloads several hundred MB the first time. On Windows, run these commands in Ubuntu (WSL), not in PowerShell, and keep the folder in your Linux home folder, not under `/mnt/c`.

To come back later: `cd ~/learn_capstone`, then `uv run capstone-learn`. The course remembers where you stopped.

## How it works

The course runs in one terminal tab. You work in a second one, in `~/learn_capstone/stack`. From Stage 0 on, a third tab runs the booking API.

- **Lessons:** press `l` to open the page in your browser. Read it, then press `n`.
- **Exercises:** each one is a file of the project. Its header tells you what to do. Edit it, then press `v` to check it. `h` shows three hints.
- **Checkpoints:** most stages end with one. It looks at your real warehouse, not at a copy.
- **Skip:** `s` skips an exercise you can already do. Later stages need the file, so copy it from `solutions/` to the same path in `stack/`. The `Try it` commands use your own warehouse, so also run the commands of a skipped exercise or checkpoint that load or build data.

| Key | Action |
| --- | --- |
| `l` | Open the lesson in your browser |
| `v` | Check your work |
| `h` | Show hints |
| `n` / `p` | Next / previous item |
| `s` | Skip this exercise |
| `c` | Open the full curriculum in your browser |
| `x` | Put this exercise's file back to how it was |
| `r` | Reset progress: start again at the first item. Your files stay as they are |
| `q` | Quit |

`uv run capstone-learn list` shows every item with its number. `uv run capstone-learn --go 16` opens the course at item 16. `uv run capstone-learn quiz` asks the questions of all stages, from Stage 0 on; `q` stops it. To take the quiz of one stage again, run `uv run capstone-learn quiz --stage 2`, with the number from the stage's title (the first stage is 0). `--go` changes where the course continues, so go back to your own item afterwards. `uv run capstone-learn doctor` checks that your computer has what the course needs.

## Study with an AI tutor

If you use an AI coding agent (Claude Code, Codex, Copilot, Cursor or Gemini CLI), the course has a tutor for it. Open the agent in the course folder and type:

```
tutor me
```

- The tutor is your reviewer. It asks a few questions about what you have built, one at a time, and again after each checkpoint.
- Say `I'm stuck` when an exercise does not pass. The tutor checks your file with the course's own check and helps you find the mistake. It does not hand you the solution.
- Say `resume` next time. The tutor keeps your skill map in `tutor-state.md`, a private file that git ignores.
- Say `just tell me` if you want the answer to one question anyway.

You do not need an agent for the course. Everything works without one.

## Stages

20 lessons and 40 exercises, with a quiz after every stage.

| Stage | Lessons | Exercises | What you have at the end |
| --- | --- | --- | --- |
| 0 Setup and orientation | 2 | 2 | Settings in one file, and a first answer from the API |
| 1 Load the files | 2 | 4 | Three files in DuckDB, all or nothing |
| 2 Ingest bookings from the API | 2 | 6 | A week of bookings, one row each, safe to load again |
| 3 Staging models with dbt | 2 | 6 | Clean, typed views over the raw tables |
| 4 The star schema | 2 | 4 | One fact table and three dimensions |
| 5 Tests and one revenue number | 2 | 4 | Tests that catch bad rows, and one table with revenue |
| 6 The daily run | 2 | 4 | A run log, and the whole quarter loaded |
| 7 Schedule it with Airflow | 2 | 3 | A tested DAG that runs your pipeline |
| 8 The dashboard | 2 | 4 | A page with the agreed number |
| 9 CI and ship | 2 | 3 | Your own repo, checked from a fresh clone |

## Where it fits

This is the last course of the path. Take the ones you need first:

1. [Terminal](https://github.com/marks-mentorships/learn_terminal)
2. [Git and GitHub](https://github.com/marks-mentorships/learn_git_github)
3. SQL
4. Python for data
5. Docker (this course does not use it, but most jobs do)
6. The tool courses: ingestion, data modeling and dashboards
7. **The capstone**

Steps 1 to 4 are enough to start. The tool courses go deeper into what you meet here.

Also online: [Snowflake](https://github.com/marks-mentorships/learn_snowflake), to run the same ideas in a cloud warehouse, and [AI agents](https://github.com/marks-mentorships/learn_ai_agents). The courses run on [learn_engine](https://github.com/marks-mentorships/learn_engine).

## For contributors

- [CLAUDE.md](CLAUDE.md) is the authoring guide, [SPEC.md](SPEC.md) the design of every item.
- `uv run pytest` walks the whole course: every untouched scaffold must fail its check and every solution must pass. It also tries known wrong answers. It takes about 10 minutes.
