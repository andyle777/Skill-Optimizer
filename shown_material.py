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
    for cand in candidate_paths(run_dir, task, axis):
        if cand.exists():
            return cand.read_text(), str(cand)
    return None, None
