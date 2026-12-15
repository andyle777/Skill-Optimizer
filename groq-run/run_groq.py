#!/usr/bin/env python3
"""Groq-protocol scoreboard run — EfficientSkill trial, protocol options 1/2/4.

Runs the 6-task code-review scoreboard with reviewer passes routed through
Groq (openai/gpt-oss-20b) instead of full sub-agent reviews.
Hard cap: 14 API calls total (12 planned + at most 2 retries, retries only
for transport/helper failure — a parse failure is a failed pass, no retry).
Sends ONLY fixture task files + the skill's brief text + the smell baseline.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path.home() / "workspace/samus/efficient-skill-test"
TASKS = ROOT / "tasks"
OUT = ROOT / "groq-run"
GROQ = Path.home() / "workspace/custom-connectors/custom.groq/bin/groq.py"
MODEL = "openai/gpt-oss-20b"
MAX_CALLS = 14

BASELINE = (Path.home() / "workspace/custom-skills/code-review/references/smell-baseline.md").read_text()

JSON_INSTRUCTION = (
    'Respond with ONLY a JSON array (no prose, no markdown fences) of finding objects, '
    'each: {"defect": "<short name of the defect or smell>", "axis": "%s", '
    '"class": %s, "file": "<file path>", "line": "<line number in the changed file>", '
    '"evidence": "<the exact code the finding rests on, quoted verbatim>", '
    '"detail": "<one line: what and where>"}.\n'
    "If there are no findings, respond with exactly []."
)

# Amendment, 15 Dec 2026 (D-01, audit fix 1 — evidence-anchored judging):
# every filing must carry its evidence (file, line, verbatim code quote).
# Added after the probes showed the cheap route hallucinating a defect
# about code outside the diff (task-5 "missing import", 4 of 7 recorded
# runs) — a defect about unseen code is unfileable by construction when
# the quote is mandatory. The scorer-side gate lives in check_evidence.py;
# wiring it into canonical scoring is buffer item D-03, not landed here.
EVIDENCE_RULE = (
    "EVIDENCE RULE (decisive): every finding must cite its evidence in the "
    "\"evidence\" field — the exact code it rests on, quoted verbatim from "
    "the diff, with the file and line number in their fields. A finding "
    "about code that does not appear in the diff is invalid and must NOT "
    "be filed: if you cannot quote it, it is not a finding. For a finding "
    "that behaviour is absent (\"missing\"), the evidence field quotes the "
    "spec line requiring it and the detail names where in the diff the "
    "behaviour should have appeared."
)

STANDARDS_BRIEF = (
    "Report, per file/hunk where relevant, (a) every place the diff violates a documented "
    "standard: cite the standard (file + the rule); and (b) any baseline smell you spot: "
    "name it and quote the hunk. Distinguish hard violations from judgement calls: "
    "documented-standard breaches can be hard, but baseline smells are always judgement "
    "calls, and a documented repo standard overrides the baseline. Skip anything tooling enforces. "
    # Amendment, 15 Dec 2026 (D-01, audit fix 1): evidence anchoring for
    # Standards filings — a judgement smell must name the baseline entry
    # (or documented standard) the cited code violates, on top of the
    # verbatim quote EVIDENCE_RULE requires of every filing.
    "For every smell filing, name the smell-baseline entry (or documented "
    "standard) the cited code violates. "
    + EVIDENCE_RULE
)

SPEC_BRIEF = (
    "Report: (a) requirements the spec asked for that are missing or partial; "
    "(b) behaviour in the diff that wasn't asked for (scope creep); "
    "(c) requirements that look implemented but where the implementation looks wrong. "
    "Quote the spec line for each finding. "
    # Amendment, 15 Dec 2026 (Lens B patch, Andy's order): decisive class
    # rule added after the scan in reforged-probes.md found the bare
    # (a)/(c) wording let attempted-but-incorrect behaviour be filed as
    # "missing" on both routes. Pre-amendment briefs are preserved
    # verbatim in the rounds' prompts/ folders.
    "CLASS RULE (decisive): a behaviour the code attempts but performs "
    "incorrectly — a wrong comparison, wrong rounding, wrong condition or "
    "wrong value — is class \"wrong\", NEVER \"missing\", even when the "
    "requirement is only partially met. Class \"missing\" is reserved for "
    "behaviour that is absent entirely: no code attempts it at all. If "
    "your finding's own description says the code does something "
    "incorrectly, its class is \"wrong\". "
    # Amendment, 15 Dec 2026 (D-01, audit fix 1): evidence anchoring for
    # Spec filings — the spec line was already quoted per finding; the
    # implementation side now carries the same citation duty via
    # EVIDENCE_RULE (file, line, verbatim code quote).
    + EVIDENCE_RULE
)

SYSTEM = "You are a code-review sub-agent working in a fresh context. Review only the diff provided."


def read_if(path):
    return path.read_text() if path.exists() else None


def build_prompts(task_dir, diff_text):
    changed = task_dir / "changed"
    standards_doc = read_if(changed / "CODING_STANDARDS.md")
    spec_doc = read_if(changed / "spec.md")

    std_parts = [
        "Two-axis code review — STANDARDS axis only.",
        "Brief: " + STANDARDS_BRIEF,
        "",
        "Documented standards sources for this repo:",
    ]
    if standards_doc:
        std_parts.append("--- CODING_STANDARDS.md ---\n" + standards_doc)
    else:
        std_parts.append("(the repo documents no coding standards of its own)")
    std_parts.append("\nSmell baseline (applies on top of documented standards; repo standards override it):")
    std_parts.append("--- smell baseline ---\n" + BASELINE)
    std_parts.append("\nThe change under review (unified diff, base -> changed):")
    std_parts.append("--- diff ---\n" + diff_text)
    std_parts.append(JSON_INSTRUCTION % ("Standards", '"hard" or "judgement"'))
    standards_prompt = "\n".join(std_parts)

    spec_parts = ["Two-axis code review — SPEC axis only.", "Brief: " + SPEC_BRIEF, ""]
    if spec_doc:
        spec_parts.append("Originating spec:\n--- spec.md ---\n" + spec_doc)
    else:
        spec_parts.append("There is NO originating spec for this change. Per the review process, "
                          "the Spec axis skips when no spec is available: report no findings.")
    spec_parts.append("\nThe change under review (unified diff, base -> changed):")
    spec_parts.append("--- diff ---\n" + diff_text)
    spec_parts.append(JSON_INSTRUCTION % ("Spec", '"missing", "creep" or "wrong"'))
    spec_prompt = "\n".join(spec_parts)

    return standards_prompt, spec_prompt


def words(text):
    return len(text.split())


def call_groq(prompt):
    """One API call. Returns (ok, text_or_error, usage)."""
    result = subprocess.run(
        [sys.executable, str(GROQ), "chat", "--model", MODEL,
         "--prompt", prompt, "--system", SYSTEM, "--max-tokens", "2048"],
        capture_output=True, text=True, timeout=180,
    )
    if result.returncode != 0:
        return False, (result.stderr or result.stdout or "nonzero exit").strip()[-500:], {}
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return False, "helper output not JSON: " + result.stdout[-300:], {}
    if not payload.get("ok"):
        return False, json.dumps(payload)[:500], {}
    return True, payload.get("text", ""), payload.get("usage", {})


def main():
    task_dirs = sorted(TASKS.glob("task-*"))
    calls = 0
    log = {"model": MODEL, "passes": []}

    for task_dir in task_dirs:
        diff_text = (OUT / f"{task_dir.name}.diff").read_text()
        prompts = build_prompts(task_dir, diff_text)
        for axis, prompt in zip(("standards", "spec"), prompts):
            if calls >= MAX_CALLS:
                log["passes"].append({"task": task_dir.name, "axis": axis,
                                      "status": "not_run_call_cap"})
                continue
            ok, text, usage = call_groq(prompt)
            calls += 1
            attempts = 1
            if not ok and calls < MAX_CALLS:
                # one retry, transport/helper failure only
                ok, text, usage = call_groq(prompt)
                calls += 1
                attempts = 2
            raw_path = OUT / "raw" / f"{task_dir.name}-{axis}.txt"
            raw_path.write_text(text if ok else f"CALL FAILED: {text}")
            log["passes"].append({
                "task": task_dir.name, "axis": axis,
                "status": "ok" if ok else "call_failed",
                "attempts": attempts,
                "words_sent": words(SYSTEM) + words(prompt),
                "words_received": words(text) if ok else 0,
                "api_usage": usage,
                "raw_file": str(raw_path),
            })
            print(f"{task_dir.name} {axis}: {'ok' if ok else 'FAILED'} "
                  f"(calls used: {calls}/{MAX_CALLS})", flush=True)

    log["total_calls"] = calls
    (OUT / "run-log.json").write_text(json.dumps(log, indent=2))
    print(f"Done. Total API calls: {calls}")


if __name__ == "__main__":
    main()
