#!/usr/bin/env python3
"""Boundary-case review routing + rubric ceiling (29 Dec 2026,
estate article upgrade B1 extension; GOOGLE-ACTIVE-LEARNING-
HIGH-FIDELITY-LABELS-2026 — ADAPT).

The note: expert judgement is spent only where the model is
provably confused — the decision boundary — the loop stops
when model-human alignment (Cohen's Kappa) matches
expert-to-expert alignment, and curated labels only beat
volume if expert labels exceed ~.8 pairwise Kappa.

Skill Optimizer has no fine-tuning loop and no crowdsourced
label pool, so the mechanism differs: the transfer is the
curation discipline over CANDIDATES.

- route_for_review(): only boundary cases go to human-grade
  review — candidates whose existing checkers disagree with
  each other, or whose score sits within a margin of the gate
  threshold. Everything else is decided by the checkers.
- rubric_ceiling(): reviewer-to-reviewer Kappa is the ceiling
  for any evaluation rubric; once candidate scoring's Kappa
  against reviewers reaches that ceiling, iterating the rubric
  further buys nothing — stop.

Usage: python3 boundary_review.py <candidates.json>
       [--threshold T] [--margin M]
candidates.json: [{"id": str, "score": float,
"checker_verdicts": [str, ...]}, ...]. Prints the routed ids
as JSON. Exit 2 on a usage error.
"""
import json
import sys
from pathlib import Path


def route_for_review(candidates, threshold=0.5, margin=0.05):
    """Ids of the boundary cases, in input order: checker
    disagreement (verdicts not all equal) or a score within
    `margin` of `threshold`. Pure."""
    routed = []
    for c in candidates:
        verdicts = c.get("checker_verdicts") or []
        disagree = len(set(verdicts)) > 1
        near = abs(c.get("score", 0.0) - threshold) <= margin
        if disagree or near:
            routed.append(c["id"])
    return routed


def cohens_kappa(pairs):
    """Cohen's Kappa for (rater_a, rater_b) label pairs."""
    if not pairs:
        raise ValueError("no pairs to score")
    n = len(pairs)
    agree = sum(1 for a, b in pairs if a == b) / n
    labels = {a for a, _ in pairs} | {b for _, b in pairs}
    expected = 0.0
    for lab in labels:
        pa = sum(1 for a, _ in pairs if a == lab) / n
        pb = sum(1 for _, b in pairs if b == lab) / n
        expected += pa * pb
    if expected >= 1.0:
        return 1.0
    return round((agree - expected) / (1.0 - expected), 6)


def rubric_ceiling(reviewer_pairs, candidate_pairs):
    """Reviewer-to-reviewer Kappa is the ceiling; candidate
    scoring at or above it means the rubric has converged —
    stop iterating it."""
    ceiling = cohens_kappa(reviewer_pairs)
    candidate = cohens_kappa(candidate_pairs)
    return {"reviewer_kappa": ceiling,
            "candidate_kappa": candidate,
            "at_ceiling": candidate >= ceiling,
            "reviewer_labels_reliable": ceiling > 0.8}


def main():
    args = sys.argv[1:]
    threshold, margin = 0.5, 0.05
    files = []
    i = 0
    while i < len(args):
        if args[i] == "--threshold" and i + 1 < len(args):
            threshold = float(args[i + 1])
            i += 2
        elif args[i] == "--margin" and i + 1 < len(args):
            margin = float(args[i + 1])
            i += 2
        else:
            files.append(args[i])
            i += 1
    if len(files) != 1:
        print("usage: boundary_review.py <candidates.json> "
              "[--threshold T] [--margin M]", file=sys.stderr)
        return 2
    f = Path(files[0])
    if not f.is_file():
        print(f"{files[0]}: ERROR — not a regular file",
              file=sys.stderr)
        return 2
    try:
        candidates = json.loads(f.read_text())
        routed = route_for_review(candidates, threshold, margin)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError,
            ValueError, KeyError) as e:
        print(f"{files[0]}: ERROR — {type(e).__name__}: {e}",
              file=sys.stderr)
        return 2
    print(json.dumps({"routed_to_review": routed,
                      "of": len(candidates)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
