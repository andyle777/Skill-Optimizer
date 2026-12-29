#!/usr/bin/env python3
"""Best-of-pool evaluation mode (29 Dec 2026, estate article
upgrade B1 extension; GOOGLE-ITERATIVE-BC-MAX-COMPILER-2026).

Iterative BC-Max imitates the per-program BEST of a baseline
pool (including its own predecessors), weights the objective
toward the worst program to guard distribution shift, and
improves in ~5-10 iterations. Transferred to Skill Optimizer
candidate evaluation:

- per candidate item, record which baseline strategy won;
- report the worst-item best score alongside the mean of the
  per-item bests (the mean alone hides the item the pool is
  worst at — the distribution-shift guard);
- cap self-imitation rounds at MAX_ROUNDS (10): a run claiming
  more rounds is refused, not reported.

Input shape: {item_id: {strategy_name: score, ...}, ...}
plus the number of self-imitation rounds already used.

Usage: python3 best_of_pool.py <scores.json> [--rounds N]
where scores.json is the mapping above. Prints the report as
JSON; exit 1 if the round cap is exceeded, 2 on usage error.
"""
import json
import sys
from pathlib import Path

MAX_ROUNDS = 10


def best_of_pool(item_scores, rounds_used=0):
    """The best-of-pool report. Raises ValueError if
    rounds_used exceeds MAX_ROUNDS or an item has no scores."""
    if rounds_used > MAX_ROUNDS:
        raise ValueError(
            f"self-imitation rounds {rounds_used} exceed the "
            f"cap of {MAX_ROUNDS}; the run is refused, not "
            f"reported")
    if not item_scores:
        raise ValueError("no items to evaluate")
    winners = {}
    bests = {}
    for item, scores in item_scores.items():
        if not scores:
            raise ValueError(f"item {item!r} has no strategy scores")
        winner = max(scores, key=lambda s: scores[s])
        winners[item] = winner
        bests[item] = scores[winner]
    worst_item = min(bests, key=lambda i: bests[i])
    return {
        "per_item_winner": winners,
        "per_item_best": bests,
        "mean_best": round(sum(bests.values()) / len(bests), 6),
        "worst_item": worst_item,
        "worst_item_best": bests[worst_item],
        "rounds_used": rounds_used,
        "rounds_cap": MAX_ROUNDS,
    }


def main():
    args = sys.argv[1:]
    rounds = 0
    if "--rounds" in args:
        i = args.index("--rounds")
        try:
            rounds = int(args[i + 1])
        except (IndexError, ValueError):
            print("usage: best_of_pool.py <scores.json> "
                  "[--rounds N]", file=sys.stderr)
            return 2
        args = args[:i] + args[i + 2:]
    if len(args) != 1:
        print("usage: best_of_pool.py <scores.json> [--rounds N]",
              file=sys.stderr)
        return 2
    f = Path(args[0])
    if not f.is_file():
        print(f"{args[0]}: ERROR — not a regular file",
              file=sys.stderr)
        return 2
    try:
        data = json.loads(f.read_text())
        report = best_of_pool(data, rounds)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError,
            ValueError) as e:
        print(f"{args[0]}: ERROR — {type(e).__name__}: {e}",
              file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
