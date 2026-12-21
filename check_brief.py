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

P-23 amendment (22 Dec 2026, Andy's order; scan rows 14/15):
the brief and baseline reads were unguarded — a missing or
directory brief ended the CLI in a FileNotFoundError /
IsADirectoryError traceback, and a FIFO brief hung it. A
brief that is not a regular file is now refused before any
read, and every file-level failure (unreadable, invalid
UTF-8, a baseline that fails mid-read) is reported as an
ERROR for that brief, in the P-21 shape: the brief counts as
failed, the remaining briefs still get their verdicts, and
the exit status is 1. The baseline gate in main() now asks
is_file() instead of exists(), so a directory/FIFO baseline
takes the existing exit-2 error instead of crashing or
hanging the run. Valid briefs are checked exactly as before.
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
    # P-23 (22 Dec 2026): a brief that is not a regular file
    # (missing, directory, FIFO) is refused BEFORE any read —
    # read_text() blocks forever on a FIFO and raises on a
    # directory. The refusal is an ERROR line and a failed
    # verdict for this brief only; main() still evaluates the
    # rest of the batch. A read that fails anyway (unreadable,
    # invalid UTF-8, the baseline failing mid-read) takes the
    # same path instead of a traceback.
    brief_file = Path(brief_path)
    if not brief_file.is_file():
        print(f"{brief_path}: ERROR — not a regular file, "
              f"nothing was checked for this brief", file=sys.stderr)
        return False
    try:
        brief = normalise(brief_file.read_text())
        entries = baseline_entries(path)
    except (OSError, UnicodeDecodeError) as e:
        print(f"{brief_path}: ERROR — unreadable "
              f"({type(e).__name__}: {e})", file=sys.stderr)
        return False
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
    if not baseline.is_file():
        # P-23 (22 Dec 2026): is_file(), not exists() — a
        # baseline path that is a directory or a FIFO exists()
        # but read_text() then raised (or hung). Same error
        # message and exit 2 as the missing-file case.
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
