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
- "evidence" is a verbatim quote that is not a placeholder
  ("n/a", "none", "-", ...). Presence is non-empty + not a
  placeholder — there is NO length test (round-4 ruling 1,
  21 Dec 2026; see the amendment note below).

Exit status: 0 if every filing in every given file is anchored,
1 otherwise — so the check can gate a run before scoring.

Standing limit: every saved output in this rig predates the evidence
fields, so the check flags ALL historical filings. That is the check
working, not failing — and it is why wiring this gate into canonical
scoring (score_v3.py) is a separate proposal (buffer item D-03) that
needs fresh runs under the amended briefs, not a silent landing here.

Round-4 amendment (21 Dec 2026, Andy's order, on Aether's round-4
ruling 1): until this edit, this module was imported UNCHANGED by
score_v4.py and cert-board/board_score.py — that seal is broken
here, at Andy's explicit order, on Aether's written ruling (she
declined to sign the no-touch fallback). Presence previously
also required the quote to be at least 8 characters, measured on
the raw evidence string. That length arm was wrong in both
directions: it excluded genuine short quotes ("any(", "qty" —
real evidence for call-shaped defects) as "no verbatim evidence
quote", while admitting escape-dressed one-letter quotes
("a\n\n\n\n", 9+ raw characters) that normalise to a single
character and anchor anywhere (buffer P-07). The length test is
removed: presence is non-empty and not a placeholder, where
"placeholder" keeps its existing definition — the stripped
quote, lowercased, is in PLACEHOLDERS (which includes the empty
string). "Not evidence at all" now lives entirely in
score_v4.is_degenerate_quote (no alphanumeric run of >= 2 after
stripping), and "too thin to identify a defect" is score_v4's
reported, never-excluded category. The other presence problems
("no file" / "no line") are unchanged.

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
    # Round-4 ruling 1 (21 Dec 2026): NO length test. Presence is
    # non-empty + not a placeholder (PLACEHOLDERS includes "");
    # the old ">= 8 raw characters" arm is removed — see the
    # amendment note in the module docstring.
    if ev.lower() in PLACEHOLDERS:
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
