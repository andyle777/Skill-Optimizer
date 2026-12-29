#!/usr/bin/env python3
"""Benchmark-fitness audit for gate items (29 Dec 2026, estate
article upgrade B1 extension; GOOGLE-MED-GEMINI-2026).

The note's claim: expert clinicians auditing MedQA found 7.4%
of its questions unfit for evaluation (missing key information
or multiple plausible interpretations), putting the effective
ceiling near ~93% at a 91.1% score. A gate score printed
without its unfit percentage overstates what the gate can
certify. This audit samples (or takes all) gate items, flags
the unfit ones, and prints the unfit percentage to sit beside
every gate score.

An item is unfit when:
- its prompt/question text is missing or empty, or its
  expected answer is missing/empty — "missing_information"; or
- it carries more than one defensible answer —
  "multiple_defensible_answers".

Item shape (JSON list): {"id": str, "prompt": str,
"expected": str, "defensible_answers": [str, ...] (optional)}.

Usage: python3 check_benchmark_fitness.py <items.json>
       [--sample N] [--seed S]
Prints the audit as JSON plus a one-line summary. Exit 0
always for a readable items file (unfit items are a finding,
not a crash); 2 on a usage error.
"""
import json
import random
import sys
from pathlib import Path


def item_problems(item):
    problems = []
    if not str(item.get("prompt") or "").strip() or \
            not str(item.get("expected") or "").strip():
        problems.append("missing_information")
    answers = item.get("defensible_answers") or []
    if len(answers) > 1:
        problems.append("multiple_defensible_answers")
    return problems


def audit(items, sample=None, seed=0):
    """Audit all items, or a deterministic sample of `sample`
    items (seeded, so the figure beside a gate score is
    reproducible). Pure: no I/O."""
    chosen = list(items)
    if sample is not None and sample < len(chosen):
        chosen = random.Random(seed).sample(chosen, sample)
    flagged = []
    for item in chosen:
        problems = item_problems(item)
        if problems:
            flagged.append({"id": item.get("id", "<no id>"),
                            "problems": problems})
    total = len(chosen)
    unfit = len(flagged)
    return {
        "items_audited": total,
        "unfit": unfit,
        "unfit_pct": round(100.0 * unfit / total, 2) if total else 0.0,
        "flagged": flagged,
    }


def main():
    args = sys.argv[1:]
    sample, seed = None, 0
    files = []
    i = 0
    while i < len(args):
        if args[i] == "--sample" and i + 1 < len(args):
            sample = int(args[i + 1])
            i += 2
        elif args[i] == "--seed" and i + 1 < len(args):
            seed = int(args[i + 1])
            i += 2
        else:
            files.append(args[i])
            i += 1
    if len(files) != 1:
        print("usage: check_benchmark_fitness.py <items.json> "
              "[--sample N] [--seed S]", file=sys.stderr)
        return 2
    f = Path(files[0])
    if not f.is_file():
        print(f"{files[0]}: ERROR — not a regular file",
              file=sys.stderr)
        return 2
    try:
        items = json.loads(f.read_text())
        assert isinstance(items, list)
        result = audit(items, sample=sample, seed=seed)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError,
            AssertionError, ValueError) as e:
        print(f"{files[0]}: ERROR — {type(e).__name__}: {e}",
              file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    print(f"benchmark fitness: {result['unfit']} of "
          f"{result['items_audited']} items unfit "
          f"({result['unfit_pct']}%) — print beside the gate score")
    return 0


if __name__ == "__main__":
    sys.exit(main())
