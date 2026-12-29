#!/usr/bin/env python3
"""Comparison-report requirement check (29 Dec 2026, estate
article upgrade B1 extension; GOOGLE-FEW-SHOT-TOOL-USE-2026).

The note's finding: across 340+ experiments, few-shot tool use
generally did not beat no-tool baselines once a strong
EMULATED-tool baseline was inserted, while costing up to 10x
the tokens; ignoring strategy cost was one of the five
pitfalls. So a Skill Optimizer comparison report is only
admissible if:

- it contains an emulated-tool baseline entry (a strategy
  whose "kind" is "emulated_tool": same scaffold, model-
  generated tool output) for tool-using strategies to be
  measured against, and
- every strategy entry prints its token cost beside its score
  ("token_cost" present and numeric, "score" present).

A report lacking either field is rejected, not scored.

Report shape (JSON):
  {"strategies": [{"name": str, "kind": str, "score": float,
                   "token_cost": int}, ...]}

Usage: python3 check_comparison.py <report.json> [...]
Exit 0 if every report is admissible, 1 if any is rejected,
2 on a usage error.
"""
import json
import sys
from pathlib import Path


def report_problems(report):
    """Problems with a parsed comparison report; [] = admissible.
    Pure: no I/O."""
    if not isinstance(report, dict) or \
            not isinstance(report.get("strategies"), list) or \
            not report["strategies"]:
        return ["report has no 'strategies' list"]
    problems = []
    strategies = report["strategies"]
    if not any(isinstance(s, dict) and s.get("kind") == "emulated_tool"
               for s in strategies):
        problems.append(
            "no emulated-tool baseline entry (kind='emulated_tool'); "
            "tool-using strategies must be reported against one")
    for s in strategies:
        if not isinstance(s, dict):
            problems.append("strategy entry is not an object")
            continue
        name = s.get("name", "<unnamed>")
        if not isinstance(s.get("score"), (int, float)):
            problems.append(f"strategy {name!r} has no numeric score")
        if not isinstance(s.get("token_cost"), (int, float)):
            problems.append(
                f"strategy {name!r} has no token cost printed "
                f"beside its score")
    return problems


def check(paths):
    ok = True
    for p in paths:
        f = Path(p)
        if not f.is_file():
            print(f"{p}: ERROR — not a regular file, nothing "
                  f"was checked", file=sys.stderr)
            ok = False
            continue
        try:
            report = json.loads(f.read_text())
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
            print(f"{p}: REJECTED — unreadable report "
                  f"({type(e).__name__}: {e})")
            ok = False
            continue
        problems = report_problems(report)
        if problems:
            ok = False
            for pr in problems:
                print(f"{p}: REJECTED — {pr}")
        else:
            print(f"{p}: PASS — emulated-tool baseline present, "
                  f"token cost printed beside every score.")
    return ok


def main():
    if len(sys.argv) < 2:
        print("usage: check_comparison.py <report.json> [...]",
              file=sys.stderr)
        return 2
    return 0 if check(sys.argv[1:]) else 1


if __name__ == "__main__":
    sys.exit(main())
