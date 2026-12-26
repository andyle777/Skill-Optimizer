#!/usr/bin/env python3
"""Paired analysis for the certification board run (SkillReducer
protocol: paired design, 10,000-resample bootstrap CIs, Wilcoxon
signed-rank; per-instance retention kept visible per slice,
GEPA-style, rather than collapsed to one scalar).

Reads runs/variant-a and runs/variant-b, scores each under
board_score.py in gate and legacy modes, and compares the arms
per task (paired on the same fixtures). Only tasks both arms
completed (status ok) enter the paired statistics; exclusions
from pairing are counted and named.

Usage: python3 analyze.py
Writes runs/analysis.json and prints the summary.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import board_score  # noqa: E402

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "runs"
rng = random.Random(20261221)


def bootstrap_ci(diffs, resamples=10000):
    if not diffs:
        return None
    n = len(diffs)
    means = []
    for _ in range(resamples):
        means.append(sum(diffs[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    return {"mean_diff": round(sum(diffs) / n, 4),
            "ci95": [round(means[int(0.025 * resamples)], 4),
                     round(means[int(0.975 * resamples)], 4)],
            "half_width": round((means[int(0.975 * resamples)]
                                 - means[int(0.025 * resamples)]) / 2, 4)}


def wilcoxon(diffs):
    d = [x for x in diffs if x != 0]
    n = len(d)
    if n == 0:
        return {"n_nonzero": 0, "z": 0.0, "p_two_sided": 1.0}
    ranked = sorted(range(n), key=lambda i: abs(d[i]))
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(d[ranked[j + 1]]) == abs(d[ranked[i]]):
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[ranked[k]] = avg
        i = j + 1
    wplus = sum(r for r, x in zip(ranks, d) if x > 0)
    mu = n * (n + 1) / 4
    sigma = math.sqrt(n * (n + 1) * (2 * n + 1) / 24)
    z = (wplus - mu) / sigma if sigma else 0.0
    p = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
    return {"n_nonzero": n, "w_plus": wplus, "z": round(z, 3),
            "p_two_sided": round(p, 4)}


def per_slice_legacy(scores, paired):
    out = {}
    for t in paired:
        slice_name = "-".join(t.split("-")[:2])
        s = out.setdefault(slice_name, {"findings": 0, "a_credit": 0.0,
                                        "b_credit": 0.0})
        for variant, key in (("a", "a_credit"), ("b", "b_credit")):
            for p in scores[(variant, "legacy")]["tasks"][t]["per_finding"]:
                s["findings"] += 1 if variant == "a" else 0
                s[key] += p["credit"]
    return {k: {"findings": v["findings"],
                "a_mean_credit": round(v["a_credit"] / v["findings"], 3) if v["findings"] else None,
                "b_mean_credit": round(v["b_credit"] / v["findings"], 3) if v["findings"] else None}
            for k, v in sorted(out.items())}


def main():
    scores = {}
    for variant in ("a", "b"):
        for mode, legacy in (("gate", False), ("legacy", True)):
            r = board_score.score_run(RUNS / f"variant-{variant}", legacy=legacy)
            (RUNS / f"variant-{variant}" /
             f"scores-board-{mode}.json").write_text(json.dumps(r, indent=2))
            scores[(variant, mode)] = r
    paired, dropped = [], []
    for task in board_score.TASKS:
        a = scores[("a", "gate")]["tasks"][task]
        b = scores[("b", "gate")]["tasks"][task]
        if a["status"] == "ok" and b["status"] == "ok":
            paired.append(task)
        elif a["status"] != "not_run" or b["status"] != "not_run":
            dropped.append({"task": task, "a": a["status"], "b": b["status"]})
    diffs_gate = [scores[("a", "gate")]["tasks"][t]["score"]
                  - scores[("b", "gate")]["tasks"][t]["score"] for t in paired]
    diffs_legacy = [scores[("a", "legacy")]["tasks"][t]["score"]
                    - scores[("b", "legacy")]["tasks"][t]["score"] for t in paired]
    # per-finding retention (gate mode), paired tasks only
    retention = {"both_full": 0, "a_only": 0, "b_only": 0,
                 "partial_or_none": 0}
    per_slice = {}
    n_findings = 0
    for t in paired:
        slice_name = "-".join(t.split("-")[:2])
        s = per_slice.setdefault(slice_name, {"findings": 0, "a_credit": 0.0,
                                              "b_credit": 0.0})
        fa = {p["id"]: p["credit"] for p in
              scores[("a", "gate")]["tasks"][t]["per_finding"]}
        fb = {p["id"]: p["credit"] for p in
              scores[("b", "gate")]["tasks"][t]["per_finding"]}
        for fid, ca in fa.items():
            cb = fb.get(fid, 0.0)
            n_findings += 1
            s["findings"] += 1
            s["a_credit"] += ca
            s["b_credit"] += cb
            if ca == 1.0 and cb == 1.0:
                retention["both_full"] += 1
            elif ca > cb:
                retention["a_only"] += 1
            elif cb > ca:
                retention["b_only"] += 1
            else:
                retention["partial_or_none"] += 1
    out = {
        "paired_tasks": len(paired), "dropped_from_pairing": dropped,
        "planted_findings_in_paired_tasks": n_findings,
        "board_mean_gate": {v: scores[(v, "gate")]["board_mean"] for v in ("a", "b")},
        "board_mean_legacy": {v: scores[(v, "legacy")]["board_mean"] for v in ("a", "b")},
        "scored_subset_mean_gate": {
            v: round(sum(scores[(v, "gate")]["tasks"][t]["score"] for t in paired)
                     / len(paired), 3) for v in ("a", "b")},
        "scored_subset_mean_legacy": {
            v: round(sum(scores[(v, "legacy")]["tasks"][t]["score"] for t in paired)
                     / len(paired), 3) for v in ("a", "b")},
        "exclusion_rate_gate": {v: scores[(v, "gate")]["exclusion_rate"] for v in ("a", "b")},
        "unanchored_rate_legacy": {v: scores[(v, "legacy")]["unanchored_rate"] for v in ("a", "b")},
        "paired_diff_gate": {**bootstrap_ci(diffs_gate), "wilcoxon": wilcoxon(diffs_gate)},
        "paired_diff_legacy": {**bootstrap_ci(diffs_legacy), "wilcoxon": wilcoxon(diffs_legacy)},
        "retention_gate_mode": retention,
        "per_slice_gate_mode": {k: {"findings": v["findings"],
                                    "a_mean_credit": round(v["a_credit"] / v["findings"], 3) if v["findings"] else None,
                                    "b_mean_credit": round(v["b_credit"] / v["findings"], 3) if v["findings"] else None}
                                for k, v in sorted(per_slice.items())},
        "per_slice_legacy_mode": per_slice_legacy(scores, paired),
    }
    # Held-out regression gate (26 Dec 2026, heldout_gate.py):
    # when a seal exists, the paired arms are gate-checked on
    # the sealed subset (baseline = variant-b, candidate =
    # variant-a) and the verdict rides along in the analysis.
    # A broken seal or a gate error attaches its verdict; the
    # analysis itself is never blocked.
    try:
        import heldout_gate
        if heldout_gate.DEFAULT_MANIFEST.is_file():
            out["heldout_gate"] = heldout_gate.evaluate(
                RUNS / "variant-b", RUNS / "variant-a")
    except Exception as exc:  # gate machinery, not data
        out["heldout_gate"] = {"verdict": "ERROR",
                               "reason": f"{type(exc).__name__}: {exc}"}
    (RUNS / "analysis.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
