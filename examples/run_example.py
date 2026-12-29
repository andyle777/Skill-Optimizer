#!/usr/bin/env python3
"""Run the bundled example end-to-end: pre-flight the bundled
brief, then score the sample reviewer outputs for task 1 with
scorer v4 in gate mode.

Three pre-flights run FIRST, before any scoring (29 Dec 2026:
check_leakage.py and check_usage.py added beside check_brief.py
— Google-150 supplement S159, MLE-STAR's checker agents): the
brief's reference integrity (check_brief.py), the candidate
prompts against held-out scoring material — this task's
expected.md and the cert board's sealed held-out set
(check_leakage.py) — and the prompts against the sources
TASK.md provides for the review (check_usage.py). A candidate
that leaks or ignores is not scored.

The check_brief pre-flight's baseline is PINNED to the copy bundled in this repo
(skill/references/smell-baseline.md). Pinning is what makes the
example self-contained (buffer F-07): check_brief's default
precedence prefers a live skill's baseline wherever one exists,
so on a machine whose live path holds a stub or a stale file,
the unpinned check would judge this bundle's brief against that
file and fail — Aether's box did exactly that. The pinned check
judges the brief against the baseline this repo ships, and the
scoring below then runs on the brief as pre-flighted.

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
import check_brief  # noqa: E402
import check_leakage  # noqa: E402
import check_usage  # noqa: E402
import score_v3  # noqa: E402
import score_v4  # noqa: E402

TASK = "task-1-builtin-dispatch"
TASK_DIR = Path(__file__).resolve().parent / TASK
SAMPLE_RUN = TASK_DIR / "sample-run"
BRIEF = TASK_DIR / "prompts" / f"{TASK}-standards.txt"
SPEC_BRIEF = TASK_DIR / "prompts" / f"{TASK}-spec.txt"
BUNDLED_BASELINE = ROOT / "skill" / "references" / "smell-baseline.md"


def main():
    print("Pre-flight (check_brief.py, baseline pinned to the "
          "bundled copy):")
    if not check_brief.check(BRIEF, baseline=BUNDLED_BASELINE):
        print("EXAMPLE: FAIL — the bundled brief fails its own "
              "pre-flight against the bundled baseline; not scored.")
        return 1
    print("Pre-flight (check_leakage.py, S159): the candidate "
          "prompts against held-out scoring material (this "
          "task's expected.md + the cert board's sealed "
          "held-out set; the task's legitimate material — "
          "TASK.md, spec, standards, diff — is excluded, since "
          "a line the reviewer was entitled to see cannot leak):")
    legit = [(TASK_DIR / name).read_text() for name in
             ("TASK.md", f"{TASK}.diff")]
    legit += [(TASK_DIR / "base" / name).read_text() for name in
              ("spec.md", "CODING_STANDARDS.md")]
    items = check_leakage.heldout_lines(
        check_leakage.board_heldout_sources()
        + [(f"{TASK}/expected.md",
            (TASK_DIR / "expected.md").read_text())],
        exclude_texts=legit)
    if not check_leakage.check([SPEC_BRIEF, BRIEF], items):
        print("EXAMPLE: FAIL — the bundled prompts leak "
              "held-out scoring material; not scored.")
        return 1
    print("Pre-flight (check_usage.py, S159): the candidate "
          "prompts against the sources TASK.md provides:")
    if not check_usage.check([SPEC_BRIEF, BRIEF], TASK_DIR):
        print("EXAMPLE: FAIL — the bundled prompts ignore a "
              "provided source; not scored.")
        return 1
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
