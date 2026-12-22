"""StackVerifier: the one verifier of this course (`verifier: stack` in curriculum.yaml).

It parses the exercise file, then runs the item's `test:` file with pytest. The checks and the
sandbox they run in are in checks/ (see checks/conftest.py).
"""

import ast
import os
import re
import signal
import subprocess
import sys
from pathlib import Path

import yaml

from .base import BaseVerifier, TestResult, VerifyResult

ROOT = Path(os.environ.get("COURSE_ROOT", Path(__file__).parent.parent))
TIMEOUT = 240  # seconds; the slowest check (ship_repo) takes about 30


def _find_test(exercise: Path) -> str | None:
    for stage in yaml.safe_load((ROOT / "curriculum.yaml").read_text())["stages"]:
        for item in stage["items"]:
            if item.get("exercise") and (ROOT / item["exercise"]).resolve() == exercise.resolve():
                return item.get("test")
    return None


def _syntax_error(path: Path) -> str:
    try:
        text = path.read_text()
        if path.suffix == ".py":
            ast.parse(text)
        elif path.suffix in (".yml", ".yaml"):
            yaml.safe_load(text)
    except SyntaxError as e:
        return f"line {e.lineno}: {e.msg}"
    except yaml.YAMLError as e:
        return " ".join(str(e).split())
    except (OSError, ValueError) as e:
        return f"could not read {path.name}: {e}"
    return ""


def _run_pytest(test: str, exercise: Path) -> tuple[str, bool]:
    """Run one check file. Returns its output and whether it ran out of time."""
    env = {**os.environ, "CHECK_EXERCISE": str(exercise.resolve())}
    process = subprocess.Popen(
        [sys.executable, "-m", "pytest", str(ROOT / test), "-v", "--tb=short", "--no-header", "-p", "no:cacheprovider"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=ROOT, env=env, start_new_session=True,
    )
    try:
        return process.communicate(timeout=TIMEOUT)[0], False
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)  # the check may have started dbt or the learner's pipeline
        return process.communicate()[0], True


def _parse(output: str) -> list[TestResult]:
    messages, current = {}, None
    for line in output.splitlines():
        if header := re.fullmatch(r"_{3,} (?:ERROR at \w+ of )?(\w+)(?:\[.*\])? _{3,}", line):
            current = header[1]
        elif line.startswith("E  ") and current and current not in messages:
            text = " ".join(line[1:].split())
            messages[current] = re.sub(r"^(Failed|AssertionError): ", "", text)
    return [
        TestResult(name.removeprefix("test_").replace("_", " "), outcome == "PASSED", messages.get(name, ""))
        for name, outcome in re.findall(r"::(\w+)(?:\[.*?\])? (PASSED|FAILED|ERROR)", output)
    ]


class StackVerifier(BaseVerifier):
    def verify(self, exercise_path: str) -> VerifyResult:
        path = Path(exercise_path)
        if error := _syntax_error(path):
            return VerifyResult(exercise_path, syntax_ok=False, syntax_error=error)
        test = _find_test(path)
        if not test:
            return VerifyResult(exercise_path, True, tests=[TestResult("check", False, "no `test:` for this file in curriculum.yaml")])
        output, timed_out = _run_pytest(test, path)
        tests = _parse(output)
        if timed_out:
            tests.append(TestResult("finishes in time", False, f"stopped after {TIMEOUT} seconds. Is there a loop that never ends?"))
        elif not tests:
            tests = [TestResult("check", False, "the check could not start: " + " ".join(output.split())[-300:])]
        return VerifyResult(exercise_path, syntax_ok=True, tests=tests)
