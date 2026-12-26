# Upgrade Report — 26 Dec 2026

**Order:** Andy, 26 Dec 2026 — "Use the NVIDIA Dev Engine to
upgrade Skill Optimizer and push the changes as well."
**Driver:** NVIDIA Dev Engine (`~/workspace/nvidia-dev-engine/`,
local) — its skill router and pattern library drove the design;
the work was dispatched through the engine's SPE handler
registered with a fresh test Aurora instance (the standing
Cell-DNA Aurora was not touched; registering the engine with it
is a separate decision Andy has not taken).
**Credits:** Andy + Samus only, as everywhere in this repo.

## What the Dev Engine routed and attached (actual output)

Skill router, top candidate for the upgrade task itself:
`skill-optimizer` (score 20), then `nemo-gym-run-and-babysit-eval`
(12). For the sub-questions: "derive eval tasks from recorded
run traces and failure analysis" → `nemo-gym-run-and-babysit-eval`
(10); "held-out regression gate for eval changes, sealed test
subset" → `nemo-gym-run-and-babysit-eval` (6), `hsb-test` (4),
`rag-eval` (3). Honest read: the router's NVIDIA library is
mostly off-point for this repo's internals — `skill-optimizer`
itself is the on-point hit, and the pattern library carried the
design weight.

Patterns attached explicitly, via `dispatch.classify()` and via
a full Aurora dispatch of `nvidia.dev_plan` (both recorded):

- **trace-eval-loop** — "Trace → Eval Loop" (source:
  NVIDIA-AI-Blueprints/nemoclaw-community, harness-optimization
  tutorial): derive eval tasks from recorded run traces and
  failure analysis.
- **data-flywheel** — "Data Flywheel" (source:
  NVIDIA-AI-Blueprints/ai-model-distillation-for-financial-data):
  production logs become curated, versioned eval data.

## What was built

1. **`cert-board/trace_eval.py` — trace→eval authorship.**
   Censuses recorded board runs at (task, finding) grain in both
   scoring modes: missed (legacy credit 0), wrong-class (0.5),
   false positives (keyed by normalised defect text),
   evidence-excluded (gate-mode unanchored, keyed with reason
   class). Not-scored tasks are instrument events — censused,
   never authored. A failure authors a candidate eval task only
   when it recurs in ≥ 2 distinct recorded traces; candidates
   are clone-and-focus board-layout tasks (narrowed expected
   set for miss/wrong-class/evidence modes, full set for
   false-positive) with `provenance.json`. Candidates are
   proposals (principle 8): nothing writes to `board/`.
   Intake follows P-23: `is_file()` before any read.
   One defect found and fixed during the landing: trace
   identity was the run-dir basename, collapsing
   `runs/variant-a` and `runs/rep2/variant-a` into one trace
   and undercounting recurrence; identity is now the path as
   given (recorded in the module and the protocol changelog).
2. **`cert-board/heldout_gate.py` — sealed held-out regression
   gate.** Deterministic stratified seal of 27 of the board's
   72 tasks (per slice, sha256(seed:task) order, first third),
   per-task fixture fingerprints + board-manifest hash, margins
   pre-declared in the seal (mean_margin 0.0, per-task floor
   0.5 — the protocol's no-regression noise term, min 4 paired
   tasks). Seal: `71c3b4a0b5f6e39869da69c1a7620f8a8e33ebaae5ed0587e76115b6c40145d6`.
   A tampered fixture breaks the seal and the gate refuses.
   `analyze.py` now evaluates the gate on its paired arms
   whenever a seal exists and attaches the verdict to
   `analysis.json`. Every verdict states its N-limit.
3. **Tests:** `cert-board/test_trace_eval.py` +
   `cert-board/test_heldout_gate.py` — 8 tests, all passing
   (authorship at/under the recurrence bar, candidate layout,
   seal roundtrip, tamper refusal, adopt/reject with the
   per-task floor, directory-raw discipline).
4. **Docs:** README (rig list + honest limits) and
   `test-protocol.md` (changelog entry carrying the protocol
   content) patched in place. No version minted.

## Measurement (the repo's own tooling, reported as measured)

Baselines before the build, and the same gates after:

- v3 regression gate: **PASS (101 checks, 0 failures)**.
- rescore-v4 gate incl. Part F: **PASS (0 failures)**.
- Bundled example: **PASS — task 1 scores 1.000** in gate mode.
- New tests: **8 ran, OK**.

Board, re-measured with the current scorer (rep-averaged,
24 paired tasks, 114 of 344 planted findings live-scored):

- Legacy paired diff **+0.0868, 95% CI [−0.0347, +0.2056],
  p = 0.1422 — NOT significant.** Identical to the recorded
  figure: the upgrade changed no scorer behaviour and moved
  no recorded number.
- Gate paired diff **+0.3871, p = 0.0002** (the evidence-gate
  effect on the plain-brief arm, as recorded).
- One stale figure corrected by the re-run: the preserved
  rep-1 `board_mean_gate` for variant-a read 0.19 (pre-fix-pass
  scorer); the current scorer reads 0.242. Legacy means and
  both paired diffs reproduce exactly.
- Token savings remain **UNPROVEN**; nothing in this upgrade
  measures them.

Trace census (4 recorded traces — rep 1 and rep 2, both arms;
rep 3 is cap-blocked with zero raws, prefix-p01 holds scores
only): **546 failure instances** — missed 168, wrong-class 165,
false-positive 28, evidence-excluded 185. The shape is the
rig's known story told at finding grain: the anchored arm
misses but never files unanchored (0 exclusions); the plain
arm files freely, mislabels class systematically (84 + 75
wrong-class instances) and is wholly excluded in gate mode.
**122 candidates authored** at the ≥2-trace bar (missed 42,
wrong-class 74, evidence-excluded 4, false-positive 2) under
`cert-board/trace-candidates/`, with `candidates.json` and
`CANDIDATES.md`. None has been adopted into the board.

Held-out gate verdicts on the recorded pairs (baseline
variant-b, candidate variant-a):

- Rep 1 (via `analyze.py`): **ADOPT** — gate mean diff +0.1034
  over 27 paired held-out tasks, legacy +0.017, no floor breaks.
- Rep 2 (via the CLI): **ADOPT** — gate mean diff +0.0933 over
  25 paired held-out tasks, legacy +0.0233.
- Negative control (test suite): a synthetic candidate with one
  held-out task's filings emptied is **REJECTED** on the
  per-task floor, with a buffer-shaped rejection entry.

## Live re-test of the authored candidates (the flywheel's first turn)

A stratified sample of the candidates was run live under the
board's recorded variant-A brief (same prompt shape as the
board runs: brief + spec + diff; model openai/gpt-oss-20b via
the Groq sidearm, 5,000-token cap, 25 s pace, stop-at-first-429
discipline — no stop occurred). Sample rule, stated before the
run: all evidence-excluded (4) + all false-positive (2) +
first 12 wrong-class + first 12 missed, by candidate id =
30 passes, **30/30 completed, 42,028 tokens total**. Scoring
mirrors `board_score`'s gate-mode pipeline (verdict_core +
`accumulate_credits`) against each candidate's own ground
truth, by a measurement harness kept outside the shipped tree;
raws and prompts are under `cert-board/trace-candidates/live-run/`.

Results, exactly as measured:

- **missed (12 runs): credit 0.0 on all 12 — the reviewer
  filed nothing at all on any of them.** The sample is all
  cert-creep tasks: even narrowed to a single planted creep
  finding, this reviewer returns an empty array on creep
  fixtures. The miss is not attention dilution in a big task;
  it is a blind spot for the creep axis itself.
- **wrong-class (12 runs): credit 1.0 ×2, 0.5 ×2, 0.0 ×8.**
  The reviewer re-files the fixture's findings (4 filings per
  hard task) but the target finding still mostly does not land
  at full credit — the class failure persists under focus.
- **evidence-excluded (4 runs): credit 1.0 ×2, 0.0 ×2.** Under
  the anchored brief, half the previously-excluded findings
  now anchor and land; half still fail.
- **false-positive (2 runs): the named FP recurred in 1 of 2.**
  On cert-hard-01 it recurred and the run scored 0/4 credits
  with 4 FPs — a genuine persistent failure, now isolated as
  a named candidate. On cert-hard-02 it did not recur (and
  all 4 real findings landed at 0.5 — wrong class across the
  board).

Read plainly: focusing the task does **not** fix the recorded
failure modes for this reviewer. That is a finding, not a
malfunction — it is exactly what the trace→eval loop exists to
surface, and it says the next lever is the brief/class rule,
not task size. No number here is a board number; candidate
scores are not comparable to board scores.

## Security regression checks (explicit)

- P-23: FIFO at a raw path → `score_v3.load_findings` returns
  `parse_failed` with no read attempted (probed live, no hang);
  bad UTF-8 and malformed JSON land in named statuses.
- P-20: directory at a board raw path → `not_run` in
  `board_score` (pinned by `test_trace_eval.py`).
- The new modules follow the same shape: `is_file()` before
  any read, `errors="replace"` decodes, JSON failures are
  clean errors with exit codes, never tracebacks.

## Cross-device audit

New/changed code is `pathlib` throughout; no POSIX-only calls
(no fork/fcntl/FIFO assumptions, no `/proc`, no shell-outs);
fingerprints hash file **bytes** (`read_bytes`), so line-ending
translation cannot move a seal; all files LF. The tooling is
plain Python 3 stdlib, as the repo already is — expected to run
unchanged on Andy's Windows laptop; the seal/gate were executed
on this Linux VM only, and that is stated rather than smoothed
over.

## Push

Pushed 26 Dec 2026 via the GitHub connector snapshot route
(direct git push is blocked from the build VM): 936 files,
1,422,941 bytes, remote head verified at `0df4c725`
immediately before the push and new files confirmed absent
remotely. Resulting main: **`2297cdccf46c861799b98e184e0972447568392a`**.
Blob-SHA verification (local `git hash-object` vs the remote
blob SHA read back) was run on the changed and new key files
after the push; the full verification table is in the
workspace deliverable
(`~/workspace/skill-optimizer-upgrade/UPGRADE-REPORT.md`).
This section was filled by a small follow-up push, so the
commit named above is the upgrade commit itself, not the
commit carrying this sentence.

## Skipped / blocked

- No candidate was adopted into `board/` (principle 8 — human
  decision, Andy's tap).
- The addendum §7 agent-execution trace adapter is a different
  artefact and remains blocked on its behavioural identity
  oracle; untouched.
- Rep 3 remains cap-blocked (Groq free-tier), as recorded.
- Aether's rounds remain closed; she was not contacted.
