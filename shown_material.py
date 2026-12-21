#!/usr/bin/env python3
"""Shared resolver for the material a reviewer was shown (P-10).

Round-4 ruling 2a (21 Dec 2026, Aether's round-4 review; Andy's
tap): the two scorers resolved the shown material by different
rules — cert-board/board_score.py read only prompts/<task>.txt,
score_v4.py read prompts/<task>-<axis>.txt with a fallback to the
run dir's parent — so one filing, against one material string,
could be "not_verifiable" (anchored, not excluded) in score_v4
and "phantom" (excluded in gate mode) in board_score, in both
directions. There is now ONE resolver, imported by both
scorers, with a single fixed search order, and each scorer
records which file won in its output, so a verdict always names
the material it was judged against.

Fixed search order for (run_dir, task, axis):
  1. <run_dir>/prompts/<task>-<axis>.txt   (axis given; rig layout)
  2. <run_dir>/prompts/<task>.txt          (cert-board layout)
  3. <run_dir.parent>/prompts/<task>-<axis>.txt
  4. <run_dir.parent>/prompts/<task>.txt

resolve_shown_material(run_dir, task, axis=None) returns
(material_text, winning_path) or (None, None) when no candidate
exists. With axis=None only the <task>.txt candidates apply.

P-13 (final pass, 21 Dec 2026): a candidate whose content is
empty or whitespace-only does not win. Before this, a zero-byte
(or whitespace-only) prompts file — the shape of a failed
capture or a touched placeholder — beat real material at a
later candidate and returned "" as the material, so every
filing for the task was judged phantom (excluded in gate mode)
where a MISSING file yields not_verifiable (anchored). The
least informative artefact produced the harshest verdict.
Candidates with no content are now skipped; if every
candidate is empty, the material is not locatable — (None,
None), the missing-file outcome. No recorded prompts file in
any recorded run is empty or whitespace-only, so no recorded
figure moves.

P-19 (hole sweep 4, 21 Dec 2026): the resolver trusted the
task/axis strings and the filesystem completely, and every
trust was exploitable from a run dir's own contents:
- task "../../secret" (or a subdir shape, "sub/hidden") built
  a candidate path OUTSIDE the prompts dirs and read it —
  material from outside the run was judged as shown material;
- a candidate that was a SYMLINK to a file outside the
  prompts dir was followed to the same effect;
- a candidate that was a DIRECTORY raised IsADirectoryError
  out of evaluate_filing and killed the scoring run;
- a candidate that was a FIFO blocked read_text() forever —
  one planted special file hung every scorer;
- a candidate with invalid UTF-8 raised UnicodeDecodeError;
- an over-long task name raised OSError (ENAMETOOLONG) out of
  the existence check.
A candidate now wins only if it is a regular file whose
RESOLVED parent is the prompts dir it was built under (so
traversal, subdirs and symlink escapes are skipped, while a
symlink whose target stays inside the same prompts dir still
resolves), and the read is guarded: OSError/RuntimeError skip
the candidate, and decoding uses errors="replace" so a few
bad bytes mark their span unmatchable instead of killing the
run or voiding the whole material (P-13's principle: the
least informative artefact must not produce the harshest
outcome). No recorded candidate is affected — every recorded
prompts file is a regular UTF-8 file directly in its prompts
dir — so no recorded figure moves.
"""
from pathlib import Path


def candidate_paths(run_dir, task, axis=None):
    run_dir = Path(run_dir)
    names = []
    if axis:
        names.append(f"{task}-{axis}.txt")
    names.append(f"{task}.txt")
    return [base / "prompts" / name
            for base in (run_dir, run_dir.parent)
            for name in names]


def resolve_shown_material(run_dir, task, axis=None):
    run_dir = Path(run_dir)
    names = []
    if axis:
        names.append(f"{task}-{axis}.txt")
    names.append(f"{task}.txt")
    for base in (run_dir, run_dir.parent):
        prompts_dir = base / "prompts"
        try:
            prompts_resolved = prompts_dir.resolve()
        except (OSError, RuntimeError):
            continue
        for name in names:
            cand = prompts_dir / name
            try:
                # P-19 (hole sweep 4, 21 Dec 2026): a candidate
                # is usable only as a regular file (is_file is
                # False for directories, FIFOs and missing
                # paths alike) whose RESOLVED parent is exactly
                # this base's prompts dir — traversal ("../"),
                # subdir shapes and symlinks pointing outside
                # all resolve elsewhere and are skipped, while
                # a symlink whose target stays inside the same
                # prompts dir still resolves. Any OSError
                # (including ENAMETOOLONG from an over-long
                # task name) or a resolve() RuntimeError
                # (symlink loop) skips the candidate instead
                # of raising out of the scorer.
                if not cand.is_file():
                    continue
                if cand.resolve().parent != prompts_resolved:
                    continue
                text = cand.read_text(encoding="utf-8",
                                      errors="replace")
            except (OSError, RuntimeError):
                continue
            if text.strip():
                return text, str(cand)
    return None, None
