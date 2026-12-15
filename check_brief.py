#!/usr/bin/env python3
"""Reference-integrity pre-flight check (modification 4, 15 Dec 2026).

Required step before any Standards pass counts: verify the brief actually
sent contains the FULL smell baseline from the live skill's reference file
(~/workspace/custom-skills/code-review/references/smell-baseline.md) —
every smell entry, complete. If the baseline is absent or truncated, the
pass is INVALID and must be re-sent, not scored. This defends against the
offload's silent failure mode (the reviewer never receiving part of the
baseline the pruned SKILL.md no longer carries inline).

Usage: python3 check_brief.py [--baseline <path>] <brief-file> [...]
Exit 0 if every brief passes, 1 if any fails, 2 on a usage error
(including an override that names no real file). Per-smell detail
on stdout.
Baseline precedence (F-07, 15 Dec 2026): an explicit override
(--baseline <path>, or the CHECK_BRIEF_BASELINE environment
variable) wins first; then the live skill's baseline wherever it
exists; then the bundled copy. The override exists because the
live-first default has a shadow side — a stub or stale file at
the live path silently displaces the bundled baseline, which is
what Aether's own 12-line stub did to the bundled example's
pre-flight on her box. The example pins its own baseline
(examples/run_example.py); the rig's default is unchanged.
Every brief in the batch is evaluated and gets its own verdict — the
check never stops at the first failure (Aether's catch, 15 Dec 2026:
with all() short-circuiting the batch, "trunc full" printed one
verdict and "full trunc" two, so a 12/12 pre-flight claim only
covered the briefs before the first failure).
Comparison is whitespace/case/markdown-emphasis normalised; the briefs in
this rig paste the baseline verbatim, so anything short of a full match
is a real defect in the brief, not a formatting artefact.
"""
import hashlib
import os
import re
import sys
from pathlib import Path

# The check verifies against the LIVE skill's baseline wherever that
# exists (its whole point). The release bundle ships a copy of the
# baseline beside this script (skill/references/smell-baseline.md);
# it is the fallback only where no live skill is installed, so a
# fresh checkout can still run the pre-flight (15 Dec 2026, Fix 4
# bundling). Rig behaviour is unchanged: the live path wins — unless
# an explicit override is given (F-07): --baseline / the
# CHECK_BRIEF_BASELINE environment variable outranks both paths, so
# a caller (the bundled example above all) can pin the baseline it
# means instead of inheriting whatever sits at the live path.
_LIVE_BASELINE = (Path.home() / "workspace/custom-skills/code-review/"
                  "references/smell-baseline.md")
_BUNDLED_BASELINE = (Path(__file__).resolve().parent / "skill" /
                     "references" / "smell-baseline.md")


def resolve_baseline(override=None):
    """The baseline a check verifies against, in precedence order:
    explicit override, then the live skill's baseline where it
    exists, then the bundled copy."""
    if override:
        return Path(override)
    env = os.environ.get("CHECK_BRIEF_BASELINE")
    if env:
        return Path(env)
    return _LIVE_BASELINE if _LIVE_BASELINE.exists() else _BUNDLED_BASELINE


BASELINE = resolve_baseline()


def normalise(s):
    s = s.lower()
    s = s.replace("**", "")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def baseline_entries(baseline=None):
    """Each smell entry: (name, normalised full entry text)."""
    path = Path(baseline) if baseline else BASELINE
    entries = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line.startswith("- **"):
            m = re.match(r"- \*\*(.+?)\*\*", line)
            entries.append((m.group(1) if m else line[:40], normalise(line)))
    return entries


def check(brief_path, baseline=None):
    path = Path(baseline) if baseline else BASELINE
    brief = normalise(Path(brief_path).read_text())
    entries = baseline_entries(path)
    missing = []
    for name, text in entries:
        if text not in brief:
            missing.append(name)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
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
    args = sys.argv[1:]
    override = None
    briefs = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--baseline":
            if i + 1 >= len(args):
                print("usage: check_brief.py [--baseline <path>] "
                      "<brief-file> [...]", file=sys.stderr)
                return 2
            override = args[i + 1]
            i += 2
        elif a.startswith("--baseline="):
            override = a.split("=", 1)[1]
            i += 1
        else:
            briefs.append(a)
            i += 1
    if not briefs:
        print("usage: check_brief.py [--baseline <path>] "
              "<brief-file> [...]", file=sys.stderr)
        return 2
    baseline = resolve_baseline(override)
    if not baseline.exists():
        print(f"ERROR: baseline not found: {baseline} — an explicit "
              "--baseline / CHECK_BRIEF_BASELINE must name a real "
              "file; nothing was checked.", file=sys.stderr)
        return 2
    # Evaluate EVERY brief first, then combine — all() over a generator
    # short-circuits at the first failure and later briefs would print
    # no verdict at all (Aether's repro, 15 Dec 2026).
    results = [check(p, baseline) for p in briefs]
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
