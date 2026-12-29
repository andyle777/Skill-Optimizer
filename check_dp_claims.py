#!/usr/bin/env python3
"""Differential-privacy claim check (29 Dec 2026, estate
article upgrade B1 extension; GOOGLE-DP-SYNTHETIC-TRAINING-
DATA-FINETUNING-2026).

The note's adjudication: the source post never states the
epsilon (or delta) actually used, and "a differential-privacy
guarantee without its parameter is a shape without a size" —
the guarantee is unverifiable without it. This checker applies
that rule to material Skill Optimizer evaluates: any text that
CLAIMS differential privacy (for synthetic data, training, or
anything else) must state both an epsilon value and a delta
value somewhere in the same document. A claim with either
parameter absent fails; a document making no DP claim passes
(nothing was claimed, nothing to verify).

Pure text scan, no scoring — like check_leakage.py /
check_usage.py, this gates material before it is trusted.

Usage: python3 check_dp_claims.py <file> [...]
Exit 0 if no unverifiable DP claim, 1 if any, 2 on usage error.
"""
import re
import sys
from pathlib import Path

CLAIM = re.compile(
    r"differential(?:ly)?[ -]private|differential privacy|"
    r"\bDP[ -](?:trained|synthetic|guarantee|training|data)\b|"
    r"\b(?:epsilon|ε)[ -]?DP\b", re.I)
EPSILON = re.compile(r"(?:epsilon|ε|eps)\s*[:=]?\s*(\d+(?:\.\d+)?)", re.I)
DELTA = re.compile(r"(?:delta|δ)\s*[:=]?\s*(\d+(?:\.\d+)?(?:e-?\d+)?)", re.I)


def dp_problems(text):
    """[] if the text makes no DP claim or states both epsilon
    and delta values; otherwise the list of missing parameters
    ('epsilon' / 'delta'). Pure: no I/O."""
    if not CLAIM.search(text):
        return []
    missing = []
    if not EPSILON.search(text):
        missing.append("epsilon")
    if not DELTA.search(text):
        missing.append("delta")
    return missing


def check(paths):
    """Prints per-file verdicts; True iff every file is a
    readable regular file with no unverifiable DP claim."""
    ok = True
    for p in paths:
        f = Path(p)
        if not f.is_file():
            print(f"{p}: ERROR — not a regular file, nothing "
                  f"was checked", file=sys.stderr)
            ok = False
            continue
        try:
            text = f.read_text()
        except (OSError, UnicodeDecodeError) as e:
            print(f"{p}: ERROR — unreadable "
                  f"({type(e).__name__}: {e})", file=sys.stderr)
            ok = False
            continue
        missing = dp_problems(text)
        if missing:
            ok = False
            print(f"{p}: FAIL — differential-privacy claim "
                  f"without stated {', '.join(missing)}; the "
                  f"guarantee is unverifiable without its "
                  f"parameters.")
        else:
            print(f"{p}: PASS — no unverifiable DP claim.")
    return ok


def main():
    if len(sys.argv) < 2:
        print("usage: check_dp_claims.py <file> [...]",
              file=sys.stderr)
        return 2
    return 0 if check(sys.argv[1:]) else 1


if __name__ == "__main__":
    sys.exit(main())
