#!/usr/bin/env python3
"""Recovery re-runs for the 3 parse-failed passes of the 21 Dec 2026
certification-board run (fix pass, 21 Dec 2026, Andy's order).

Failed in the original run (runs/run-log.json):
- variant A, cert-smells-02 — empty reply (reasoning consumed the
  2,500-token budget before any visible text);
- variant A, cert-smells-04 — empty reply, same shape;
- variant B, cert-smells-02 — non-JSON text.

Recovery changes exactly one thing: --max-tokens raised 2500 -> 5000
so a reasoning-heavy pass can finish. Same model, same briefs, same
fixtures (synthetic, public — the Groq fence holds). The failed raw
files are backed up to runs/recovery-backup/ before any overwrite;
every attempt is appended to runs/run-log.json with "recovery": true.
Stops at the first rate-limit error and reports what remains blocked
rather than retrying through a daily cap.

Usage: python3 recover_parse_failures.py [--pace SECONDS]
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "runs"
sys.path.insert(0, str(ROOT))
from run_board_groq import build_prompt, extract_filings, GROQ, MODEL  # noqa: E402

TARGETS = [("a", "cert-smells-02"), ("a", "cert-smells-04"),
           ("b", "cert-smells-02")]
MAX_TOKENS = 5000


def call_groq(prompt):
    result = subprocess.run(
        [sys.executable, str(GROQ), "chat", "--model", MODEL,
         "--prompt", prompt, "--max-tokens", str(MAX_TOKENS)],
        capture_output=True, text=True, timeout=300)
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
    pace = 25.0
    if "--pace" in sys.argv:
        pace = float(sys.argv[sys.argv.index("--pace") + 1])
    backup = RUNS / "recovery-backup"
    backup.mkdir(parents=True, exist_ok=True)
    log_path = RUNS / "run-log.json"
    log = json.loads(log_path.read_text())
    blocked = []
    for i, (variant, task) in enumerate(TARGETS):
        rdir = RUNS / f"variant-{variant}"
        raw_path = rdir / "raw" / f"{task}.txt"
        bak = backup / f"variant-{variant}-{task}.txt"
        if raw_path.exists() and not bak.exists():
            shutil.copy2(raw_path, bak)
        prompt = build_prompt(variant, task)
        (rdir / "prompts" / f"{task}.txt").write_text(prompt)
        ok, text, usage = call_groq(prompt)
        attempts = 1
        if not ok and is_rate_limit(text):
            blocked = TARGETS[i:]
            print(f"RATE LIMITED at variant-{variant} {task}; stopping. "
                  f"Blocked: {blocked}", flush=True)
            break
        if not ok:
            time.sleep(45)
            ok, text, usage = call_groq(prompt)
            attempts = 2
            if not ok and is_rate_limit(text):
                blocked = TARGETS[i:]
                print(f"RATE LIMITED at variant-{variant} {task} on retry; "
                      f"stopping. Blocked: {blocked}", flush=True)
                break
        if not ok:
            entry = {"variant": variant, "task": task,
                     "status": "call_failed", "error": text,
                     "attempts": attempts, "recovery": True}
        else:
            filings = extract_filings(text)
            if filings is None:
                entry = {"variant": variant, "task": task,
                         "status": "parse_failed", "usage": usage,
                         "attempts": attempts, "recovery": True}
                raw_path.write_text(text)
            else:
                entry = {"variant": variant, "task": task, "status": "ok",
                         "usage": usage, "attempts": attempts,
                         "recovery": True, "filings": len(filings)}
                raw_path.write_text(json.dumps(filings, indent=2))
        log["passes"].append(entry)
        log_path.write_text(json.dumps(log, indent=2))
        print(f"variant-{variant} {task}: {entry['status']} "
              f"(attempts {attempts})", flush=True)
        if i < len(TARGETS) - 1:
            time.sleep(pace)
    if blocked:
        print("blocked by Groq rate limit:", blocked)
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
