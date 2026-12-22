"""capstone-learn: one stack end to end."""

from pathlib import Path

from learn_engine import run

from verifier.stack import StackVerifier

ROOT = Path(__file__).resolve().parent.parent

app = run(
    ROOT,
    name="capstone-learn",
    verifiers={"stack": StackVerifier},
    skip_note="Later work builds on this file. Copy the finished one from solutions/ to the same path in stack/, "
              "and run its commands that load or build data.",
)

if __name__ == "__main__":
    app()
