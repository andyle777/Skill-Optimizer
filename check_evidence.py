#!/usr/bin/env python3
"""Evidence-anchor check for reviewer pass outputs (D-01, audit fix 1).

Companion to the EVIDENCE RULE added to the brief templates in
groq-run/run_groq.py (15 Dec 2026): every filing must carry its
evidence — file, line, and the exact code quoted verbatim. This
script audits saved raw outputs and reports every filing that lacks
a usable citation. It changes no scores.

A filing counts as ANCHORED only if all three hold:
- "file" names a file (non-empty);
- "line" is present and non-empty (a line number or range);
- "evidence" is a verbatim quote of at least 8 characters that is not
  a placeholder ("n/a", "none", "-", ...).

Exit status: 0 if every filing in every given file is anchored,
1 otherwise — so the check can gate a run before scoring.

Standing limit: every saved output in this rig predates the evidence
fields, so the check flags ALL historical filings. That is the check
working, not failing — and it is why wiring this gate into canonical
scoring (score_v3.py) is a separate proposal (buffer item D-03) that
needs fresh runs under the amended briefs, not a silent landing here.

Usage: python3 check_evidence.py <raw.txt> [raw2.txt ...]
"""
import json
import sys
from pathlib import Path

PLACEHOLDERS = {"", "n/a", "na", "none", "-", "null", "todo", "?"}


def filing_problems(f):
    problems = []
    if not str(f.get("file", "")).strip():
        problems.append("no file")
    line = f.get("line")
    if line is None or str(line).strip().lower() in PLACEHOLDERS:
        problems.append("no line")
    ev = str(f.get("evidence", "")).strip()
    if ev.lower() in PLACEHOLDERS or len(ev) < 8:
        problems.append("no verbatim evidence quote")
    return problems


def main():
    files = sys.argv[1:]
    if not files:
        print("usage: check_evidence.py <raw.txt> [...]", file=sys.stderr)
        return 2
    total = bad = 0
    for p in files:
        data = json.loads(Path(p).read_text())
        assert isinstance(data, list), p
        for f in data:
            total += 1
            problems = filing_problems(f)
            if problems:
                bad += 1
                print(f"{Path(p).name}: UNANCHORED "
                      f"{f.get('defect', '?')!r} — {', '.join(problems)}")
    print(f"checked {total} filings: {total - bad} anchored, {bad} unanchored")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
