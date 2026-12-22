import os
import subprocess
from pathlib import Path

import pytest
from conftest import STACK, TMP, need, run


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=False,
                          env={**env, "LC_ALL": "C", "GIT_CEILING_DIRECTORIES": str(repo.parent)})


@pytest.fixture
def repo(answers) -> Path:
    need(answers.get("repo"), "Write the folder of your new repo after `repo:`")
    path = Path(str(answers["repo"])).expanduser().resolve()
    need(path.is_dir(), f"There is no folder {path}")
    need(path != STACK.resolve(), "This is the folder inside the course. Copy it out first")
    need(git(path, "rev-parse", "HEAD").returncode == 0, f"{path} is not a git repo with a commit")
    return path


def test_the_repo(repo):
    files = git(repo, "ls-files").stdout.splitlines()
    need(".github/workflows/ci.yml" in files, "The workflow must be at .github/workflows/ci.yml at the top of the repo")
    data = [f for f in files if f.endswith((".duckdb", ".wal")) or f.startswith(("warehouse/", ".venv/", "transform/target/"))]
    need(not data, f"These files must not be in git: {', '.join(data[:3])}")
    need(git(repo, "symbolic-ref", "--short", "HEAD").stdout.strip() == "main", "The branch must be called main")
    need(not git(repo, "status", "--porcelain").stdout.strip(), "Some changes are not committed. See git status")


def test_the_readme(repo):
    text = git(repo, "show", "HEAD:README.md").stdout
    need(text, "README.md is not committed")
    need("TODO" not in text, "README.md still has a TODO")
    for word in ("source_api/server.py", "pipeline.backfill", "streamlit run dashboard/app.py", "requirements.txt"):
        need(word in text, f"Under `Run it`, README.md must show the command with {word}")
    meaning = text.lower().partition("what revenue means")[2]
    need("paid" in meaning, "Under `What revenue means`, say which bookings count and on which day")


def test_a_fresh_clone_passes_ci(repo):
    clone = TMP / "clone"
    done = git(repo, "clone", "-q", str(repo), str(clone))
    need(done.returncode == 0, "git clone failed: " + done.stderr.strip()[-200:])
    for name, args in (("ruff check", ["-m", "ruff", "check", "."]), ("pytest", ["-m", "pytest", "-q"])):
        done = run(*args, cwd=clone)
        need(done.returncode == 0, f"{name} fails in a fresh clone: " + " ".join(done.stdout.split())[-300:])
