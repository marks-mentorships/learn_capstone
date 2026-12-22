"""Walk the whole course as a learner would, in a temporary copy.

For every exercise in curriculum order: the untouched scaffold must fail its check, and the solution
must pass it. Before a checkpoint, the commands from its instructions run against the walked files,
so the walk also proves that unfinished later scaffolds do not break earlier commands.

Takes a few minutes. One stage's checks need the stages before it, so the walk is one test.
"""

import os
import shutil
import socket
import subprocess
import sys
import time
import tomllib
import urllib.request
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
ITEMS = [i for s in yaml.safe_load((ROOT / "curriculum.yaml").read_text())["stages"] for i in s["items"] if i["type"] == "exercise"]
PY = sys.executable
DBT = [PY, "-m", "dbt.cli.main", "--no-use-colors"]

BEFORE = {  # checkpoint: the commands its instructions tell the learner to run, as (folder, command)
    "checkpoint_files": [(".", [PY, "-m", "pipeline.load_snapshots"])],
    "checkpoint_bookings": [(".", [PY, "-m", "pipeline.ingest_bookings", "--day", f"2020-01-0{d}"]) for d in range(1, 8)],
    "checkpoint_staging": [("transform", [*DBT, "build", "--select", "staging"])],
    "checkpoint_star": [("transform", [*DBT, "build", "--select", "+dim_listings", "+dim_users", "dim_dates", "+fct_bookings"])],
    "checkpoint_revenue": [("transform", [*DBT, "build"])],
    "checkpoint_quarter": [(".", [PY, "-m", "pipeline.backfill", "--from", "2020-01-01", "--to", "2020-03-31"])],
}


@pytest.fixture
def course(tmp_path, monkeypatch):
    root = tmp_path / "learn_capstone"
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".venv", ".git", "warehouse", "target", "logs", "__pycache__", "node_modules"))
    shutil.copytree(root / "originals", root / "stack", dirs_exist_ok=True)
    for name in [n for n in os.environ if n.startswith(("HOMESTAY_", "DBT_", "GIT_"))]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("COURSE_ROOT", str(root))
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    monkeypatch.setenv("HOMESTAY_API", f"http://127.0.0.1:{port}")
    api = subprocess.Popen([PY, "source_api/server.py", "--port", str(port)], cwd=root / "stack",
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        assert api.poll() is None, "the API stopped"
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5).close()
            break
        except OSError:
            time.sleep(0.1)
    else:
        pytest.fail("the API did not start")
    yield root
    api.terminate()
    api.wait()


def ship(course: Path, repo: Path) -> None:
    """What the learner does by hand in ship_repo."""
    shutil.copytree(course / "stack", repo)
    (repo / "README.md").write_text((ROOT / "solutions" / "README.md").read_text())
    git = ["git", "-c", "user.name=Test Learner", "-c", "user.email=learner@example.com"]
    for command in (["init", "-q", "-b", "main"], ["add", "."], ["commit", "-qm", "Homestay analytics stack"]):
        subprocess.run([*git, *command], cwd=repo, check=True)
    (course / "stack" / "checkpoints" / "stage9_ship.yml").write_text(f"repo: {repo}\n")


def test_exercises_are_untouched():
    changed = [i["id"] for i in ITEMS if (ROOT / i["exercise"]).read_bytes() != (ROOT / i["original"]).read_bytes()]
    assert not changed, f"stack/ and originals/ differ: {changed}"


def test_versions_agree():
    pins = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["dependencies"]
    assert sorted(p for p in pins if "==" in p) == sorted((ROOT / "stack/requirements.txt").read_text().split())


def test_walk(course, tmp_path):
    from verifier import stack
    stack.ROOT = course
    failures = []
    for item in ITEMS:
        exercise = course / item["exercise"]
        for folder, command in BEFORE.get(item["id"], []):
            done = subprocess.run(command, cwd=course / "stack" / folder, capture_output=True, text=True)
            if done.returncode:
                failures.append(f"{item['id']}: {command[1:]} failed: {(done.stdout + done.stderr)[-600:]}")
        untouched = stack.StackVerifier().verify(str(exercise))
        if untouched.passed:
            failures.append(f"{item['id']}: the untouched scaffold passes")
        if item["id"] == "ship_repo":
            ship(course, tmp_path / "homestay-stack")
        else:
            shutil.copy2(course / item["original"].replace("originals/", "solutions/", 1), exercise)
        solved = stack.StackVerifier().verify(str(exercise))
        print(f"{item['id']}: scaffold fails {len(untouched.failed_tests)}/{len(untouched.tests)}, solution {'passes' if solved.passed else 'FAILS'}")
        for t in untouched.failed_tests:
            print(f"    {t.name}: {t.message}")
        if not solved.passed or not solved.tests:
            failures.append(f"{item['id']}: the solution fails: {solved.syntax_error} {[(t.name, t.message) for t in solved.failed_tests]}")
    assert not failures, "\n".join(failures)
