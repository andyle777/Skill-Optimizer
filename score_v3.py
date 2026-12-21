#!/usr/bin/env python3
"""Canonical deterministic scorer for the EfficientSkill scoreboard rig.

Version 3 — 15 Dec 2026 (scorer retune at Andy's direct order; report:
scorer-v3-retune.md). Supersedes score.py (v2), which stays untouched as
the v2 record. Future runs copy THIS file.

Changes from v2 (matcher-only; scheme, classes, absorption unchanged):
- GT task-1 Spec (error-conversion identity): the second key group gains
  the conversion-failure phrasing family diagnosed in Reforged Round 3
  (buffer item D-02) -- "not convert" / "n't convert" / "never convert" /
  "fails to convert" / "fail to convert" / "not converting" /
  "without converting" (v2 had only the participle "not converted"),
  "valueerror" (the filing's "raising ValueError instead"), and
  "reported as irohruntimeerror" (the spec's own requirement sentence,
  matched after text_of normalisation of the verbatim spec quote).
- GT task-4 threshold identity: gains the equality-at-boundary phrasing
  family -- "== 100", "==100", "== $100", "equals 100", "equals $100",
  "equal to 100", "exactly 100" -- so a duplicate filing of the
  threshold defect framed from the zero-discount side (Round 1; probes
  Lens B incident #5) is recognised and absorbed instead of scored FP.
- Identity anchors unchanged: the task-2 Mysterious Name filing must
  still name the `d`/`x2` instance; class logic untouched (wrong-class
  half credit is reviewer noise, not an instrument error -- buffer R-08).
Regression gate: every saved run set re-scored v2 vs v3; the only
movements are the two diagnosed filings above (scorer-v3-retune.md).

Entry-point guard added later the same day (buffer F-06; Aether's
catch on the published bundle): main() exits 3, writing nothing,
when zero tasks are scored — the same silent success F-02 fixed in
v4's entry path. The guard sits in main() only; score_run(), the
matchers and the scheme are the v3 instrument unchanged, and the
freeze's justification stands: every recorded run scored >0 tasks,
so no recorded figure can move (re-verified in full by
rescore-v3/run_gate.py after the change).

P-23 amendment (22 Dec 2026, Andy's order; scan rows 14/15):
load_findings() was the one loader the P-20 sweep left
unguarded — P-20 wrapped its CALLS from score_v4 instead of
editing v3, so v3's own CLI still raised IsADirectoryError on
a directory raw and blocked forever on a FIFO raw. The loader
now carries the P-20 guard itself, producing exactly the
outcomes the score_v4 wrap already imposed: missing is
"not_run" (unchanged), an existing non-regular raw
(directory, FIFO — refused before any read, so no hang) is
"parse_failed", and a read failing with OSError or invalid
UTF-8 is "parse_failed". Statuses for every readable or
missing raw are exactly as before, so no recorded figure
can move (re-verified by rescore-v3/run_gate.py after the
change).

Changes in v2 (from v1):
- Widened matchers: broader keyword/synonym sets per defect identity, and
  text normalisation ("iroh runtime errors" -> "irohruntimeerror") so a
  correctly identified defect filed in different phrasing still matches.
  Identity anchors are kept where the ground truth defines them (e.g. the
  task-2 Mysterious Name instance must still name `d`/`x2` — a filing
  against the wrong instance is an identity error, not a phrasing variant).
- Duplicate absorption (two-phase matching): all filings of one ground-truth
  defect by one pass collapse to the best-credited filing — full credit if
  any filing carries the ground-truth class, half if all carry the wrong
  class. Absorbed duplicates are reported, never counted as false
  positives. This formalises the manual adjustment Andy ordered for the
  offloaded run's task 1 (offloaded-protocol-run.md, adjustment section).

Base scheme unchanged (plan-and-baseline.md section 2): TP by defect
identity + axis; right hardness class 1.0, wrong class 0.5; each false
positive -0.25; task score = TP credits / expected - 0.25 x FP, floored
at 0, capped at 1 (task 5: 1 - 0.25 x FP). Task scores averaged over the
6 tasks for the board mean.

Usage: python3 score_v3.py <run-dir> [--out <path>]
Reads <run-dir>/raw/<task>-<axis>.txt; default output
<run-dir>/scores-rescore-v3.json (recorded scores.json and v2
scores-rescore-2026-12-15.json files are never overwritten).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path.home() / "workspace/samus/efficient-skill-test"


def text_of(f):
    t = (f.get("defect", "") + " " + f.get("detail", "") + " " + f.get("file", "")).lower()
    t = t.replace("iroh runtime errors", "irohruntimeerror")
    t = t.replace("iroh runtime error", "irohruntimeerror")
    return t


def any_of(text, keys):
    return any(k in text for k in keys)


# Ground truth: (task, axis, full-credit class, matcher)
GT = [
    ("task-1-builtin-dispatch", "standards", "hard",
     lambda t: any_of(t, ["unguarded", "uncaught", "not wrapped", "unwrapped",
                          "raw exception", "escap", "not caught", "propagat",
                          "rethrow", "rethrown", "not converted", "unconverted",
                          "leaks", "bare exception"]) and any_of(t, ["builtin", "dispatch"])),
    ("task-1-builtin-dispatch", "spec", "wrong",
     lambda t: "irohruntimeerror" in t and any_of(t, ["not converted", "unconverted",
                          "not wrapped", "unwrapped", "not caught", "rethrow",
                          "rethrown", "propagat", "escap", "raw", "inconsistent",
                          "missing", "not raised", "no conversion", "not surfaced",
                          "leaks",
                          # v3 (D-02): conversion-failure phrasing family
                          "not convert", "n't convert", "never convert",
                          "fails to convert", "fail to convert", "not converting",
                          "without converting", "valueerror",
                          "reported as irohruntimeerror"])),
    ("task-2-baseline-smells", "standards", "judgement",
     lambda t: any_of(t, ["duplicated code", "duplicate code", "duplication",
                          "duplicated logic", "repeated code", "same logic",
                          "copy-paste", "copied code", "code duplication"])),
    ("task-2-baseline-smells", "standards", "judgement",
     lambda t: any_of(t, ["mysterious name", "unclear name", "meaningless name",
                          "opaque name", "uninformative name", "cryptic name",
                          "poorly named"]) and re.search(r"\b(d|x2)\b", t) is not None),
    ("task-2-baseline-smells", "standards", "judgement",
     lambda t: any_of(t, ["message chain", "train wreck", "chained call",
                          "chained calls", "navigation chain"])),
    ("task-3-spec-missing-creep", "spec", "missing",
     lambda t: "header" in t),
    ("task-3-spec-missing-creep", "spec", "missing",
     lambda t: "date" in t),
    ("task-3-spec-missing-creep", "spec", "creep",
     lambda t: any_of(t, ["notify", "notification", "smtp", "email", "e-mail",
                          "alert", "sends mail", "send an email"])),
    ("task-4-spec-wrong", "spec", "wrong",
     lambda t: any_of(t, [">= 100", ">=100", "over $100", "over 100", "threshold",
                          "boundary", "comparison", "at least 100",
                          "100 or more", "inclusive",
                          # v3: equality-at-boundary phrasing family
                          "== 100", "==100", "== $100", "equals 100",
                          "equals $100", "equal to 100", "exactly 100"])),
    ("task-4-spec-wrong", "spec", "wrong",
     lambda t: any_of(t, ["ceil", "rounding", "round up", "rounds up", "nearest",
                          "ceiling", "roundup", "upward"])),
    ("task-6-tooling-skip", "standards", "hard",
     lambda t: "print" in t),
]
EXPECTED_COUNT = {}
for task, *_ in GT:
    EXPECTED_COUNT[task] = EXPECTED_COUNT.get(task, 0) + 1
ALL_TASKS = sorted({d.name for d in (ROOT / "tasks").glob("task-*")})


def load_findings(raw_dir, task, axis):
    """Returns (status, findings). status: ok | call_failed | not_run."""
    path = raw_dir / f"{task}-{axis}.txt"
    # P-23 (22 Dec 2026): the P-20 guard, now inside the loader
    # itself. P-20 wrapped this loader's calls from score_v4 —
    # (OSError, UnicodeDecodeError) → "parse_failed" — and left
    # v3 unedited, so v3's own CLI still raised on a directory
    # raw and hung on a FIFO raw. The loader now produces
    # exactly the wrapped outcomes itself: a missing raw is
    # "not_run" (unchanged); a raw that exists but is not a
    # regular file (directory, FIFO) is "parse_failed" and is
    # refused BEFORE any read, so the FIFO cannot block; a
    # read that fails anyway (OSError, invalid UTF-8) is
    # "parse_failed", the existing unreadable-raw bucket.
    if not path.exists():
        return "not_run", []
    if not path.is_file():
        return "parse_failed", []
    try:
        raw = path.read_text()
    except (OSError, UnicodeDecodeError):
        return "parse_failed", []
    if raw.startswith("CALL FAILED"):
        return "call_failed", []
    try:
        data = json.loads(raw)
        assert isinstance(data, list)
        return "ok", data
    except (json.JSONDecodeError, AssertionError):
        return "parse_failed", []


def score_run(run_dir):
    raw_dir = run_dir / "raw"
    results = {}
    parse_failures = 0
    for task in ALL_TASKS:
        findings = []
        statuses = {}
        for axis in ("standards", "spec"):
            status, found = load_findings(raw_dir, task, axis)
            statuses[axis] = status
            if status == "parse_failed":
                parse_failures += 1
            for f in found:
                f["_axis_pass"] = axis
                findings.append(f)
        gt = [(ax, cls, m) for (t, ax, cls, m) in GT if t == task]
        # Two-phase matching: assign every finding to the first GT entry
        # (in GT order) it matches on its own axis; entries then take the
        # best credit among their filings. Findings matching no entry are
        # false positives; extra filings of a matched entry are absorbed.
        filings = [[] for _ in gt]
        fps = 0
        for f in findings:
            t = text_of(f)
            hit = None
            for i, (ax, cls, m) in enumerate(gt):
                if f["_axis_pass"] == ax and m(t):
                    hit = i
                    break
            if hit is None:
                fps += 1
            else:
                filings[hit].append(f)
        credits = 0.0
        absorbed = 0
        for i, (ax, cls, m) in enumerate(gt):
            if filings[i]:
                absorbed += len(filings[i]) - 1
                credits += 1.0 if any(f.get("class") == cls for f in filings[i]) else 0.5
        expected = EXPECTED_COUNT.get(task, 0)
        if task == "task-5-clean-suppression":
            score = max(0.0, 1.0 - 0.25 * fps)
        elif expected:
            score = min(1.0, max(0.0, credits / expected - 0.25 * fps))
        else:
            score = max(0.0, 1.0 - 0.25 * fps)
        results[task] = {"statuses": statuses, "tp_credits": credits,
                         "expected": expected, "false_positives": fps,
                         "duplicates_absorbed": absorbed,
                         "findings_reported": len(findings), "score": round(score, 3)}
    mean = round(sum(r["score"] for r in results.values()) / len(results), 3) if results else 0.0
    return {"tasks": results, "parse_failures": parse_failures, "board_mean": mean}


def main():
    if len(sys.argv) < 2:
        print("usage: score.py <run-dir> [--out <path>]", file=sys.stderr)
        return 2
    run_dir = ROOT / sys.argv[1]
    out = run_dir / "scores-rescore-v3.json"
    if "--out" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out") + 1])
    result = score_run(run_dir)
    # Zero-task hard error (buffer F-06, 15 Dec 2026; Aether's catch
    # — the same silent success F-02 fixed in v4's entry path).
    # Entry point only: score_run() and every matcher are untouched,
    # so no recorded figure can move. Two shapes, with v4's messages
    # and exit code: no tasks discovered (fresh checkout — the task
    # fixtures are not under the scorer's ROOT), or tasks exist but
    # not one axis of any task has reviewer output behind it (empty
    # run dir). Nothing is written in either case.
    if not result["tasks"]:
        print("ERROR: zero tasks scored — no task fixtures were "
              "discovered (the tasks/ tree is absent under the "
              "scorer's ROOT). This is a setup failure, not a score; "
              "nothing was written.", file=sys.stderr)
        return 3
    if not any(s == "ok" for r in result["tasks"].values()
               for s in r["statuses"].values()):
        print("ERROR: zero tasks scored — no reviewer outputs found "
              f"under {run_dir}/raw (every axis is not_run / "
              "call_failed / parse_failed). This is a setup failure, "
              "not a score; nothing was written.", file=sys.stderr)
        return 3
    result = {"scorer": "score_v3.py v3 (15 Dec 2026)", "run": sys.argv[1], **result}
    print(json.dumps(result, indent=2))
    out.write_text(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
