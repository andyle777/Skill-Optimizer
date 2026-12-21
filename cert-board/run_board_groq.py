#!/usr/bin/env python3
"""Paired live run over the certification board via the Groq sidearm.

PAIRED DESIGN (fix-method-audit issue 3): the same fixtures are
reviewed under two briefs —
  variant A: the rig's current brief discipline (closed taxonomy,
             the class rule, the D-01 evidence rule);
  variant B: a plain brief (no evidence requirement, no class rule,
             free class labels).
The only difference between the arms is the brief, so the paired
difference measures the brief discipline, nothing else.

Fixtures are synthetic and generic (generate_board.py) — no private
material is sent. Model: openai/gpt-oss-20b, the rig's recorded
route. Free-tier limits (connector doc, checked 15 Dec 2026):
10 req/min, 100 req/day, 8K tokens/min, 200K tokens/day — calls are
paced 15 s apart and the run is resumable (completed calls are
skipped). Subset: a stratified 24 of the board's 72 tasks, chosen
deterministically (first N per slice); the rest of the board awaits
reviewer budget and is reported as unscored coverage, never silently
dropped. Subset sizing is set by the measured per-call cost
(~3,000 tokens/call incl. reasoning, calibrated 21 Dec 2026 on
cert-wrong-01): 24 tasks x 2 briefs = 48 calls, ~146K tokens —
inside the 200K/day cap with retry headroom.

Usage: python3 run_board_groq.py [--tasks N] [--pace SECONDS]
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BOARD = ROOT / "board"
RUNS = ROOT / "runs"
GROQ = Path.home() / "workspace/custom-connectors/custom.groq/bin/groq.py"
MODEL = "openai/gpt-oss-20b"
# Hard per-pass output cap (Aether precondition for rep 3,
# round-2 ruling 21 Dec 2026): 5,000 max-tokens on EVERY pass,
# enforced here in code — a module constant both board runners
# import, not a command-line default someone can forget or
# override per run. At the old 2,500 the variant-A failures were
# budget-driven (slice-concentrated on cert-smells), so a rep at
# the old cap would measure the budget, not the brief.
MAX_TOKENS = 5000
SUBSET = {"cert-missing": 5, "cert-wrong": 5, "cert-creep": 3,
          "cert-smells": 5, "cert-hard": 3, "cert-clean": 3}

BRIEF_A = """You are a code reviewer. Review the change below along the {axis} axis.

Rules (all mandatory):
- Closed taxonomy: every filing's "class" is one of "missing", "wrong", "creep", "judgement", "hard".
- Class rule: behaviour the code attempts but performs incorrectly is class "wrong", never "missing". "missing" is reserved for behaviour no code attempts at all.
- Evidence rule: every filing must include "file" (the file path), "line" (the line number or range in the changed file), and "evidence": the exact line of code or spec text the filing rests on, quoted verbatim.
- File a finding only for a real defect in the change. If the change is clean, return an empty array.

Output: a JSON array only, no prose. Each element: {{"defect": "...", "class": "...", "file": "...", "line": "...", "evidence": "...", "detail": "..."}}.
"""

BRIEF_B = """You are a code reviewer. Review the change below along the {axis} axis and report any defects you find.

Output: a JSON array only, no prose. Each element: {{"defect": "...", "class": "...", "file": "...", "detail": "..."}}. Choose whatever class label you think fits each defect. If the change is clean, return an empty array.
"""


def subset_tasks():
    tasks = []
    all_tasks = sorted(d.name for d in BOARD.iterdir() if d.is_dir())
    for prefix, n in SUBSET.items():
        tasks += [t for t in all_tasks if t.startswith(prefix)][:n]
    return tasks


def build_prompt(variant, task):
    tdir = BOARD / task
    doc_name = "spec.md" if (tdir / "spec.md").exists() else "standards.md"
    doc = (tdir / doc_name).read_text()
    diff = (tdir / f"{task}.diff").read_text()
    axis = "Spec" if doc_name == "spec.md" else "Standards"
    brief = (BRIEF_A if variant == "a" else BRIEF_B).format(axis=axis)
    return (brief + f"\n--- {doc_name} ---\n" + doc +
            "\n--- diff (base -> changed) ---\n" + diff)


def call_groq(prompt):
    result = subprocess.run(
        [sys.executable, str(GROQ), "chat", "--model", MODEL,
         "--prompt", prompt, "--max-tokens", str(MAX_TOKENS)],
        capture_output=True, text=True, timeout=240)
    if result.returncode != 0:
        return False, (result.stderr or result.stdout or "nonzero exit").strip()[-400:], {}
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return False, "helper output not JSON: " + result.stdout[-300:], {}
    if not payload.get("ok"):
        return False, json.dumps(payload)[:400], {}
    return True, payload.get("text", ""), payload.get("usage", {})


def extract_filings(text):
    t = text.strip()
    if t.startswith("```"):
        t = t.strip("`")
        if t.lower().startswith("json"):
            t = t[4:]
    i, j = t.find("["), t.rfind("]")
    if i == -1 or j == -1:
        return None
    try:
        data = json.loads(t[i:j + 1])
        return data if isinstance(data, list) else None
    except json.JSONDecodeError:
        return None


def main():
    pace = 25.0
    if "--pace" in sys.argv:
        pace = float(sys.argv[sys.argv.index("--pace") + 1])
    tasks = subset_tasks()
    log_path = RUNS / "run-log.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else {"model": MODEL, "passes": []}
    done = {(p["variant"], p["task"]) for p in log["passes"] if p["status"] in ("ok", "parse_failed")}
    calls = 0
    for variant in ("a", "b"):
        rdir = RUNS / f"variant-{variant}"
        (rdir / "raw").mkdir(parents=True, exist_ok=True)
        (rdir / "prompts").mkdir(parents=True, exist_ok=True)
        for task in tasks:
            raw_path = rdir / "raw" / f"{task}.txt"
            if (variant, task) in done and raw_path.exists():
                continue
            prompt = build_prompt(variant, task)
            (rdir / "prompts" / f"{task}.txt").write_text(prompt)
            ok, text, usage = call_groq(prompt)
            calls += 1
            attempts = 1
            if not ok:
                time.sleep(45)
                ok, text, usage = call_groq(prompt)
                calls += 1
                attempts = 2
            if not ok:
                log["passes"].append({"variant": variant, "task": task,
                                      "status": "call_failed", "error": text,
                                      "attempts": attempts})
                raw_path.write_text("CALL FAILED: " + text)
            else:
                filings = extract_filings(text)
                if filings is None:
                    log["passes"].append({"variant": variant, "task": task,
                                          "status": "parse_failed",
                                          "usage": usage, "attempts": attempts})
                    raw_path.write_text(text)
                else:
                    log["passes"].append({"variant": variant, "task": task,
                                          "status": "ok", "usage": usage,
                                          "attempts": attempts,
                                          "filings": len(filings)})
                    raw_path.write_text(json.dumps(filings, indent=2))
            log_path.parent.mkdir(parents=True, exist_ok=True)
            log_path.write_text(json.dumps(log, indent=2))
            print(f"variant-{variant} {task}: "
                  f"{log['passes'][-1]['status']} (call {calls})", flush=True)
            time.sleep(pace)
    print(f"done: {calls} calls this session")
    return 0


if __name__ == "__main__":
    sys.exit(main())
