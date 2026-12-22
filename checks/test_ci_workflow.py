import pytest
from conftest import need

STEPS = ["actions/checkout@v7", "astral-sh/setup-uv@v10.4.2", "uv venv --python 3.12",
         "uv pip install -r requirements.txt", "uv run ruff check .", "uv run pytest"]


@pytest.fixture
def workflow(answers):
    return answers


def test_triggers(workflow):
    on = workflow.get("on", workflow.get(True))  # YAML 1.1 reads the key `on` as true
    on = dict.fromkeys(on) if isinstance(on, list) else {on: None} if isinstance(on, str) else on or {}
    need("pull_request" in on, "The workflow must run on pull_request")
    need("push" in on, "The workflow must run on a push to main")
    branches = (on["push"] or {}).get("branches")
    need(branches in (["main"], "main"), "Limit push to the branch main, or every branch with a pull request runs twice")


def test_steps_in_order(workflow):
    steps = ((workflow.get("jobs") or {}).get("test") or {}).get("steps") or []
    found = []
    for step in steps:
        found += [step["uses"]] if "uses" in step else [ln.strip() for ln in str(step.get("run", "")).splitlines() if ln.strip()]
    missing = [s for s in STEPS if s not in found]
    need(not missing, f"Missing steps: {'; '.join(missing)}")
    need([s for s in found if s in STEPS] == STEPS, "The steps are not in the right order")


def test_no_failure_is_hidden(workflow):
    job = (workflow.get("jobs") or {}).get("test") or {}
    need(job.get("runs-on"), "The job needs runs-on")
    hidden = [s for s in [job, *(job.get("steps") or [])] if s.get("continue-on-error") or "|| true" in str(s.get("run", ""))]
    need(not hidden, "A step hides its failures. Remove continue-on-error and || true")
