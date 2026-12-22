# learn_capstone: authoring guide

An interactive, rustlings-style CLI course (`capstone-learn`): one guided project that builds a small analytics stack for a homestay-booking company. It runs on **Mac** (zsh) and on **Windows through WSL** (Ubuntu, bash). It is the last course of the path. Learners have used the terminal, Git, SQL and Python. Each tool is taught here only as far as this project needs it; link to its course for more.

[SPEC.md](SPEC.md) is the design record: the dataset, the versions, the verifier and every item with its outline, check and hints. Read its section for an item before you write that item. If the course and the SPEC disagree, fix one of them in the same change.

The course runs on the shared engine (`learn_engine`). This repo holds the content, `verifier/`, `checks/` and a short `cli/main.py`. The clone lives at `~/learn_capstone`, and learners work in `~/learn_capstone/stack`.

## Files for one item

| What | Path |
|---|---|
| Lesson page | `lessons/stageN/<id>.md` and its built `.html` |
| Exercise file | `stack/<path>`: one file of the project. The task is in its header, then the scaffold |
| Original | `originals/<path>`: byte for byte the same as the exercise file. `x` and `reset` restore it |
| Solution | `solutions/<path>`: the finished file |
| Check | `checks/test_<id>.py`, named by `test:` on the item |
| Hints | `hints/stageN/<id>.md`: exactly 3 `## Hint N` sections |
| Quiz | `quiz/stageN.yaml`, attached to the stage's last item |
| Drawings | `images/stageN/<id>/NN_name.png` |

An exercise's `lesson:` points at the page that teaches it. One page serves several exercises, so there is no page per exercise. An `id` never changes: `progress.txt` stores it.

After writing Markdown, build the HTML: `uv run python build_lessons.py lessons/stageN/<id>.md`. Never edit `.html` by hand.

## The project in stack/

- One file belongs to one exercise. Never give two exercises the same file.
- A file that is not an exercise is **given**. Its header says "Given" and the learner does not edit it. `stack/README.md` is the exception: the learner writes it in `ship_repo`.
- Every scaffold must parse, and must not break the commands of earlier stages. dbt reads the whole project every time, so an unfinished model still has to be valid SQL.
- `stack/` must work outside this repo. No path may leave it, and `stack/requirements.txt` has the same versions as `pyproject.toml`.
- Commands run from `stack/`, and dbt commands from `stack/transform`. Say which in every instruction.
- No clock: never use `today()`, `now()` or `current_date` for data. All data is from the first quarter of 2020.
- Function names, arguments, table names and column names in the scaffolds are a contract with the later files and with the checks.

## Writing style

- Short, plain sentences. Active voice. One idea per sentence. Bold a term the first time you define it.
- Show the command or code, then say what each part does.
- Show real output. Run it and paste what you see. Never type a result by hand.
- Use the cast of the comic: **Linh** (founder), **Tuan** (engineer), **An** (analyst), **Hoa** (marketing), **Bao** (sales). Use booking 44 as the running example.
- Name the trap. Each stage has one mistake that gives a wrong number without an error message. Show the wrong number.
- Where Mac and WSL differ, write both, as `**Mac:** ...` and `**WSL:** ...` lines.
- No filler words, no hype, no em dashes.

**Lesson page:** `# Title`, short `##` sections in the order of the SPEC, drawings next to the text they explain, the worked example, `## Common mistakes`, and a last line: `Press \`n\` and do the exercise.` or `Press \`n\` to move on.`

**Exercise header:** `Exercise: <title>`, why it matters in one or two sentences, `Your task:` as a numbered list, `Try it` with the exact command and folder, and the output to expect. In a `.yml` or `.sql` file the header is a comment.

**Hints:** Hint 1 says where to look or what to think about. Hint 2 names the tool. Hint 3 gives nearly the answer.

**Links:** public repos under `https://github.com/marks-mentorships/` only. The list is in SPEC.md. Do not mention or link to private courses.

## Checks

- `verifier: stack` runs the item's `test:` file. See `verifier/stack.py` and `checks/conftest.py`.
- An exercise check runs in the sandbox: the given files, all solutions, and the learner's one file. A checkpoint uses the learner's own files and warehouse through the `mine` fixture, read-only.
- Check what the file does, not how it is written. Any correct answer passes.
- Think of the typical wrong answer and make sure it fails. The SPEC names it for most items.
- Use `need(condition, message)`. The message says what is wrong and how to fix it, in one or two sentences. Learners never see a traceback.
- A checkpoint works out its expected answer from the learner's own raw tables. It must still pass when the learner has loaded more days.
- When the exercise is itself a test, run it on broken data or code as well, and require it to fail.
- No network, no fixed port, no Docker. The sandbox has its own API and warehouse.
- Keep a check under half a minute on an idle laptop. Build the warehouse once per file and copy it (see `checks/test_star_tests.py`).

## Tests

```bash
uv run pytest                       # walks all 40 exercises, 5 to 10 minutes
uv run capstone-learn lint          # files, ids and quizzes
uv run python tools/generate_source.py && git diff --stat stack/source    # must show no change
```

Run the walk after every change to `stack/`, `originals/`, `solutions/`, `checks/` or a version. It also runs the commands of the checkpoints. If you change such a command in a header, change it in `BEFORE` in `tests/test_course_walk.py` too.

If you change `tools/generate_source.py`, the totals must stay 1,200,000.00 paid and 150,000.00 pending, and row 44 must stay user 5, listing 2, 2020-01-04. Then update the tables in SPEC.md and every number in lessons, headers and checks.

## Changing a version

Change it in `pyproject.toml` and `stack/requirements.txt`, run `uv lock`, run the walk, and update the table in SPEC.md. Airflow, dbt and DuckDB have to work in one environment, so change one at a time. The action versions are in the scaffold, the solution and the check of `ci_workflow`; look up the tags with `git ls-remote --tags`.

## Quizzes

One file per stage, 8 to 12 questions, on the SPEC's topics for that stage: `multiple_choice` with options `a` to `d` or True/False, an `explanation`, and a `related_item` that names an item id.

- The correct option must not be the longest one.
- Spread the correct answers across a, b, c and d.
- The engine shuffles options. In an explanation write "option b"; never "the first option" or "all of the above".
- Ask what happens, not what a word means: "The API answers 400. What does `with_retry` do?"

## Drawings

Ink on white, handwriting, one violet highlight on the point, at most one blue accent. The SPEC names one drawing per lesson. Use the project's real rows and numbers. The alt text says what the picture shows. Open every picture and check for cut-off text, overlaps and wrong data.

## Rules for agents working in parallel

- Touch only your own stage's files: `lessons/stageN/`, `hints/stageN/`, `quiz/stageN.yaml`, `images/stageN/`.
- Do not edit `curriculum.yaml`, `stack/`, `originals/`, `solutions/`, `checks/`, `verifier/` or `cli/`. If one of them is wrong, say so in your report.
- Do not commit or push. The lead does that.
