#!/usr/bin/env python3
"""Run the bundled example end-to-end: score the sample reviewer
outputs for task 1 with scorer v4 in gate mode.

The full rig discovers its six benchmark tasks under its own tasks/
tree. This bundle ships ONE task, so the harness points the scorer's
task list at the bundled task explicitly and then calls the same
score_run() the rig's CLI uses — matchers, evidence gate and phantom
check are the shipped code, unmodified.

Usage (from the repository root):
  python3 examples/run_example.py

Expected result (the sample outputs are Reforged Round 5, rep 1,
recorded in reforged-round-5.md): task-1-builtin-dispatch scores
1.000 — 2.0 TP credits of 2 expected, 0 false positives, 0 filings
excluded by the evidence gate, phantom check "verified".
Exit 0 on that result, 1 on anything else.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import score_v3  # noqa: E402
import score_v4  # noqa: E402

TASK = "task-1-builtin-dispatch"
SAMPLE_RUN = Path(__file__).resolve().parent / TASK / "sample-run"


def main():
    score_v3.ALL_TASKS = [TASK]  # the bundle ships one task; see header
    result = score_v4.score_run(SAMPLE_RUN, legacy=False)
    payload = {"scorer": "score_v4.py v4 (gate mode), bundled example",
               "run": "examples/task-1-builtin-dispatch/sample-run",
               **{k: v for k, v in result.items() if not k.startswith("_")}}
    print(json.dumps(payload, indent=2))
    t = result["tasks"].get(TASK)
    ok = (t is not None and t["score"] == 1.0
          and t["false_positives"] == 0 and t["unanchored_excluded"] == 0
          and result["phantom_check"] == ["verified"])
    print("EXAMPLE:", "PASS — task 1 scores 1.000 in gate mode, "
          "evidence gate and phantom check exercised"
          if ok else "FAIL — result differs from the recorded sample")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
