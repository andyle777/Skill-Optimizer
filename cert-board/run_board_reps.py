#!/usr/bin/env python3
"""Repeat-rep runner for the certification board (fix pass,
21 Dec 2026; buffer item P-02 — Wang: reps before items).

Runs one additional rep of the paired Groq run over the SAME 24
subset tasks and the SAME briefs as rep 1 (run_board_groq.py),
writing to runs/rep<N>/variant-{a,b}/ so rep 1's record is never
touched. Identical instrument to rep 1: model openai/gpt-oss-20b,
same prompt builder; the per-pass cap is the hard MAX_TOKENS
constant imported from run_board_groq (5,000 since Aether's
round-2 precondition, 21 Dec 2026 — reps 1–2 ran at 2,500).
Passes are ordered
task-major (A then B per task) so a daily-cap cut loses whole
pairs from the tail instead of one arm. Resumable (completed
passes are skipped). STOPS at the first rate-limit error and
reports the blocked remainder — the daily cap is a stop sign,
not a retry loop.

Fixtures are the board's synthetic, generic fixtures — no private
material is sent (the Groq fence holds).

Usage: python3 run_board_reps.py --rep 2 [--pace SECONDS]
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from run_board_groq import build_prompt, extract_filings, GROQ, MODEL, MAX_TOKENS, subset_tasks  # noqa: E402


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


def is_rate_limit(err):
    e = err.lower()
    return "429" in e or "rate_limit" in e or "rate limit" in e


def main():
    if "--rep" not in sys.argv:
        print("usage: run_board_reps.py --rep N [--pace SECONDS]",
              file=sys.stderr)
        return 2
    rep = sys.argv[sys.argv.index("--rep") + 1]
    pace = 25.0
    if "--pace" in sys.argv:
        pace = float(sys.argv[sys.argv.index("--pace") + 1])
    rep_dir = ROOT / "runs" / f"rep{rep}"
    rep_dir.mkdir(parents=True, exist_ok=True)
    log_path = rep_dir / "run-log.json"
    log = json.loads(log_path.read_text()) if log_path.exists() \
        else {"model": MODEL, "rep": int(rep), "passes": []}
    done = {(p["variant"], p["task"]) for p in log["passes"]
            if p["status"] in ("ok", "parse_failed")}
    tasks = subset_tasks()
    order = [(variant, task) for task in tasks for variant in ("a", "b")]
    calls = 0
    blocked = []
    for idx, (variant, task) in enumerate(order):
        rdir = rep_dir / f"variant-{variant}"
        (rdir / "raw").mkdir(parents=True, exist_ok=True)
        (rdir / "prompts").mkdir(parents=True, exist_ok=True)
        raw_path = rdir / "raw" / f"{task}.txt"
        if (variant, task) in done and raw_path.exists():
            continue
        prompt = build_prompt(variant, task)
        (rdir / "prompts" / f"{task}.txt").write_text(prompt)
        ok, text, usage = call_groq(prompt)
        calls += 1
        attempts = 1
        if not ok and is_rate_limit(text):
            blocked = order[idx:]
            log["passes"].append({"variant": variant, "task": task,
                                  "status": "rate_limited", "error": text,
                                  "attempts": attempts})
            log_path.write_text(json.dumps(log, indent=2))
            print(f"RATE LIMITED at variant-{variant} {task}; stopping. "
                  f"{len(blocked)} passes blocked.", flush=True)
            break
        if not ok:
            time.sleep(45)
            ok, text, usage = call_groq(prompt)
            calls += 1
            attempts = 2
            if not ok and is_rate_limit(text):
                blocked = order[idx:]
                log["passes"].append({"variant": variant, "task": task,
                                      "status": "rate_limited", "error": text,
                                      "attempts": attempts})
                log_path.write_text(json.dumps(log, indent=2))
                print(f"RATE LIMITED at variant-{variant} {task} on retry; "
                      f"stopping. {len(blocked)} passes blocked.", flush=True)
                break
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
        log_path.write_text(json.dumps(log, indent=2))
        print(f"rep{rep} variant-{variant} {task}: "
              f"{log['passes'][-1]['status']} (call {calls})", flush=True)
        time.sleep(pace)
    print(f"rep{rep} done: {calls} calls this session; "
          f"blocked: {len(blocked)}")
    return 4 if blocked else 0


if __name__ == "__main__":
    sys.exit(main())
