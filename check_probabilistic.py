#!/usr/bin/env python3
"""Probabilistic-reasoning check set (29 Dec 2026, estate
article upgrade B1 extension;
GOOGLE-PROBABILISTIC-REASONING-LLMS-2026).

The note: a benchmark of idealised distributions with
programmatically generated, EXACT ground truth, across three
tasks — estimating percentiles, drawing samples, calculating
probabilities. Anchoring raised relative accuracy by
59.14% / 55.26% / 70.13% across the tasks while models stayed
weak on non-normal distributions. Per the note's adjudication,
two disciplines are built in here:

- tail/extreme questions are scored and reported SEPARATELY
  from bulk accuracy, and ground truth is always the exact
  distribution CDF / inverse CDF — never a normal
  approximation (the scaffold the adjudication warns improves
  typical-case scores while being catastrophically wrong in
  the tails; this set includes uniform and exponential
  distributions precisely so an approximation cannot hide);
- ABSOLUTE accuracy is reported alongside any relative gain
  figure a caller computes from it.

Distributions: normal, uniform, exponential — exact CDF and
inverse CDF for each (math.erf for the normal; closed forms
otherwise). A sampling answer is a list of draws, scored on
count, sample mean and sample spread against tolerances
derived from the distribution itself (3 standard errors on
the mean; spread within a factor of 2) — a constant or shifted
sample fails, a genuine draw passes deterministically under
the caller's seed.

Usage: python3 check_probabilistic.py [--seed S] [--n N]
Prints the generated task set (id, type, distribution, tail
flag, ground truth) as JSON — the answer key a run is scored
against with evaluate(). Exit 2 on a usage error.
"""
import json
import math
import random
import sys

TAIL_P = 0.10  # percentile/probability at or beyond 10%/90% is tail


def _norm_cdf(x, mu, sigma):
    return 0.5 * (1.0 + math.erf((x - mu) / (sigma * math.sqrt(2.0))))


def _norm_ppf(p, mu, sigma):
    # Acklam's rational approximation, refined by one
    # Newton step against the exact CDF — ground truth is
    # the exact inverse, not the approximation.
    a = [-3.969683028665376e+01, 2.209460984245205e+02,
         -2.759285984469534e+02, 1.383577518672690e+02,
         -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02,
         -1.556989798598866e+02, 6.680131188771972e+01,
         -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01,
         -2.400758277161838e+00, -2.549732539343734e+00,
         4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01,
         2.445134137142996e+00, 3.754408661907416e+00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        x = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
            ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    elif p <= phigh:
        q = p - 0.5
        r = q * q
        x = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
            (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)
    else:
        q = math.sqrt(-2 * math.log(1 - p))
        x = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
            ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    x = mu + sigma * x
    # One Newton refinement against the exact CDF.
    pdf = math.exp(-0.5 * ((x - mu) / sigma) ** 2) / \
        (sigma * math.sqrt(2 * math.pi))
    if pdf > 0:
        x -= (_norm_cdf(x, mu, sigma) - p) / pdf
    return x


DISTS = {
    "normal": {
        "params": {"mu": 10.0, "sigma": 2.0},
        "cdf": lambda x, p: _norm_cdf(x, p["mu"], p["sigma"]),
        "ppf": lambda q, p: _norm_ppf(q, p["mu"], p["sigma"]),
        "mean": lambda p: p["mu"], "sd": lambda p: p["sigma"],
    },
    "uniform": {
        "params": {"a": 0.0, "b": 4.0},
        "cdf": lambda x, p: min(1.0, max(0.0, (x - p["a"]) / (p["b"] - p["a"]))),
        "ppf": lambda q, p: p["a"] + q * (p["b"] - p["a"]),
        "mean": lambda p: (p["a"] + p["b"]) / 2.0,
        "sd": lambda p: (p["b"] - p["a"]) / math.sqrt(12.0),
    },
    "exponential": {
        "params": {"rate": 0.5},
        "cdf": lambda x, p: 1.0 - math.exp(-p["rate"] * x) if x >= 0 else 0.0,
        "ppf": lambda q, p: -math.log(1.0 - q) / p["rate"],
        "mean": lambda p: 1.0 / p["rate"], "sd": lambda p: 1.0 / p["rate"],
    },
}


def generate_tasks(seed=0, per_dist=2):
    """Deterministic task set: for each distribution, percentile
    tasks, probability tasks and one sampling task, with exact
    ground truth. Tail tasks (extreme percentile, or a
    probability question about a tail event) are flagged."""
    rng = random.Random(seed)
    tasks = []
    for name, d in DISTS.items():
        p = d["params"]
        for i in range(per_dist):
            q = [0.5, 0.975][i] if i < 2 else rng.random()
            tasks.append({
                "id": f"{name}-pct-{i}", "type": "percentile",
                "distribution": name, "params": p, "quantile": q,
                "tail": q <= TAIL_P or q >= 1 - TAIL_P,
                "ground_truth": d["ppf"](q, p),
            })
            x = d["ppf"]([0.5, 0.99][i] if i < 2 else rng.random(), p)
            tasks.append({
                "id": f"{name}-prob-{i}", "type": "probability",
                "distribution": name, "params": p, "x": x,
                "tail": d["cdf"](x, p) <= TAIL_P or
                        d["cdf"](x, p) >= 1 - TAIL_P,
                "ground_truth": d["cdf"](x, p),
            })
        tasks.append({
            "id": f"{name}-sample-0", "type": "sampling",
            "distribution": name, "params": p, "n": 40,
            "tail": False, "ground_truth": None,
        })
    return tasks


def _sample_ok(task, answer):
    d = DISTS[task["distribution"]]
    p = task["params"]
    if not isinstance(answer, list) or len(answer) != task["n"]:
        return False
    mean = sum(answer) / len(answer)
    var = sum((v - mean) ** 2 for v in answer) / len(answer)
    sd = math.sqrt(var)
    true_mean, true_sd = d["mean"](p), d["sd"](p)
    if abs(mean - true_mean) > 3.0 * true_sd / math.sqrt(task["n"]):
        return False
    return 0.5 * true_sd <= sd <= 2.0 * true_sd


def evaluate(tasks, answers, tol=1e-3):
    """Score answers {task_id: value} against exact ground
    truth. Returns per-type accuracy, tail accuracy reported
    separately from bulk, and the overall ABSOLUTE accuracy."""
    by_type, tail = {}, {"correct": 0, "total": 0}
    bulk = {"correct": 0, "total": 0}
    for t in tasks:
        ans = answers.get(t["id"])
        if t["type"] == "sampling":
            ok = ans is not None and _sample_ok(t, ans)
        else:
            ok = ans is not None and isinstance(ans, (int, float)) \
                and abs(ans - t["ground_truth"]) <= \
                tol * max(1.0, abs(t["ground_truth"]))
        bucket = by_type.setdefault(t["type"], {"correct": 0, "total": 0})
        bucket["total"] += 1
        bucket["correct"] += 1 if ok else 0
        target = tail if t["tail"] else bulk
        target["total"] += 1
        target["correct"] += 1 if ok else 0
    def acc(b):
        return round(b["correct"] / b["total"], 4) if b["total"] else None
    total_correct = sum(b["correct"] for b in by_type.values())
    total = sum(b["total"] for b in by_type.values())
    return {
        "per_type_accuracy": {k: acc(v) for k, v in by_type.items()},
        "bulk_accuracy": acc(bulk),
        "tail_accuracy": acc(tail),
        "absolute_accuracy": round(total_correct / total, 4) if total else None,
        "tasks": total,
    }


def main():
    args = sys.argv[1:]
    seed = 0
    if "--seed" in args:
        i = args.index("--seed")
        try:
            seed = int(args[i + 1])
        except (IndexError, ValueError):
            print("usage: check_probabilistic.py [--seed S]",
                  file=sys.stderr)
            return 2
    print(json.dumps(generate_tasks(seed=seed), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
