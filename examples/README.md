# Bundled example — one runnable benchmark task

The round reports in this repository describe a six-task scoreboard,
but the rounds' raw run data is not published (see "Honest limits"
in the top-level README), so the board cannot be re-derived from
this checkout alone. This example exists so a fresh checkout can
still *execute* the pipeline, not just read about it: one complete
benchmark task, the briefs it was reviewed under, one recorded set
of reviewer outputs, and the ground truth — enough to run the
scorer with its evidence gate end-to-end.

## What's here

```
skill/                              the pruned code-review skill the
  SKILL.md                          rig optimised (5,192 bytes) and
  references/smell-baseline.md      its offloaded smell baseline
examples/
  run_example.py                    the harness described below
  task-1-builtin-dispatch/
    TASK.md                         the task as posed
    base/  changed/                 the fixture repo, before / after
    task-1-builtin-dispatch.diff    the change under review
    expected.md                     the ground truth (2 findings)
    prompts/                        the briefs the reviewers were
                                    sent (class rule + evidence rule)
    sample-run/
      raw/                          recorded reviewer outputs for
                                    this task (Reforged Round 5,
                                    rep 1 — both axes)
      prompts/                      the shown material, so the
                                    scorer's phantom check can
                                    verify every evidence quote
```

## Run it

From the repository root:

```
python3 examples/run_example.py
```

It first pre-flights the bundled Standards brief with
`check_brief.py`, then scores the sample outputs with
`score_v4.py` in gate mode and prints the full result. Expected:
**task-1-builtin-dispatch scores 1.000** — 2.0 TP credits of 2
expected, 0 false positives, 0 filings excluded by the evidence
gate, phantom check `verified` (every filing's evidence quote is
present in the material its reviewer was shown). The harness
exits non-zero if the result differs. `check_brief.py` can be
run against the bundled briefs the same way it gates a live round:

```
python3 check_brief.py examples/task-1-builtin-dispatch/prompts/task-1-builtin-dispatch-standards.txt
```

That manual command follows check_brief's default precedence —
an explicit `--baseline` first, then a live skill's baseline
where one exists, then the bundled copy — so on a machine with a
stub or stale file at the live path it can fail on material this
repo does not control. The harness does not inherit that:
`run_example.py` pins its pre-flight to
`skill/references/smell-baseline.md` by path. Pin a manual check
the same way:

```
python3 check_brief.py --baseline skill/references/smell-baseline.md examples/task-1-builtin-dispatch/prompts/task-1-builtin-dispatch-standards.txt
```

## Scoring your own run

A run directory is a folder with `raw/<task>-<axis>.txt` files —
each a JSON list of finding objects (`defect`, `axis`, `class`,
`file`, `line`, `evidence`, `detail`) — plus, for the phantom
check, `prompts/<task>-<axis>.txt` holding the material each
reviewer was shown. Supply those for a task and score it with the
same `score_v4.score_run()` the harness calls. In the full rig the
six tasks are discovered automatically under its `tasks/` tree;
this bundle ships one, so `run_example.py` names it explicitly.
