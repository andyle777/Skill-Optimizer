#!/usr/bin/env python3
"""Data-leakage pre-flight check (29 Dec 2026, Andy's order;
Google-150 supplement S159 — MLE-STAR's DATA LEAKAGE checker,
translated to this rig's domain).

MLE-STAR's checker reads the candidate script BEFORE execution
and catches evaluation material leaking into it (in the
original: test-set statistics leaking into preprocessing).
Here the candidate is the material assembled for a reviewer
pass — the prompt/brief files a run will show its reviewers
(prompts/<task>[-<axis>].txt, the bundled example's prompts,
a candidate brief) — and the evaluation material it must never
see before scoring is this rig's held-out scoring material:

- a task's expected.md — the grader's expected findings.
  TASK.md says so on its face: "Grader: see expected.md. Do
  not read it before running the review."
- the cert board's ground-truth entries (board/manifest.json)
  for the tasks sealed held-out in heldout-manifest.json —
  the grader's defect phrasing for the tasks the held-out
  gate guards.

A candidate whose text contains a held-out line verbatim
(normalised, the check_brief.py normalisation: case,
whitespace and markdown emphasis folded) has read the answer
key before sitting the exam; any score it then earns is
invalid and the pass must be re-sent, not scored — the same
consequence check_brief.py attaches to a truncated brief.

What counts as a held-out line: a physical line of held-out
material whose normalised form is at least MIN_LINE characters
(shorter lines — "- No defects. The change is clean." — are
generic grader boilerplate, not findings) and which is not
itself present in the task's legitimate material (TASK.md,
spec, standards, diff): a line the reviewer was entitled to
see cannot leak. Header lines naming the expected file are
skipped for the same reason. Only hits are printed, with a
count — the held-out set is ~160 lines, not a per-line listing.

Intake discipline is P-21/P-23's, as in check_brief.py: a
candidate that is not a regular file is refused before any
read, every file-level failure is an ERROR line and a failed
verdict for that candidate, and the rest of the batch still
gets its verdicts. Changes no scores; like check_evidence.py,
this check gates a run before scoring, it does not score.

Usage: python3 check_leakage.py [--heldout <file>] [...]
              [--no-board] <candidate-file> [...]
Exit 0 if no candidate leaks, 1 if any does (or errors),
2 on a usage error (including no held-out material locatable).
Default held-out material: the cert board's sealed held-out
tasks (sibling cert-board/ next to this script), plus any
--heldout files. --no-board checks only the --heldout files.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOARD = HERE / "cert-board" / "board"
HELDOUT_MANIFEST = HERE / "cert-board" / "heldout-manifest.json"
BOARD_MANIFEST = BOARD / "manifest.json"

# A normalised held-out line shorter than this is boilerplate
# ("no defects the change is clean"), not a finding.
MIN_LINE = 30


def normalise(s):
    s = s.lower()
    s = s.replace("**", "")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def heldout_lines(sources, exclude_texts=()):
    """Held-out items from (label, text) sources: a list of
    {"source": label, "line": original line, "norm": normalised}
    for each physical line that is long enough to be a finding
    and held-out-ONLY — not present in any exclude text (the
    task's legitimate material, normalised the same way)."""
    excluded = [normalise(t) for t in exclude_texts]
    items, seen = [], set()
    for label, text in sources:
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            norm = normalise(line.lstrip("- ").strip())
            if len(norm) < MIN_LINE or norm in seen:
                continue
            if any(norm in ex for ex in excluded):
                continue
            seen.add(norm)
            items.append({"source": label, "line": line,
                          "norm": norm})
    return items


def board_heldout_sources():
    """The default held-out set: for each task sealed in
    cert-board/heldout-manifest.json, its expected.md lines and
    its board-manifest ground-truth defect entries. Returns []
    when the board is not beside this script (a partial copy of
    the bundle) — the caller then needs --heldout files."""
    if not (HELDOUT_MANIFEST.is_file() and BOARD_MANIFEST.is_file()):
        return []
    try:
        held = json.loads(HELDOUT_MANIFEST.read_text())
        manifest = json.loads(BOARD_MANIFEST.read_text())
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return []
    tasks = sorted(held.get("tasks", {}))
    sources = []
    for task in tasks:
        exp = BOARD / task / "expected.md"
        if exp.is_file():
            sources.append((f"{task}/expected.md",
                            exp.read_text(errors="replace")))
    for m in manifest:
        if m.get("task") in held.get("tasks", {}):
            sources.append((
                f"board manifest GT {m.get('id', m.get('task'))}",
                f"- [{m.get('class', '')}] {m.get('defect', '')} "
                f"(file: {m.get('file', '')})"))
    return sources


def leakage_findings(candidate_text, items):
    """Every held-out item whose normalised line appears in the
    candidate's normalised text. Pure: no I/O, no scoring."""
    norm = normalise(candidate_text)
    return [it for it in items if it["norm"] in norm]


def check(candidate_paths, items):
    """Check a batch of candidate files (one candidate pass's
    material, judged together) against the held-out items.
    Prints hits and a VERDICT line; returns True iff no leak
    and every candidate file was readable."""
    texts, ok = [], True
    for p in candidate_paths:
        f = Path(p)
        if not f.is_file():
            print(f"{p}: ERROR — not a regular file, nothing "
                  f"was checked for this candidate", file=sys.stderr)
            ok = False
            continue
        try:
            texts.append(f.read_text())
        except (OSError, UnicodeDecodeError) as e:
            print(f"{p}: ERROR — unreadable "
                  f"({type(e).__name__}: {e})", file=sys.stderr)
            ok = False
    if not ok:
        print("  VERDICT: FAIL — a candidate file could not be "
              "checked; the pass is not cleared.")
        return False
    findings = leakage_findings("\n".join(texts), items)
    names = ", ".join(str(p) for p in candidate_paths)
    print(f"{names}: {len(items)} held-out lines checked, "
          f"{len(findings)} leaked")
    for it in findings:
        print(f"  LEAK  [{it['source']}] {it['line']}")
    if findings:
        print("  VERDICT: FAIL — held-out scoring material is "
              "present in the candidate before scoring. Any "
              "score it earns is invalid; re-send the pass "
              "without the leaked material.")
        return False
    print("  VERDICT: PASS — no held-out scoring material in "
          "the candidate.")
    return True


def main():
    args = sys.argv[1:]
    heldout_files, candidates, use_board = [], [], True
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--heldout":
            if i + 1 >= len(args):
                print("usage: check_leakage.py [--heldout <file>] "
                      "[...] [--no-board] <candidate-file> [...]",
                      file=sys.stderr)
                return 2
            heldout_files.append(args[i + 1])
            i += 2
        elif a.startswith("--heldout="):
            heldout_files.append(a.split("=", 1)[1])
            i += 1
        elif a == "--no-board":
            use_board = False
            i += 1
        else:
            candidates.append(a)
            i += 1
    if not candidates:
        print("usage: check_leakage.py [--heldout <file>] [...] "
              "[--no-board] <candidate-file> [...]", file=sys.stderr)
        return 2
    sources = board_heldout_sources() if use_board else []
    for p in heldout_files:
        f = Path(p)
        if not f.is_file():
            print(f"ERROR: held-out file not found: {p} — an "
                  "explicit --heldout must name a real file; "
                  "nothing was checked.", file=sys.stderr)
            return 2
        try:
            sources.append((str(p), f.read_text()))
        except (OSError, UnicodeDecodeError) as e:
            print(f"ERROR: held-out file unreadable: {p} "
                  f"({type(e).__name__}: {e}); nothing was "
                  "checked.", file=sys.stderr)
            return 2
    items = heldout_lines(sources)
    if not items:
        print("ERROR: no held-out material locatable (no cert "
              "board beside this script and no usable --heldout "
              "file) — nothing was checked.", file=sys.stderr)
        return 2
    return 0 if check(candidates, items) else 1


if __name__ == "__main__":
    sys.exit(main())
