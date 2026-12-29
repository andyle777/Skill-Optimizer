#!/usr/bin/env python3
"""Aggregation-property audit for vote summaries (29 Dec 2026,
estate article upgrade B1 extension;
GOOGLE-STRATEGYPROOF-TOURNAMENTS-2026 — ADAPT).

The note: Condorcet consistency and coalition-proofness cannot
both hold even for randomised tournament rules; the usable
responses are to bound the manipulation gain (approximate
strategy-proofness) or enrich the model with selfishness
weights.

Skill Optimizer votes over optimisation candidates, not
sports teams, and no new rule is imported — only the
impossibility-first framing and the bounded-gain reporting.
audit() takes vote.py's aggregated entries and states, in the
open:

- which property the strict-majority rule RELAXES
  (coalition-proofness: a coordinated minority can in
  principle move an outcome), and
- the worst-case manipulation-gain bound: a coalition of k
  of n reps can move any identity's vote share by at most
  k/n, so only identities whose margin to the majority
  threshold is within k/n are flippable by that coalition —
  those identities are named.

Reporting only: kept/abstain decisions are vote.py's and are
not recomputed here.

Usage: python3 aggregation_audit.py <vote-summary.json>
       [--coalition K]
The summary is vote.py's output JSON (its "kept" and
"abstain" lists). Prints the audit as JSON. Exit 2 on a
usage error.
"""
import json
import sys
from pathlib import Path


def audit(kept, abstain, reps, coalition=1):
    """Manipulation-gain audit over vote.py's entries. Pure.
    `reps` is the number of reps voted; entries carry 'votes'
    and 'identity' as vote.py emits them."""
    if reps <= 0:
        raise ValueError("reps must be positive")
    bound = coalition / reps
    flippable = []
    for entry in list(kept) + list(abstain):
        share = entry["votes"] / reps
        # Distance from the strict-majority threshold (> 0.5).
        margin = abs(share - 0.5) if share != 0.5 else 0.0
        # A single rep joining/leaving moves share by 1/reps;
        # an entry exactly at 0.5 (even reps) sits on the line.
        if margin <= bound:
            flippable.append(entry["identity"])
    return {
        "rule": "strict-majority vote (vote.py)",
        "retained_property":
            "majority consistency — an identity filed by a "
            "strict majority of reps is kept",
        "relaxed_property":
            "coalition-proofness — NOT held, and not claimed: "
            "a coordinated coalition can move outcomes within "
            "the bound below (impossibility: Condorcet "
            "consistency and coalition-proofness cannot both "
            "hold)",
        "coalition_size": coalition,
        "of_reps": reps,
        "manipulation_gain_bound": round(bound, 6),
        "flippable_identities": sorted(flippable),
    }


def main():
    args = sys.argv[1:]
    coalition = 1
    files = []
    i = 0
    while i < len(args):
        if args[i] == "--coalition" and i + 1 < len(args):
            coalition = int(args[i + 1])
            i += 2
        else:
            files.append(args[i])
            i += 1
    if len(files) != 1:
        print("usage: aggregation_audit.py <vote-summary.json> "
              "[--coalition K]", file=sys.stderr)
        return 2
    f = Path(files[0])
    if not f.is_file():
        print(f"{files[0]}: ERROR — not a regular file",
              file=sys.stderr)
        return 2
    try:
        summary = json.loads(f.read_text())
        result = audit(summary.get("kept", []),
                       summary.get("abstain", []),
                       summary["reps"], coalition)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError,
            ValueError, KeyError) as e:
        print(f"{files[0]}: ERROR — {type(e).__name__}: {e}",
              file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
