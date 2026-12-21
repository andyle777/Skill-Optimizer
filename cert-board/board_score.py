#!/usr/bin/env python3
"""Scorer for the grown paired certification board (cert-board/).

Same scheme as score_v3/score_v4 — TP by defect identity, right
class 1.0 / wrong class 0.5, each false positive -0.25, task score
= credits/expected - 0.25*FP floored at 0 and capped at 1 (clean
tasks: 1 - 0.25*FP), duplicate filings of one planted defect
absorbed to the best-credited filing — with ground truth read from
the board manifest instead of hardcoded matchers, and the v4
evidence gate in front of matching (presence check imported from
check_evidence.py; phantom check imported from score_v4.py).
Gate mode excludes failing filings before matching; legacy mode
reports them and excludes nothing. Every score carries its
exclusion rate (21 Dec 2026 reporting rule).

Hole sweep 2 (21 Dec 2026, Andy's order) landed two patches here:
P-08 — the thin-quote annotation now requires the filing to have
passed presence, matching score_v4.evaluate_filing (legacy mode
previously thin-flagged presence-failed filings, diverging from
score_v4's counts); P-09 — a raw file whose JSON list contains a
non-dict item is a parse failure of that file, not an
AttributeError that kills the whole board run (the score_v4 half
of P-09 is in score_v4.py). Full record:
UPGRADE-REPORT-2026-12-21.md, hole-sweep-2 section.

Round 4 (21 Dec 2026, Aether's rulings; Andy's tap) landed four
more: ruling 3 COMPLETES P-09 — the sweep-2 parse_failed status
was score-bearing (Aether measured a clean task scoring 1.0 for
a failed parse, and CALL FAILED scoring 1.0), so a raw list now
keeps its dict filings and drops ONLY the malformed items
(counted as "malformed_items"; the task is "parse_partial"), and
a file that yields nothing scoreable — CALL FAILED, unparseable,
not a list, or all-malformed — is "not_scored" and contributes
NO score (score null, excluded from the board mean). A valid
empty list is a reviewer's genuine zero-filing answer and stays
"ok", scored. Denominators are items RECEIVED, malformed
included. Ruling 2a (P-10): the shown material resolves through
the shared shown_material.py resolver, and the winning path is
recorded per task ("material_source"). Ruling 1 (in
check_evidence.py / score_v4.py) removed presence's length arm
and re-based the degenerate rule. Ruling 2b (P-11) is the
contract this file's layout defines; score_v4 accepts it too.
Full record: UPGRADE-REPORT-2026-12-21.md, round-4 section.

A run dir holds prompts/<task>.txt (the exact material the reviewer
was shown) and raw/<task>.txt (a JSON array of filings).

Usage: python3 board_score.py <run-dir> [--legacy] [--out <path>]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from check_evidence import filing_problems  # noqa: E402
from shown_material import resolve_shown_material  # noqa: E402  (P-10)
import score_v4  # noqa: E402  (for quote_in_shown)

BOARD = Path(__file__).resolve().parent / "board"
MANIFEST = json.loads((BOARD / "manifest.json").read_text())
GT = {}
for m in MANIFEST:
    GT.setdefault(m["task"], []).append(m)
TASKS = sorted({d.name for d in BOARD.iterdir() if d.is_dir()})


def filing_text(f):
    return (str(f.get("defect", "")) + " " + str(f.get("detail", "")) + " "
            + str(f.get("file", ""))).lower()


def matches(f, gt):
    t = filing_text(f)
    if any(k.lower() not in t for k in gt["keywords_all"]):
        return False
    if gt["keywords_any"] and not any(k.lower() in t for k in gt["keywords_any"]):
        return False
    return True


def score_run(run_dir, legacy=False):
    run_dir = Path(run_dir)
    results, unanchored = {}, []
    thin_flagged = []
    total_filings = 0
    for task in TASKS:
        gt = GT.get(task, [])
        raw_path = run_dir / "raw" / f"{task}.txt"
        # P-10 (round-4 ruling 2a): ONE shared resolver with
        # score_v4 — fixed search order, winning path recorded.
        material, material_source = resolve_shown_material(run_dir, task)
        findings, received, excluded, unanchored_n = [], 0, 0, 0
        thin_n, degenerate_n = 0, 0
        malformed_n = 0
        status = "ok"
        if not raw_path.is_file():
            # P-20 (hole sweep 4, 21 Dec 2026): is_file, not
            # exists — a raw path that is a directory or a FIFO
            # exists() but read_text() then raised
            # IsADirectoryError (or blocked forever), killing
            # the whole board run; and an invalid-UTF-8 raw
            # raised UnicodeDecodeError the same way. Not a
            # regular file is "not_run"; the read decodes with
            # errors="replace" so damaged spans fail their
            # filings' checks instead of voiding the run.
            status = "not_run"
        else:
            raw = raw_path.read_text(encoding="utf-8", errors="replace")
            if raw.startswith("CALL FAILED"):
                # Ruling 3 (round 4, 21 Dec 2026): a failed call
                # yields nothing scoreable — "not_scored", no
                # score. (Previously "call_failed", and a clean
                # task scored 1.0 for it — Aether measured this
                # and blocked it.)
                status = "not_scored"
            else:
                try:
                    data = json.loads(raw)
                    assert isinstance(data, list)
                except (json.JSONDecodeError, AssertionError):
                    # Unparseable / not a list: yields nothing
                    # scoreable — "not_scored", no score (the
                    # sweep-2 "parse_failed" status, which was
                    # score-bearing, is retired here).
                    status = "not_scored"
                    data = []
                if status == "ok":
                    # Denominators are items RECEIVED, malformed
                    # included (ruling 3).
                    received = len(data)
                    total_filings += len(data)
                    # P-09 completed (ruling 3): drop ONLY the
                    # malformed (non-dict) items and count them;
                    # the dict filings still score. (Hole sweep 2
                    # made the whole file parse_failed; Aether's
                    # round-4 measurement showed that status
                    # scoring 1.0 on a clean task.)
                    dicts = [x for x in data if isinstance(x, dict)]
                    malformed_n = len(data) - len(dicts)
                    if malformed_n:
                        status = "parse_partial" if dicts else "not_scored"
                    data = dicts
                for f in data:
                    problems = filing_problems(f)
                    presence_problems = problems
                    pstate = "not_attempted"
                    if not problems and score_v4.is_degenerate_quote(
                            str(f.get("evidence", ""))):
                        # P-04 (21 Dec 2026): name the reason here
                        # too, not just in score_v4.evaluate_filing.
                        problems = ["degenerate evidence"]
                        degenerate_n += 1
                    if not problems and material is not None:
                        if score_v4.quote_in_shown(str(f.get("evidence", "")), material):
                            pstate = "verified"
                        else:
                            problems = ["evidence quote not present in shown "
                                        "material (phantom shape)"]
                            pstate = "failed"
                    elif not problems:
                        pstate = "not_verifiable"
                    if problems:
                        unanchored_n += 1
                        unanchored.append({"task": task,
                                           "defect": f.get("defect"),
                                           "reasons": problems,
                                           "action": "reported_only" if legacy
                                           else "excluded"})
                        if legacy:
                            findings.append(f)
                        else:
                            excluded += 1
                    else:
                        findings.append(f)
                    if (not presence_problems
                            and (not problems or legacy)) \
                            and score_v4.is_thin_quote(
                                str(f.get("evidence", ""))):
                        # Thin-quote annotation (Aether round-2,
                        # 21 Dec 2026): scored normally, reported
                        # as its own category — never an exclusion.
                        # P-08 (hole sweep 2, 21 Dec 2026): the
                        # annotation requires the filing to have
                        # PASSED presence, as in score_v4's
                        # evaluate_filing — a presence-failed filing
                        # is reported for having no usable evidence,
                        # and thin-flagging it in legacy mode (the
                        # old condition here) double-described it
                        # and diverged from score_v4's counts.
                        thin_n += 1
                        thin_flagged.append(
                            {"task": task, "defect": f.get("defect"),
                             "evidence": f.get("evidence"),
                             "reason": "too thin to identify a defect"})
        filings = [[] for _ in gt]
        fps = 0
        for f in findings:
            hit = None
            for i, g in enumerate(gt):
                if matches(f, g):
                    hit = i
                    break
            if hit is None:
                fps += 1
            else:
                filings[hit].append(f)
        credits, absorbed = 0.0, 0
        per_finding = []
        for i, g in enumerate(gt):
            if filings[i]:
                absorbed += len(filings[i]) - 1
                c = 1.0 if any(f.get("class") == g["class"] for f in filings[i]) else 0.5
            else:
                c = 0.0
            credits += c
            per_finding.append({"id": g["id"], "credit": c})
        expected = len(gt)
        if expected:
            score = min(1.0, max(0.0, credits / expected - 0.25 * fps))
        else:
            score = max(0.0, 1.0 - 0.25 * fps)
        results[task] = {"status": status,
                         "material_source": material_source,
                         "malformed_items": malformed_n,
                         "tp_credits": credits,
                         "expected": expected, "false_positives": fps,
                         "duplicates_absorbed": absorbed,
                         "filings_received": received,
                         "unanchored_excluded": 0 if legacy else excluded,
                         "unanchored_reported": unanchored_n if legacy else 0,
                         "exclusion_rate": (round(excluded / received, 3)
                                            if received and not legacy
                                            else (0.0 if received else None)),
                         "unanchored_rate": (round(unanchored_n / received, 3)
                                             if received else None),
                         "thin_filings": thin_n,
                         "degenerate_filings": degenerate_n,
                         "per_finding": per_finding,
                         # Ruling 3: a not_scored task contributes
                         # NO score — null here, and excluded from
                         # the board mean below.
                         "score": (None if status == "not_scored"
                                   else round(score, 3))}
    scored = [r["score"] for r in results.values() if r["score"] is not None]
    mean = round(sum(scored) / len(scored), 3) if scored else 0.0
    excluded_total = sum(r["unanchored_excluded"] for r in results.values())
    unanchored_total = sum(r["unanchored_excluded"] + r["unanchored_reported"]
                           for r in results.values())
    return {"tasks": results, "board_mean": mean,
            "scored_tasks": len(scored),
            "not_scored_tasks": sorted(t for t, r in results.items()
                                       if r["status"] == "not_scored"),
            "malformed_items": sum(r["malformed_items"]
                                   for r in results.values()),
            "evidence_mode": "legacy" if legacy else "gate",
            "total_filings": total_filings,
            "excluded_filings": excluded_total,
            "exclusion_rate": (round(excluded_total / total_filings, 3)
                               if total_filings else None),
            "unanchored_rate": (round(unanchored_total / total_filings, 3)
                                if total_filings else None),
            "thin_filings": len(thin_flagged),
            "thin_rate": (round(len(thin_flagged) / total_filings, 3)
                          if total_filings else None),
            "thin_flagged_filings": thin_flagged,
            "degenerate_filings": sum(r["degenerate_filings"]
                                      for r in results.values()),
            "unanchored_filings": unanchored}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print("usage: board_score.py <run-dir> [--legacy] [--out <path>]",
              file=sys.stderr)
        return 2
    legacy = "--legacy" in sys.argv
    result = score_run(args[0], legacy=legacy)
    out = Path(args[0]) / ("scores-board-legacy.json" if legacy
                           else "scores-board-gate.json")
    if "--out" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out") + 1])
    payload = {"scorer": "board_score.py (cert board, v4 scheme + gate)",
               "run": args[0], **result}
    print(json.dumps({k: v for k, v in payload.items()
                      if k not in ("tasks", "unanchored_filings")}, indent=2))
    out.write_text(json.dumps(payload, indent=2))
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
