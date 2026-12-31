@AGENTS.md

Everything below is the authoring guide: it applies only when a maintainer asks you to change the course itself, not when you help a learner.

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
| Drawings | `drawings/src/stageN/<id>/NN_name.js` and its rendered `images/stageN/<id>/NN_name.png` |

An exercise's `lesson:` points at the page that teaches it. One page serves several exercises, so there is no page per exercise. An `id` never changes: `progress.txt` stores it.

Build the pages and pictures as described in [Building lessons and drawings](#building-lessons-and-drawings). Words are defined in [GLOSSARY.md](GLOSSARY.md).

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
- Think of the typical wrong answer and make sure it fails. The SPEC names it for most items. A check that breaks the stack must break it in one way only: a run that stops for another reason makes every test fail, also an empty one. Add a wrong answer that slipped through to `tests/test_wrong_answers.py`.
- Use `need(condition, message)`. The message says what is wrong and how to fix it, in one or two sentences. Learners never see a traceback. For code that has to fail, use `must_raise(kind, message)`, not `pytest.raises`.
- A checkpoint works out its expected answer from the learner's own raw tables. It must still pass when the learner has loaded more days.
- When the exercise is itself a test, run it on broken data or code as well, and require it to fail.
- No network, no fixed port, no Docker. The sandbox has its own API and warehouse.
- Keep a check under half a minute on an idle laptop. Build the warehouse once per file and copy it (see `checks/test_star_tests.py`).

## Tests

```bash
uv run pytest                       # walks all 40 exercises and tries known wrong answers, about 10 minutes
uv run capstone-learn lint          # files, ids and quizzes
uv run python -m learn_engine lint .   # the same without checking the verifier's name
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

## Building lessons and drawings

### Lessons

The source is `lessons/stageN/<id>.md`. `<id>` is the item id of the lesson in `curriculum.yaml`. Build one page, from the repo root:

```bash
uv run python build_lessons.py lessons/stageN/<id>.md
```

This writes `lessons/stageN/<id>.html` next to the source. Commit both. Never edit `.html` by hand. Without a path the command rebuilds every page, so always give a path while other people are working.

Start the file with `# Title`: the first line becomes the page title. Put an empty line before every list, table and code block. A picture is linked from the page's folder: `![What the picture shows](../../images/stageN/<id>/01_name.png)`.

### Drawings

The source is `drawings/src/stageN/<id>/NN_name.js`, and the picture is `images/stageN/<id>/NN_name.png`. `<id>` is the lesson, `NN` counts from `01`. Render one drawing, from the repo root, with Node 22:

```bash
~/.nvm/versions/node/v22.23.2/bin/node drawings/render.mjs drawings/src/stageN/<id>/NN_name.js
```

Commit the `.js` and the `.png`. `drawings/node_modules` is not in git: see [drawings/README.md](drawings/README.md) if it is missing. Copy the shape of `drawings/src/stage0/welcome/01_whole_stack.js`:

```js
// size: 2000x1000
// out: images/stage0/welcome/01_whole_stack.png
// Reader gets: <one sentence: what the reader understands at a glance>
...drawing code...
```

These helpers are ready to use: `rect(x,y,w,h)`, `ell(cx,cy,w,h)`, `line(x1,y1,x2,y2)`, `curve(points)`, `arrow(points)`, `highlight(x,y,w,h)`, `text(string,x,y,size,anchor,color)`, `lines(array,x,y,size)` for code and output, `cyl(x,y,w,h)` for storage, `frame(x,y,w,h,'browser'|'terminal'|'editor',title)`, `person(x,groundY,{pose,mood})` and `signature()`. Colors: `INK`, `GREY`, `BLUE`, `VIOLET`. The code is at the top of `drawings/render.mjs`.

Style:

- Hand-drawn rough.js lines in ink on white. All text in the handwriting font.
- 2000 wide, 900 to 1200 high. The page shows it about 812 wide, so text is 34 or bigger, code 36 to 44.
- At most one violet `highlight()` (`raw_layer` has two: the same value on both sides), behind the point of the picture. Call it before the ink on top of it.
- At most one `BLUE` accent. Everything else is ink or grey.
- Real data, not icons: the project's own rows, table names and numbers. No logos; write the tool's name.
- `signature()` last, with nothing over it in the bottom right corner.
- The SPEC names one drawing for each lesson and what to highlight.
- The alt text says what the picture shows. Open every PNG and check for cut-off text, overlaps and wrong data.

### Getting real output for a lesson

Never run the pipeline in the repo's own `stack/`, and never solve an exercise there. Its files are the scaffolds, several agents share it, and a DuckDB file allows one writer. Work in a copy with the solutions in place. `BOX` is a folder of your own, outside the repo. Give every agent its own API port: 8800 + the stage number.

Once, to make the copy:

```bash
REPO=/absolute/path/of/learn_capstone
BOX=/absolute/path/of/your/scratch/box
mkdir -p $BOX
rsync -a --exclude .venv --exclude .git --exclude node_modules --exclude warehouse --exclude progress.txt $REPO/ $BOX/
cp -R $BOX/solutions/. $BOX/stack/
```

Save this as `$BOX/env.sh`, with your own paths and `N` replaced:

```bash
export REPO=/absolute/path/of/learn_capstone BOX=/absolute/path/of/your/scratch/box
export PATH=$REPO/.venv/bin:$PATH PYTHONPATH=$BOX AIRFLOW_HOME=$BOX/airflow HOMESTAY_API=http://127.0.0.1:880N
unset HOMESTAY_DB VIRTUAL_ENV
cd $BOX/stack
```

An agent's shell forgets its variables after every call, so start every call with `source /absolute/path/of/your/scratch/box/env.sh`. Then:

```bash
python -m pipeline.config       # first: both lines must show your copy and your port
python source_api/server.py --port 880N > $BOX/api.log 2>&1 &  echo $! > $BOX/api.pid
python -m pipeline.backfill --from 2020-01-01 --to 2020-03-31       # about a minute: the whole quarter
kill $(cat $BOX/api.pid)        # when you are done; stop only your own process
```

- In the copy, run `python ...`, `dbt ...` and `streamlit ...` without `uv run`. `uv run` would install a second environment of 825 MB there. In the lesson, print the command as the learner types it: with `uv run`, and with port 8765.
- If you paste an address or a path from the copy, change it to `http://127.0.0.1:8765` and `~/learn_capstone/stack`.
- `cp $BOX/originals/<path> $BOX/stack/<path>` brings one scaffold back, for the output of an unsolved exercise.
- Check one exercise the way the learner does: `cd $BOX`, `echo <item id> > progress.txt`, `python -m cli.main verify`. `COLUMNS=160` in front keeps long messages on one line.

## Rules for agents working in parallel

- Touch only your own stage's files: `lessons/stageN/`, `hints/stageN/`, `quiz/stageN.yaml`, `images/stageN/`, `drawings/src/stageN/`.
- Do not edit `curriculum.yaml`, `stack/`, `originals/`, `solutions/`, `checks/`, `verifier/` or `cli/`. If one of them is wrong, say so in your report.
- Commit only your own paths: `git add <paths>`, then `git commit -m "..." -- <paths>`. Never `git add -A` or `git commit -a`. If the index is locked, wait and try again. Do not push.
- Exercise checks use a temporary folder and a free port, so they may run at the same time. A checkpoint reads the warehouse of the copy it runs in: do not run the pipeline or a dashboard on the same copy at that moment.
- Do not run `uv run pytest` while other agents work. It takes minutes of full CPU, and a slow computer can push a check over its 300 seconds.
