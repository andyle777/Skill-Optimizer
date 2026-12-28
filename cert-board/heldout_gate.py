#!/usr/bin/env python3
"""Sealed held-out regression gate for the certification board
(26 Dec 2026, Andy's order; NVIDIA Dev Engine upgrade of Skill
Optimizer — patterns: Trace -> Eval Loop's held-out discipline
and the Data Flywheel's rule that curated eval data is versioned
and tamper-evident).

The gap this closes: until now the board's paired A/B analysis
measured brief changes on the same tasks the briefs were tuned
against, and the protocol's per-task no-regression clause was
enforced by a human reading diffs. This module seals a fixed,
stratified subset of the board as HELD-OUT — chosen
deterministically, fingerprinted at seal time — and gates any
proposed change on it: a candidate run must not regress the
held-out subset against a baseline run, or the change is
rejected automatically, with the rejection written in the
rejected-edit buffer's shape.

Sealing:
- Selection: for each board slice (task-id prefix, the board's
  own convention), tasks are ordered by sha256(seed + task id)
  and the first ceil(fraction) are held out. Deterministic for
  a given seed; every slice is represented; the selection rule
  is stated in the manifest, not hidden.
- Fingerprint: per held-out task, sha256 over the canonical
  list of (relative path, sha256(bytes)) for every file in the
  task dir, plus the task's manifest entries. The manifest's
  own seal is sha256 over its canonical content. Any later
  edit to a held-out fixture, expected set or manifest entry
  breaks the seal and the gate REFUSES to run — a gate that
  cannot detect its own ground moving is decoration.
- Margins are pre-declared in the manifest, before any run is
  scored: mean_margin (candidate held-out mean must be at
  least baseline mean - margin; default 0.0 — no mean
  regression tolerated) and task_floor (no single held-out
  task may drop more than this; default 0.5 score points,
  mirroring test-protocol.md's per-task no-regression clause
  at the +/-0.5-credit noise term).

Verdict (run subcommand): baseline and candidate run dirs are
scored with the CURRENT board_score.py in both modes (scores
are (gate, legacy) pairs per the protocol; the verdict keys on
gate mode, legacy is reported). A task pairs when both runs
score it non-null. ADOPT iff paired count >= min_paired AND
mean gate diff >= -mean_margin AND every paired task's gate
diff >= -task_floor. Every verdict states its N-limit on its
face: the held-out subset is a regression guard, not a
certification — with N held-out tasks a verdict can turn on
one or two findings, and the report says so.

Wiring: analyze.py, when a seal exists at the default path,
evaluates the gate for its paired arms (baseline = variant-b,
candidate = variant-a) and attaches the verdict to
analysis.json under "heldout_gate". A broken seal attaches a
REFUSED verdict; the analysis itself is never blocked.

Intake discipline is P-23's throughout: is_file() before any
read, JSON failures are clean errors, never tracebacks.

Usage:
  python3 heldout_gate.py seal [--seed S] [--fraction F]
                               [--manifest PATH]
  python3 heldout_gate.py verify [--manifest PATH]
  python3 heldout_gate.py run --baseline DIR --candidate DIR
                              [--manifest PATH] [--out PATH]
Exit codes: 0 adopt/verify-ok/sealed; 1 reject or seal broken;
2 usage; 3 setup failure (missing seal, unscored runs).
"""
import hashlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import board_score  # noqa: E402

HERE = Path(__file__).resolve().parent
BOARD = HERE / "board"
DEFAULT_MANIFEST = HERE / "heldout-manifest.json"
DEFAULT_SEED = "skill-optimizer-heldout-2026-12-26"
DEFAULT_FRACTION = 1 / 3
DEFAULT_MARGINS = {"mean_margin": 0.0, "task_floor": 0.5,
                   "min_paired": 4}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True,
                      separators=(",", ":")).encode()


def task_fingerprint(task):
    """sha256 over every file in the task dir plus the task's
    manifest entries — fixture, spec, expected and ground truth
    all move the fingerprint."""
    tdir = BOARD / task
    files = []
    for p in sorted(tdir.rglob("*")):
        if p.is_file():
            files.append([str(p.relative_to(tdir)),
                          _sha(p.read_bytes())])
    entries = [m for m in board_score.MANIFEST
               if m["task"] == task]
    return _sha(_canonical({"files": files, "manifest": entries}))


def select_heldout(seed=DEFAULT_SEED, fraction=DEFAULT_FRACTION):
    """Deterministic stratified selection: per slice, order by
    sha256(seed:task) and take ceil(fraction) of the slice."""
    slices = {}
    for task in board_score.TASKS:
        slices.setdefault("-".join(task.split("-")[:2]),
                          []).append(task)
    chosen = []
    for slice_name in sorted(slices):
        tasks = sorted(
            slices[slice_name],
            key=lambda t: _sha(f"{seed}:{t}".encode()))
        n = max(1, math.ceil(fraction * len(tasks)))
        chosen.extend(tasks[:n])
    return sorted(chosen)


def seal(seed=DEFAULT_SEED, fraction=DEFAULT_FRACTION,
         manifest_path=DEFAULT_MANIFEST):
    tasks = select_heldout(seed, fraction)
    body = {
        "tool": "heldout_gate.py (26 Dec 2026)",
        "seed": seed, "fraction": fraction,
        "rule": "per board slice, tasks ordered by "
                "sha256(seed:task); first ceil(fraction) held "
                "out; deterministic for a given seed",
        "margins": dict(DEFAULT_MARGINS),
        "tasks": {t: task_fingerprint(t) for t in tasks},
        "board_manifest_sha256": _sha(
            (BOARD / "manifest.json").read_bytes()),
    }
    body["seal"] = _sha(_canonical(body))
    manifest_path = Path(manifest_path)
    manifest_path.write_text(json.dumps(body, indent=2))
    return body


def _valid_digest(value):
    return (isinstance(value, str) and len(value) == 64
            and all(c in "0123456789abcdef" for c in value))


def load_manifest(manifest_path=DEFAULT_MANIFEST):
    manifest_path = Path(manifest_path)
    if not manifest_path.is_file():
        return None, (f"no seal at {manifest_path} — run "
                      f"`heldout_gate.py seal` first")
    try:
        body = json.loads(manifest_path.read_text(
            encoding="utf-8", errors="replace"))
    except (OSError, json.JSONDecodeError) as exc:
        return None, (f"seal at {manifest_path} is unreadable or "
                      f"malformed JSON ({exc}) — gate refuses")
    if not isinstance(body, dict):
        return None, f"seal at {manifest_path} is not an object — gate refuses"
    tasks = body.get("tasks")
    if (not _valid_digest(body.get("seal"))
            or not _valid_digest(body.get("board_manifest_sha256"))
            or not isinstance(tasks, dict) or not tasks
            or any(task not in board_score.TASKS or not _valid_digest(fp)
                   for task, fp in tasks.items())):
        return None, (f"seal at {manifest_path} has invalid fingerprints "
                      f"or unknown tasks — gate refuses")
    margins = body.get("margins")
    if not isinstance(margins, dict):
        return None, f"seal at {manifest_path} lacks margins — gate refuses"
    for key in ("mean_margin", "task_floor"):
        value = margins.get(key)
        if (type(value) not in (int, float) or value < 0
                or (type(value) is float and not math.isfinite(value))):
            return None, f"seal at {manifest_path} has invalid {key} — gate refuses"
    minimum = margins.get("min_paired")
    if type(minimum) is not int or minimum < 1:
        return None, f"seal at {manifest_path} has invalid min_paired — gate refuses"
    return body, None


def verify(manifest_path=DEFAULT_MANIFEST):
    """Recompute the seal and every per-task fingerprint.
    Returns (ok, detail-dict)."""
    body, err = load_manifest(manifest_path)
    if err:
        return False, {"error": err}
    return _verify_manifest(body)


def _verify_manifest(body):
    """Verify the already parsed, validated manifest snapshot."""
    claimed = body["seal"]
    recomputed_body = {k: v for k, v in body.items() if k != "seal"}
    seal_ok = _sha(_canonical(recomputed_body)) == claimed
    broken = [t for t, fp in body["tasks"].items()
              if task_fingerprint(t) != fp]
    manifest_ok = _sha((BOARD / "manifest.json").read_bytes()) \
        == body["board_manifest_sha256"]
    ok = seal_ok and not broken and manifest_ok
    return ok, {"seal_ok": seal_ok, "manifest_ok": manifest_ok,
                "broken_tasks": broken,
                "heldout_tasks": len(body["tasks"])}


def evaluate(baseline_dir, candidate_dir,
             manifest_path=DEFAULT_MANIFEST):
    """The gate itself: verify the seal, score both runs with
    the current board_score in both modes, pair the held-out
    tasks, apply the pre-declared margins. Returns the verdict
    dict (never raises for data-shaped problems; setup failures
    come back as verdict REFUSED/ERROR with the reason named)."""
    body, err = load_manifest(manifest_path)
    if err:
        ok, detail = False, {"error": err}
    else:
        ok, detail = _verify_manifest(body)
    if not ok:
        return {"verdict": "REFUSED", "reason":
                "held-out seal does not verify — the gate does "
                "not run on ground it cannot fingerprint",
                "verify": detail}
    margins = body["margins"]
    heldout = sorted(body["tasks"])
    findings_in_heldout = sum(
        1 for m in board_score.MANIFEST if m["task"] in heldout)
    scored = {}
    for name, run_dir in (("baseline", baseline_dir),
                          ("candidate", candidate_dir)):
        run_dir = Path(run_dir)
        if not run_dir.is_dir():
            return {"verdict": "ERROR",
                    "reason": f"{name} run dir {run_dir} is not "
                              f"a directory"}
        scored[name] = {mode: board_score.score_run(run_dir,
                                                    legacy=legacy)
                        for mode, legacy in (("gate", False),
                                             ("legacy", True))}
    paired, dropped = [], []
    for task in heldout:
        b = scored["baseline"]["gate"]["tasks"].get(task, {})
        c = scored["candidate"]["gate"]["tasks"].get(task, {})
        if b.get("score") is not None and c.get("score") is not None:
            paired.append({
                "task": task,
                "baseline_gate": b["score"],
                "candidate_gate": c["score"],
                "diff_gate": round(c["score"] - b["score"], 4),
                "baseline_legacy":
                    scored["baseline"]["legacy"]["tasks"][task]["score"],
                "candidate_legacy":
                    scored["candidate"]["legacy"]["tasks"][task]["score"],
            })
        else:
            dropped.append({"task": task,
                            "baseline_status": b.get("status"),
                            "candidate_status": c.get("status")})
    n_limit = (f"N-limit: {len(paired)} paired held-out tasks, "
               f"{findings_in_heldout} planted findings in the "
               f"full held-out subset of {len(heldout)} tasks; "
               f"a verdict can turn on one or two findings — "
               f"this gate is a regression guard, not a "
               f"certification")
    if len(paired) < margins["min_paired"]:
        return {"verdict": "REFUSED", "reason":
                f"only {len(paired)} paired held-out tasks, "
                f"below the pre-declared minimum "
                f"{margins['min_paired']}",
                "paired": paired, "dropped": dropped,
                "n_limit": n_limit, "margins": margins}
    mean_diff = round(sum(p["diff_gate"] for p in paired)
                      / len(paired), 4)
    worst = min(paired, key=lambda p: p["diff_gate"])
    reasons = []
    if mean_diff < -margins["mean_margin"]:
        reasons.append(
            f"held-out mean regressed {mean_diff} (gate mode), "
            f"beyond the pre-declared margin "
            f"{margins['mean_margin']}")
    floor_breaks = [p for p in paired
                    if p["diff_gate"] < -margins["task_floor"]]
    for p in floor_breaks:
        reasons.append(
            f"task {p['task']} dropped {p['diff_gate']} (gate "
            f"mode), past the per-task floor "
            f"{margins['task_floor']} (test-protocol.md "
            f"no-regression clause)")
    verdict = "REJECT" if reasons else "ADOPT"
    out = {"verdict": verdict, "reasons": reasons,
           "mean_diff_gate": mean_diff,
           "mean_diff_legacy": round(
               sum(p["candidate_legacy"] - p["baseline_legacy"]
                   for p in paired) / len(paired), 4),
           "worst_task": worst, "paired": paired,
           "dropped": dropped, "margins": margins,
           "n_limit": n_limit,
           "baseline_run": str(baseline_dir),
           "candidate_run": str(candidate_dir)}
    if verdict == "REJECT":
        out["buffer_entry"] = (
            f"- **Held-out gate rejection (auto, heldout_gate.py)"
            f"** — candidate {candidate_dir} vs baseline "
            f"{baseline_dir}: " + "; ".join(reasons) + ". "
            + n_limit + ". Gate report is the evidence; the "
            "change is not adopted.")
    return out


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
        return 2
    cmd, rest = args[0], args[1:]
    manifest_path = DEFAULT_MANIFEST
    opts = {}
    i = 0
    while i < len(rest):
        a = rest[i]
        if a in ("--manifest", "--seed", "--fraction",
                 "--baseline", "--candidate", "--out"):
            opts[a[2:]] = rest[i + 1]; i += 2
        else:
            print(f"ERROR: unknown argument {a}", file=sys.stderr)
            return 2
    if "manifest" in opts:
        manifest_path = Path(opts["manifest"])
    if cmd == "seal":
        body = seal(opts.get("seed", DEFAULT_SEED),
                    float(opts.get("fraction", DEFAULT_FRACTION)),
                    manifest_path)
        print(f"sealed {len(body['tasks'])} held-out tasks -> "
              f"{manifest_path}")
        print(f"seal: {body['seal']}")
        print(f"margins (pre-declared): {body['margins']}")
        return 0
    if cmd == "verify":
        ok, detail = verify(manifest_path)
        print(json.dumps(detail, indent=2))
        print("SEAL OK" if ok else "SEAL BROKEN")
        return 0 if ok else 1
    if cmd == "run":
        if "baseline" not in opts or "candidate" not in opts:
            print("ERROR: run needs --baseline and --candidate",
                  file=sys.stderr)
            return 2
        result = evaluate(opts["baseline"], opts["candidate"],
                          manifest_path)
        out_path = Path(opts.get(
            "out", HERE / "heldout-gate-report.json"))
        out_path.write_text(json.dumps(result, indent=2))
        print(json.dumps({k: result.get(k) for k in
                          ("verdict", "reasons", "mean_diff_gate",
                           "mean_diff_legacy", "n_limit")},
                         indent=2))
        print(f"gate report -> {out_path}")
        if result["verdict"] == "ADOPT":
            return 0
        return 1 if result["verdict"] == "REJECT" else 3
    print(f"ERROR: unknown subcommand {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
