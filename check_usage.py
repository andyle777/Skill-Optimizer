#!/usr/bin/env python3
"""Data-usage pre-flight check (29 Dec 2026, Andy's order;
Google-150 supplement S159 — MLE-STAR's DATA USAGE checker,
translated to this rig's domain).

MLE-STAR's checker re-reads the task description to catch
provided data sources the candidate script ignored. Here the
task description is a task's TASK.md, the provided sources
are the material it declares for the review, and the candidate
is the material assembled for a reviewer pass (the prompt/brief
files a run will show its reviewers). A candidate that never
uses a provided source was scored against a task it did not
fully sit — the spec-axis half of this failure is the rig's
oldest defect class (a pass run without the spec it was meant
to judge against).

Provided sources, as this repo declares them:
- filenames in backticks in TASK.md (e.g. `spec.md`,
  `CODING_STANDARDS.md` — "The repo carries a spec (spec.md)
  and documented standards (CODING_STANDARDS.md); both are
  present"), resolved beside TASK.md or in the task's base/
  tree, and included only when the file actually exists;
- the conventional source files spec.md / standards.md /
  CODING_STANDARDS.md present beside TASK.md or in base/,
  whether or not TASK.md names them in backticks (the cert
  board's TASK.md files declare the axis, not the files).

expected.md is never a provided source: it is the grader's
material ("Do not read it before running the review") — a
candidate using it is check_leakage.py's failure, not a usage
credit here.

A source counts as USED when the candidate carries it the way
this rig's prompts carry material: under its section header
("--- spec.md ---", the prompts' own embedding convention) or
with its full text present (normalised as in check_brief.py —
case, whitespace and markdown emphasis folded). Per-source
detail on stdout, in check_brief.py's shape.

Intake discipline is P-21/P-23's, as in check_brief.py: a
candidate that is not a regular file is refused before any
read, every file-level failure is an ERROR line and a failed
verdict for the batch, and the check never dies on a data
shape. A task declaring no provided sources has nothing to
ignore: the check reports that and passes. Changes no scores;
this gates a run before scoring, it does not score.

Usage: python3 check_usage.py --task-dir <dir> <candidate-file> [...]
Exit 0 if every provided source is used, 1 if any is ignored
(or a candidate file errors), 2 on a usage error.
"""
import re
import sys
from pathlib import Path

CONVENTIONAL = ("spec.md", "standards.md", "CODING_STANDARDS.md")
GRADER_ONLY = {"expected.md"}


def normalise(s):
    s = s.lower()
    s = s.replace("**", "")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def provided_sources(task_dir):
    """The task's provided sources: [{"name", "path", "text"}]
    in declaration order (TASK.md backticks first, then the
    conventional files), deduplicated by resolved path.
    expected.md is excluded by name wherever it appears."""
    task_dir = Path(task_dir)
    task_md = task_dir / "TASK.md"
    names = []
    if task_md.is_file():
        for tok in re.findall(r"`([^`]+)`", task_md.read_text(
                encoding="utf-8", errors="replace")):
            name = Path(tok).name
            if "/" not in tok and name.endswith(".md") \
                    and name not in GRADER_ONLY \
                    and name not in names:
                names.append(name)
    for name in CONVENTIONAL:
        if name not in names:
            names.append(name)
    sources, seen = [], set()
    for name in names:
        for base in (task_dir, task_dir / "base"):
            p = base / name
            if p.is_file() and p.resolve() not in seen:
                seen.add(p.resolve())
                sources.append({"name": name, "path": p,
                                "text": p.read_text(
                                    encoding="utf-8",
                                    errors="replace")})
                break
    return sources


def usage_problems(candidate_text, sources):
    """The provided sources the candidate ignores: those whose
    section header ("--- <name> ---") and whose full normalised
    text are both absent from the candidate. Pure: no I/O."""
    norm = normalise(candidate_text)
    ignored = []
    for src in sources:
        if f"--- {src['name']} ---" in candidate_text:
            continue
        body = normalise(src["text"])
        if body and body in norm:
            continue
        ignored.append(src["name"])
    return ignored


def check(candidate_paths, task_dir):
    """Check a batch of candidate files (one candidate pass's
    material, judged together — a two-axis pass legitimately
    splits its sources across its two prompts) against the
    task's provided sources. Prints per-source PASS/FAIL and
    a VERDICT line; returns True iff nothing is ignored and
    every candidate file was readable."""
    sources = provided_sources(task_dir)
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
    joined = "\n".join(texts)
    names = ", ".join(str(p) for p in candidate_paths)
    if not sources:
        print(f"{names}: task {task_dir} declares no provided "
              "sources — nothing to ignore.")
        print("  VERDICT: PASS — no provided sources declared.")
        return True
    ignored = usage_problems(joined, sources)
    print(f"{names}: {len(sources) - len(ignored)}/{len(sources)} "
          f"provided sources used (task: {task_dir})")
    for src in sources:
        print(f"  {'PASS' if src['name'] not in ignored else 'FAIL'}"
              f"  {src['name']}")
    if ignored:
        print(f"  VERDICT: FAIL — provided source(s) ignored: "
              f"{', '.join(ignored)}. The pass did not sit the "
              "full task; re-send it with the source included.")
        return False
    print("  VERDICT: PASS — every provided source is used.")
    return True


def main():
    args = sys.argv[1:]
    task_dir, candidates = None, []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--task-dir":
            if i + 1 >= len(args):
                print("usage: check_usage.py --task-dir <dir> "
                      "<candidate-file> [...]", file=sys.stderr)
                return 2
            task_dir = args[i + 1]
            i += 2
        elif a.startswith("--task-dir="):
            task_dir = a.split("=", 1)[1]
            i += 1
        else:
            candidates.append(a)
            i += 1
    if not task_dir or not candidates:
        print("usage: check_usage.py --task-dir <dir> "
              "<candidate-file> [...]", file=sys.stderr)
        return 2
    if not Path(task_dir).is_dir():
        print(f"ERROR: task dir not found: {task_dir} — nothing "
              "was checked.", file=sys.stderr)
        return 2
    return 0 if check(candidates, task_dir) else 1


if __name__ == "__main__":
    sys.exit(main())
