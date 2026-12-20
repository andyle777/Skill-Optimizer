#!/usr/bin/env python3
"""Multi-rep paired analysis for the certification board
(fix pass, 21 Dec 2026; buffer P-02 — reps before items).

Rep 1 lives in runs/variant-{a,b} (scored by analyze.py; its
output is preserved under the top-level keys of analysis.json).
Additional reps live in runs/rep<N>/variant-{a,b}. This script
scores every rep dir under board_score.py (gate + legacy),
averages each task's score across the reps that completed it
(per arm), and recomputes the paired statistics on those
rep-averaged task scores: bootstrap 95% CI (10,000 resamples,
same protocol as analyze.py) and Wilcoxon signed-rank. It also
reports the within-task rep-to-rep SD per arm — the prediction
noise Wang (arXiv:2512.21326) says dominates — and per-rep gate
exclusion rates.

Pairing rule: a task is paired if rep 1 completed (status ok) on
both arms; later reps contribute to a task-arm's mean wherever
that rep's pass completed. Imbalances are counted and named.

Usage: python3 analyze_reps.py
Writes runs/analysis.json (rep-1 keys preserved, "multi_rep"
section added) and prints the multi-rep summary.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import board_score  # noqa: E402
from analyze import bootstrap_ci, wilcoxon  # noqa: E402

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "runs"


def rep_dirs():
    reps = {1: RUNS}
    n = 2
    while True:
        base = RUNS / f"rep{n}"
        # A rep counts only if it produced at least one raw pass;
        # a cap-blocked rep (run-log only, no raws) is evidence for
        # the report, not a data source.
        has_raw = any(base.glob("variant-*/raw/*.txt"))
        if not has_raw:
            break
        reps[n] = base
        n += 1
    return reps


def main():
    reps = rep_dirs()
    scores = {}  # (rep, variant, mode) -> score_run result
    for rep, base in reps.items():
        for variant in ("a", "b"):
            rdir = base / f"variant-{variant}"
            if not rdir.exists():
                continue
            for mode, legacy in (("gate", False), ("legacy", True)):
                r = board_score.score_run(rdir, legacy=legacy)
                (rdir / f"scores-board-{mode}.json").write_text(
                    json.dumps(r, indent=2))
                scores[(rep, variant, mode)] = r
    rep1 = json.loads((RUNS / "analysis.json").read_text())
    paired = []
    dropped = rep1.get("dropped_from_pairing", [])
    for task in board_score.TASKS:
        a = scores[(1, "a", "gate")]["tasks"][task]
        b = scores[(1, "b", "gate")]["tasks"][task]
        if a["status"] == "ok" and b["status"] == "ok":
            paired.append(task)
    out = {"reps_available": sorted(reps), "paired_tasks": len(paired),
           "rep_counts": {}, "imbalanced": []}
    means = {}  # (variant, mode) -> {task: mean score}
    sds = {}    # variant -> [within-task SDs, legacy]
    for variant in ("a", "b"):
        counts = {}
        for mode in ("gate", "legacy"):
            mt = {}
            for task in paired:
                vals = []
                for rep in sorted(reps):
                    r = scores.get((rep, variant, mode))
                    if r and r["tasks"][task]["status"] == "ok":
                        vals.append(r["tasks"][task]["score"])
                if vals:
                    mt[task] = sum(vals) / len(vals)
                    if mode == "legacy":
                        counts[task] = len(vals)
            means[(variant, mode)] = mt
        out["rep_counts"][variant] = counts
        sd_list = []
        for task in paired:
            vals = [scores[(rep, variant, "legacy")]["tasks"][task]["score"]
                    for rep in sorted(reps)
                    if scores.get((rep, variant, "legacy"))
                    and scores[(rep, variant, "legacy")]["tasks"][task]["status"] == "ok"]
            if len(vals) > 1:
                m = sum(vals) / len(vals)
                sd_list.append(math.sqrt(sum((v - m) ** 2 for v in vals)
                                         / (len(vals) - 1)))
        sds[variant] = round(sum(sd_list) / len(sd_list), 4) if sd_list else None
    for task in paired:
        if out["rep_counts"]["a"].get(task) != out["rep_counts"]["b"].get(task):
            out["imbalanced"].append(
                {"task": task, "a_reps": out["rep_counts"]["a"].get(task),
                 "b_reps": out["rep_counts"]["b"].get(task)})
    for mode in ("legacy", "gate"):
        diffs = [means[("a", mode)][t] - means[("b", mode)][t] for t in paired]
        out[f"paired_diff_{mode}_repavg"] = {
            **bootstrap_ci(diffs), "wilcoxon": wilcoxon(diffs)}
        out[f"subset_mean_{mode}_repavg"] = {
            v: round(sum(means[(v, mode)][t] for t in paired) / len(paired), 3)
            for v in ("a", "b")}
    out["within_task_rep_sd_legacy"] = sds
    # per-slice legacy credit per finding, averaged across reps
    per_slice = {}
    n_findings = 0
    for task in paired:
        slice_name = "-".join(task.split("-")[:2])
        s = per_slice.setdefault(slice_name, {"findings": 0,
                                              "a_credit": 0.0,
                                              "b_credit": 0.0})
        for variant, key in (("a", "a_credit"), ("b", "b_credit")):
            rep_credits = []
            for rep in sorted(reps):
                r = scores.get((rep, variant, "legacy"))
                if r and r["tasks"][task]["status"] == "ok":
                    rep_credits.append(
                        {p["id"]: p["credit"]
                         for p in r["tasks"][task]["per_finding"]})
            if not rep_credits:
                continue
            ids = rep_credits[0].keys()
            for fid in ids:
                s[key] += sum(rc.get(fid, 0.0) for rc in rep_credits) \
                    / len(rep_credits)
                if variant == "a":
                    s["findings"] += 1
    for v in per_slice.values():
        n_findings += v["findings"]
    out["planted_findings_in_paired_tasks"] = n_findings
    out["per_slice_legacy_repavg"] = {
        k: {"findings": v["findings"],
            "a_mean_credit": round(v["a_credit"] / v["findings"], 3) if v["findings"] else None,
            "b_mean_credit": round(v["b_credit"] / v["findings"], 3) if v["findings"] else None}
        for k, v in sorted(per_slice.items())}
    out["exclusion_rate_gate_by_rep"] = {
        f"rep{rep}": {v: scores[(rep, v, "gate")]["exclusion_rate"]
                      for v in ("a", "b") if (rep, v, "gate") in scores}
        for rep in sorted(reps)}
    out["excluded_counts_gate_by_rep"] = {
        f"rep{rep}": {v: {"excluded": scores[(rep, v, "gate")]["excluded_filings"],
                          "total": scores[(rep, v, "gate")]["total_filings"]}
                      for v in ("a", "b") if (rep, v, "gate") in scores}
        for rep in sorted(reps)}
    merged = {**rep1, "multi_rep": out}
    (RUNS / "analysis.json").write_text(json.dumps(merged, indent=2))
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
