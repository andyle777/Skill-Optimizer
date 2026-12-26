#!/usr/bin/env python3
"""Trace -> eval authorship for the certification board
(26 Dec 2026, Andy's order; NVIDIA Dev Engine upgrade of Skill
Optimizer — pattern: Trace -> Eval Loop, NVIDIA-AI-Blueprints/
nemoclaw-community harness-optimization tutorial, with the Data
Flywheel's discipline that production logs become curated eval
data).

What this is: the board's recorded runs are TRAACES of the rig's
own failures — per-finding credits, false-positive filings,
evidence-gate exclusions — scored by board_score.py. Until now
those failures were read by a human and turned into buffer items
by hand. This module mechanises the authorship half of the loop:
it censuses the failures across recorded run dirs, and for every
failure mode that RECURS (in at least --min-traces distinct run
dirs; one-off noise authors nothing) it writes a candidate eval
task in the board's own layout — a focused re-test of the exact
failure, cloned from the source task's fixture, with provenance.

What this is NOT:
- Candidates are PROPOSALS. Nothing here writes to board/, the
  manifest, or any recorded run; adoption of a candidate into
  the board is a human decision (framework principle 8: nothing
  self-applies), and the sealed held-out subset
  (heldout_gate.py) is what guards the board itself.
- "Trace" here means the board's recorded run traces (filings +
  scores). It is not the universality addendum's agent-execution
  trace adapter (addendum SS7), which remains blocked on its
  behavioural identity oracle and is untouched by this module.

Failure modes censused, per trace (one run dir, scored by
board_score in both modes):
- missed: a planted finding whose LEGACY credit is 0.0 — no
  filing matched it (legacy mode, so an evidence exclusion does
  not masquerade as a detection failure).
- wrong-class: legacy credit 0.5 — identity matched, class
  wrong (the class-rule failure shape).
- false-positive: a filing (legacy set) matching no planted
  finding, keyed by (task, normalised defect text) so the same
  invention recurring across traces counts once per trace.
- evidence-excluded: a GATE-mode unanchored filing, keyed by
  (task, normalised defect text, reason class). When the filing
  matches a planted finding it authors a narrowed re-test of
  that finding; when it matches nothing it is censused only
  (an FP with bad evidence is the FP mode's business).
- not-scored tasks (CALL FAILED / unparseable / all-malformed)
  are instrument events, not reviewer failure modes: censused
  and reported, never authored.

Candidate layout = board layout (TASK.md, spec.md|standards.md,
base/, changed/, <id>.diff, expected.md) plus provenance.json.
For missed / wrong-class / evidence-excluded the expected.md is
NARROWED to the failed finding — a focused re-test; the
narrowing is stated on the face of the candidate. For
false-positive the expected set is the source task's full set:
the candidate measures whether that filing recurs while the
real findings still land.

Intake discipline is P-23's: every path is is_file()-checked
before any read (a directory or FIFO raw is refused before it
can hang or traceback), reads decode with errors="replace",
and JSON failures land in named statuses, never tracebacks.

Usage: python3 trace_eval.py <run-dir> [<run-dir> ...]
       [--min-traces 2] [--out DIR] [--modes a,b,c]
Writes <out>/candidates.json, <out>/CANDIDATES.md and one
directory per candidate under <out>/. Default out:
cert-board/trace-candidates (must not already hold candidates;
--replace overwrites a previous authorship output).
"""
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import board_score  # noqa: E402
from verdict_core import DEGENERATE_REASON, PHANTOM_REASON  # noqa: E402

HERE = Path(__file__).resolve().parent
BOARD = HERE / "board"
DEFAULT_OUT = HERE / "trace-candidates"
ALL_MODES = ("missed", "wrong-class", "false-positive",
             "evidence-excluded")


def _norm(text):
    return re.sub(r"\s+", " ", str(text or "").strip().lower())


def load_filings(raw_path):
    """Guarded raw-filing load (P-23 discipline, mirroring
    board_score's own intake): returns (status, dict_filings).
    A non-regular file is refused BEFORE any read."""
    if not raw_path.is_file():
        return "not_run", []
    raw = raw_path.read_text(encoding="utf-8", errors="replace")
    if raw.startswith("CALL FAILED"):
        return "not_scored", []
    try:
        data = json.loads(raw)
        assert isinstance(data, list)
    except (json.JSONDecodeError, AssertionError):
        return "not_scored", []
    dicts = [x for x in data if isinstance(x, dict)]
    if len(dicts) != len(data):
        return ("parse_partial" if dicts else "not_scored"), dicts
    return "ok", dicts


def census_trace(run_dir):
    """Score one recorded run dir in both modes and extract its
    failure instances. Returns (label, failures, stats) where
    failures maps mode -> {key: instance-dict}. The label is
    the run-dir path AS GIVEN: runs/variant-a and
    runs/rep2/variant-a are different traces and must never
    collapse into one identity (a basename label did exactly
    that in the first authorship pass, 26 Dec 2026 — it
    undercounted recurrence, the conservative direction, but
    wrong)."""
    run_dir = Path(run_dir)
    label = str(run_dir)
    legacy = board_score.score_run(run_dir, legacy=True)
    gate = board_score.score_run(run_dir, legacy=False)
    failures = {m: {} for m in ALL_MODES}
    stats = {"tasks_scored": 0, "tasks_not_scored": [],
             "filings": legacy["total_filings"]}
    manifest = json.loads((BOARD / "manifest.json").read_text())
    gt_by_id = {m["id"]: m for m in manifest}
    for task, res in legacy["tasks"].items():
        if res["status"] == "not_scored":
            stats["tasks_not_scored"].append(task)
            continue
        if res["status"] not in ("ok", "parse_partial"):
            continue
        stats["tasks_scored"] += 1
        for pf in res["per_finding"]:
            entry = gt_by_id[pf["id"]]
            if pf["credit"] == 0.0:
                failures["missed"][pf["id"]] = {
                    "finding_id": pf["id"], "task": task,
                    "manifest": entry}
            elif pf["credit"] == 0.5:
                failures["wrong-class"][pf["id"]] = {
                    "finding_id": pf["id"], "task": task,
                    "manifest": entry}
        # False positives: filings in the legacy set (all dict
        # filings — legacy excludes nothing) matching no GT.
        _status, filings = load_filings(run_dir / "raw" / f"{task}.txt")
        gt = board_score.GT.get(task, [])
        for f in filings:
            if not any(board_score.matches(f, g) for g in gt):
                key = (task, _norm(f.get("defect")))
                failures["false-positive"].setdefault(key, {
                    "task": task, "defect_key": key[1],
                    "example_filing": {k: f.get(k) for k in
                                       ("defect", "class", "file",
                                        "detail")}})
    for u in gate["unanchored_filings"]:
        reasons = u.get("reasons", [])
        if PHANTOM_REASON in reasons:
            reason_class = "phantom"
        elif DEGENERATE_REASON in reasons:
            reason_class = "degenerate"
        else:
            reason_class = "presence"
        key = (u["task"], _norm(u.get("defect")), reason_class)
        failures["evidence-excluded"].setdefault(key, {
            "task": u["task"], "defect_key": key[1],
            "reason_class": reason_class, "reasons": reasons,
            "class": u.get("class"), "file": u.get("file")})
    return label, failures, stats


def aggregate(run_dirs, min_traces):
    """Census every trace and keep the failure instances that
    recur in at least min_traces distinct run dirs."""
    recurring = {m: {} for m in ALL_MODES}
    census_counts = {m: 0 for m in ALL_MODES}
    per_trace = []
    for run_dir in run_dirs:
        label, failures, stats = census_trace(run_dir)
        per_trace.append({"trace": label, **stats,
                          "failures": {m: len(failures[m])
                                       for m in ALL_MODES}})
        for mode in ALL_MODES:
            census_counts[mode] += len(failures[mode])
            for key, inst in failures[mode].items():
                slot = recurring[mode].setdefault(
                    key, {**inst, "traces": []})
                slot["traces"].append(label)
    kept = {m: {k: v for k, v in recurring[m].items()
                 if len(set(v["traces"])) >= min_traces}
            for m in ALL_MODES}
    return kept, census_counts, per_trace


def _copy_fixture(src_task, dst_dir, candidate_id):
    src = BOARD / src_task
    dst_dir.mkdir(parents=True, exist_ok=True)
    for doc in ("spec.md", "standards.md"):
        if (src / doc).is_file():
            shutil.copy2(src / doc, dst_dir / doc)
    for tree in ("base", "changed"):
        if (src / tree).is_dir():
            shutil.copytree(src / tree, dst_dir / tree)
    diff = src / f"{src_task}.diff"
    if diff.is_file():
        shutil.copy2(diff, dst_dir / f"{candidate_id}.diff")
    return src


def write_candidate(out_dir, candidate_id, mode, inst, min_traces):
    """Clone-and-focus: write one candidate task dir in board
    layout plus provenance.json. Returns the index entry."""
    task = inst["task"]
    src = BOARD / task
    dst = out_dir / candidate_id
    _copy_fixture(task, dst, candidate_id)
    narrowed = mode in ("missed", "wrong-class", "evidence-excluded")
    if narrowed:
        m = inst["manifest"]
        (dst / "expected.md").write_text(
            f"# Expected findings — {candidate_id}\n\n"
            f"- [{m['class']}] {m['defect']} (file: {m['file']})\n")
        focus = (f"planted finding `{inst['finding_id']}` "
                 f"({m['class']}: {m['defect']})")
    else:
        shutil.copy2(src / "expected.md", dst / "expected.md")
        focus = (f"the recurring false-positive filing "
                 f"\"{inst['defect_key']}\" — the candidate keeps "
                 f"the source task's full expected set, so the "
                 f"filing is fined again if it recurs while the "
                 f"real findings still land")
    blurb = {
        "missed": "reviewers repeatedly failed to file this "
                  "planted finding at all",
        "wrong-class": "reviewers repeatedly filed this planted "
                       "finding under the wrong class (identity "
                       "matched, class wrong — the class-rule "
                       "failure shape)",
        "false-positive": "reviewers repeatedly invented this "
                          "filing against this fixture",
        "evidence-excluded": "reviewers repeatedly filed this "
                             "finding with evidence the gate "
                             "could not anchor, so it was excluded "
                             "before matching",
    }[mode]
    (dst / "TASK.md").write_text(
        f"# {candidate_id}\n\n"
        f"Trace-derived candidate (trace_eval.py, 26 Dec 2026): "
        f"a focused re-test of a recorded failure — {blurb}. "
        f"Source task: {task}; focus: {focus}. Recurrence: "
        f"{len(set(inst['traces']))} distinct traces "
        f"({', '.join(sorted(set(inst['traces'])))}), at the "
        f"--min-traces {min_traces} bar. "
        f"{'The expected set is NARROWED to the failed finding; scores on this candidate are not comparable to scores on the source task.' if narrowed else ''}\n\n"
        f"Fixed point = the `base/` tree. The change under review "
        f"is `base/` -> `changed/`. Review the diff along the "
        f"axis of the source task's brief per the skill under "
        f"test.\n")
    provenance = {"candidate": candidate_id, "mode": mode,
                  "source_task": task,
                  "traces": sorted(set(inst["traces"])),
                  "trace_count": len(set(inst["traces"])),
                  "min_traces": min_traces,
                  "rule": "recurrence >= min_traces distinct "
                          "recorded run dirs"}
    if narrowed:
        provenance["source_finding"] = inst["finding_id"]
        provenance["manifest_entry"] = inst["manifest"]
    if mode == "false-positive":
        provenance["filing_key"] = inst["defect_key"]
        provenance["example_filing"] = inst["example_filing"]
    if mode == "evidence-excluded":
        provenance["reason_class"] = inst["reason_class"]
        provenance["reasons"] = inst["reasons"]
    (dst / "provenance.json").write_text(
        json.dumps(provenance, indent=2))
    return {**provenance, "narrowed": narrowed}


def author(run_dirs, out_dir, min_traces=2, modes=ALL_MODES):
    kept, census_counts, per_trace = aggregate(run_dirs, min_traces)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    index = []
    counters = {}
    manifest = json.loads((BOARD / "manifest.json").read_text())
    gt_by_id = {m["id"]: m for m in manifest}
    for mode in modes:
        for key in sorted(kept[mode], key=str):
            inst = kept[mode][key]
            if mode == "evidence-excluded" and "manifest" not in inst:
                # An excluded filing authors a narrowed re-test
                # only if it was aimed at a real planted finding;
                # match it against the task's GT the way
                # board_score does.
                gt = board_score.GT.get(inst["task"], [])
                filing = {"defect": inst["defect_key"],
                          "class": inst.get("class"),
                          "file": inst.get("file"), "detail": ""}
                hit = next((g for g in gt
                            if board_score.matches(filing, g)), None)
                if hit is None:
                    continue
                inst = {**inst, "finding_id": hit["id"],
                        "manifest": hit}
            counters[mode] = counters.get(mode, 0) + 1
            cid = f"trace-{mode}-{inst['task']}-{counters[mode]:02d}"
            index.append(write_candidate(out_dir, cid, mode, inst,
                                         min_traces))
    summary = {"tool": "trace_eval.py (26 Dec 2026)",
               "traces": [str(d) for d in run_dirs],
               "min_traces": min_traces,
               "per_trace": per_trace,
               "census_instances": census_counts,
               "candidates_authored": len(index),
               "candidates": index,
               "note": "Candidates are proposals (framework "
                       "principle 8): nothing here writes to "
                       "board/ or any recorded run. Adoption "
                       "into the board is a human decision."}
    (out_dir / "candidates.json").write_text(
        json.dumps(summary, indent=2))
    lines = ["# Trace-derived candidate eval tasks",
             "",
             f"Authored by trace_eval.py from "
             f"{len(run_dirs)} recorded traces at the "
             f"--min-traces {min_traces} recurrence bar. "
             f"Candidates are proposals; adoption into the "
             f"board is a human decision (principle 8).",
             "",
             "## Census (failure instances per trace, all modes)",
             ""]
    for pt in per_trace:
        lines.append(
            f"- {pt['trace']}: {pt['tasks_scored']} tasks scored, "
            f"{pt['filings']} filings; failures "
            + ", ".join(f"{m}={pt['failures'][m]}" for m in ALL_MODES)
            + (f"; not-scored tasks: {', '.join(pt['tasks_not_scored'])}"
               if pt["tasks_not_scored"] else ""))
    lines += ["", "## Candidates", ""]
    for c in index:
        lines.append(
            f"- `{c['candidate']}` — {c['mode']} on "
            f"{c['source_task']} "
            f"({c['trace_count']} traces: "
            f"{', '.join(c['traces'])})")
    if not index:
        lines.append("- none at this recurrence bar")
    (out_dir / "CANDIDATES.md").write_text("\n".join(lines) + "\n")
    return summary


def main():
    args = sys.argv[1:]
    min_traces = 2
    out_dir = DEFAULT_OUT
    modes = ALL_MODES
    replace = False
    positional = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--min-traces":
            min_traces = int(args[i + 1]); i += 2
        elif a == "--out":
            out_dir = Path(args[i + 1]); i += 2
        elif a == "--modes":
            modes = tuple(args[i + 1].split(",")); i += 2
        elif a == "--replace":
            replace = True; i += 1
        else:
            positional.append(a); i += 1
    if not positional:
        print("usage: trace_eval.py <run-dir> [<run-dir> ...] "
              "[--min-traces 2] [--out DIR] [--modes a,b] "
              "[--replace]", file=sys.stderr)
        return 2
    bad_modes = [m for m in modes if m not in ALL_MODES]
    if bad_modes:
        print(f"ERROR: unknown modes {bad_modes}; "
              f"modes are {list(ALL_MODES)}", file=sys.stderr)
        return 2
    for d in positional:
        if not Path(d).is_dir():
            print(f"ERROR: run dir {d} is not a directory — "
                  f"setup failure, not a census.", file=sys.stderr)
            return 3
    if out_dir.exists() and any(out_dir.iterdir()) and not replace:
        print(f"ERROR: {out_dir} already holds files; pass "
              f"--replace to overwrite a previous authorship "
              f"output (recorded runs and board/ are never "
              f"touched either way).", file=sys.stderr)
        return 3
    if replace and out_dir.exists():
        shutil.rmtree(out_dir)
    summary = author(positional, out_dir, min_traces, modes)
    print(json.dumps({k: summary[k] for k in
                      ("traces", "min_traces", "census_instances",
                       "candidates_authored")}, indent=2))
    print(f"wrote {out_dir}/candidates.json, CANDIDATES.md and "
          f"{summary['candidates_authored']} candidate task dirs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
