# Make it your own repo

## Why a repo of its own

Your project is in `~/learn_capstone/stack`, inside the course repo. GitHub reads workflows only from `.github/workflows` at the **top** of a repo, so your `ci.yml` does nothing there. The course repo also is not yours to show. You copy `stack/` out and make it a new repo. `stack/` never points outside itself, so the copy works.

![The course clone with stack inside it. An arrow copies stack to a new folder, homestay-stack. A highlighted fresh clone of it passes the checks, and an optional arrow goes to GitHub.](../../images/stage9/ship_it/01_own_repo.png)

## What goes in, and what stays out

**In:** code, SQL, the DAG, the tests, the workflow, `requirements.txt`, the files in `source/` and the README.

**Out:** `warehouse/` (your data, rebuilt by the pipeline), `.venv/` (installed packages), logs and caches.

The file `.gitignore` lists what git must skip. It is given.

## A README somebody can follow

A stranger reads `README.md` first. It answers four questions:

- What is this, and for whom?
- How does the data flow?
- How do I run it? Give the commands, in order.
- What does revenue mean?

`stack/README.md` has one `TODO` for each.

The new repo has no `pyproject.toml`, so `uv sync` does not work in it. A reader first makes a virtual environment and installs the requirements, with the same commands as your workflow. After that, `uv run` uses that `.venv`.

## Test it like a stranger

A **clone** is a new copy made from what is committed. Files you never added are not in it. So clone your repo into another folder, install, and run the checks there:

```bash
git clone ~/homestay-stack /tmp/stranger
cd /tmp/stranger
uv venv --python 3.12
uv pip install -r requirements.txt
uv run ruff check .
uv run pytest
```

The last two commands print, among other lines:

```text
All checks passed!
======================== 3 passed, 1 warning in 44.55s =========================
```

The warning is about the system locale and is harmless. You may not see it on your computer.

## Worked example

This is the new repo, after the copy and `git add .`:

```bash
cd ~/homestay-stack
git init -b main
git add .
git status
```

```text
On branch main

No commits yet

Changes to be committed:
  (use "git rm --cached <file>..." to unstage)
	new file:   .github/workflows/ci.yml
	new file:   .gitignore
	new file:   .streamlit/config.toml
	new file:   README.md
	new file:   checkpoints/stage0_api.yml
	new file:   checkpoints/stage1_files.sql
```

The list goes on. `warehouse/` is not in it. `git check-ignore` prints a path when git skips it:

```bash
git check-ignore warehouse
```

```text
warehouse
```

## Put it on GitHub (optional, not checked)

This needs a GitHub account and the `gh` tool, signed in. `--public` lets anyone see the code. `--source .` takes this folder, and `--push` uploads your commits:

```bash
gh repo create homestay-stack --public --source . --push
```

Then open the repo on GitHub and watch the **Actions** tab. The [Git and GitHub course](https://github.com/marks-mentorships/learn_git_github) explains pushes and pull requests.

## Say it in an interview

Keep it short, in this order:

1. **The question:** marketing said revenue was 1.20M, sales said 1.35M.
2. **The traps you handled:** loading a day twice, an old version undoing a new one, pending bookings counted as revenue, a join that changes the total.
3. **The one number:** 1.20M, the paid bookings, counted on the day they were paid. Once the repo is on GitHub, the rule that only paid bookings count is tested on every push.

## Where to go next

- [Terminal](https://github.com/marks-mentorships/learn_terminal) and [Git and GitHub](https://github.com/marks-mentorships/learn_git_github), for the daily tools.
- [Snowflake](https://github.com/marks-mentorships/learn_snowflake), to run the same ideas in a cloud warehouse.
- [AI agents](https://github.com/marks-mentorships/learn_ai_agents), when you want to build with language models.
- The data modeling course, for the star schema in depth.
- The ingestion, Docker and dashboards courses.

## Common mistakes

- Running `cp -R` when `~/homestay-stack` already exists. The copy lands in `~/homestay-stack/stack`, and the workflow is not at the top. Delete the old folder only if it holds nothing you want, then copy again.
- Editing a file after the commit and not committing again.
- Editing `stack/` in the course after the copy. The new repo does not change by itself.
- A README that says `uv sync`. This repo has no `pyproject.toml`.

Press `n` and do the exercise.
