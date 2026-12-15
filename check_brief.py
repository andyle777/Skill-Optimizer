#!/usr/bin/env python3
"""Reference-integrity pre-flight check (modification 4, 15 Dec 2026).

Required step before any Standards pass counts: verify the brief actually
sent contains the FULL smell baseline from the live skill's reference file
(~/workspace/custom-skills/code-review/references/smell-baseline.md) —
every smell entry, complete. If the baseline is absent or truncated, the
pass is INVALID and must be re-sent, not scored. This defends against the
offload's silent failure mode (the reviewer never receiving part of the
baseline the pruned SKILL.md no longer carries inline).

Usage: python3 check_brief.py <brief-file> [more brief files...]
Exit 0 if every brief passes, 1 if any fails. Per-smell detail on stdout.
Comparison is whitespace/case/markdown-emphasis normalised; the briefs in
this rig paste the baseline verbatim, so anything short of a full match
is a real defect in the brief, not a formatting artefact.
"""
import hashlib
import re
import sys
from pathlib import Path

BASELINE = Path.home() / "workspace/custom-skills/code-review/references/smell-baseline.md"


def normalise(s):
    s = s.lower()
    s = s.replace("**", "")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def baseline_entries():
    """Each smell entry: (name, normalised full entry text)."""
    entries = []
    for line in BASELINE.read_text().splitlines():
        line = line.strip()
        if line.startswith("- **"):
            m = re.match(r"- \*\*(.+?)\*\*", line)
            entries.append((m.group(1) if m else line[:40], normalise(line)))
    return entries


def check(brief_path):
    brief = normalise(Path(brief_path).read_text())
    entries = baseline_entries()
    missing = []
    for name, text in entries:
        if text not in brief:
            missing.append(name)
    digest = hashlib.sha256(BASELINE.read_bytes()).hexdigest()[:12]
    print(f"{brief_path}: baseline sha256[:12]={digest}, "
          f"{len(entries) - len(missing)}/{len(entries)} smell entries present in full")
    for name, _ in entries:
        print(f"  {'PASS' if name not in missing else 'FAIL'}  {name}")
    if missing:
        print(f"  VERDICT: FAIL — baseline absent or truncated "
              f"(missing: {', '.join(missing)}). Pass is invalid; re-send the brief.")
        return False
    print("  VERDICT: PASS — full smell baseline present.")
    return True


def main():
    if len(sys.argv) < 2:
        print("usage: check_brief.py <brief-file> [...]", file=sys.stderr)
        return 2
    ok = all(check(p) for p in sys.argv[1:])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
