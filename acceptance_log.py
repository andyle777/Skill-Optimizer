#!/usr/bin/env python3
"""Checker-verdict acceptance reporting (29 Dec 2026, estate
article upgrade B1 extension; GOOGLE-AI-SOFTWARE-ENGINEERING-
AT-GOOGLE-2026 — ADAPT).

The note: improvement came from tuning on usage logs —
acceptances, rejections and corrections — with acceptance-
rate targets used to keep review cost worth it, and the
doctrine to measure online, not offline, because offline
metrics are only rough proxies of user value.

Skill Optimizer's evaluation is offline gate suites, so the
mechanism differs: the transfer is the instrumentation
discipline. Every checker verdict that a human or a later
pass acts on is logged as an event — accepted, rejected or
corrected — and acceptance_report() prints the acceptance
rate per checker ALONGSIDE the gate results. A checker whose
verdicts are routinely overridden (acceptance rate below
FLAG_THRESHOLD) is flagged by usage data, not by its offline
pass rate alone.

Event shape: {"checker": str,
"decision": "accepted" | "rejected" | "corrected"}.

Usage: python3 acceptance_log.py <events.jsonl>
Prints the per-checker report as JSON. Exit 2 on usage error.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

FLAG_THRESHOLD = 0.5
DECISIONS = ("accepted", "rejected", "corrected")


def acceptance_report(events):
    """Per-checker acceptance rates. Pure. Raises ValueError
    on an event with an unknown decision."""
    by_checker = defaultdict(Counter)
    for e in events:
        if e.get("decision") not in DECISIONS:
            raise ValueError(f"unknown decision {e.get('decision')!r}")
        by_checker[e.get("checker", "<unknown>")][e["decision"]] += 1
    report = {}
    for checker, counts in sorted(by_checker.items()):
        total = sum(counts.values())
        accepted = counts["accepted"]
        report[checker] = {
            "total": total,
            "accepted": accepted,
            "rejected": counts["rejected"],
            "corrected": counts["corrected"],
            "acceptance_rate": round(accepted / total, 4),
            "flagged_routinely_overridden":
                (accepted / total) < FLAG_THRESHOLD,
        }
    return report


def main():
    if len(sys.argv) != 2:
        print("usage: acceptance_log.py <events.jsonl>",
              file=sys.stderr)
        return 2
    f = Path(sys.argv[1])
    if not f.is_file():
        print(f"{sys.argv[1]}: ERROR — not a regular file",
              file=sys.stderr)
        return 2
    try:
        events = [json.loads(line) for line in
                  f.read_text().splitlines() if line.strip()]
        report = acceptance_report(events)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError,
            ValueError) as e:
        print(f"{sys.argv[1]}: ERROR — {type(e).__name__}: {e}",
              file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
