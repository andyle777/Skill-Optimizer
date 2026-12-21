# Rejected-edit buffer — EfficientSkill Reforged rig

Created 15 Dec 2026, harvested from SkillOpt's step buffer
(`skillopt-harvest.md`, mechanism 4). This file records every edit,
rule, routing choice, or method change this rig has **rejected,
rolled back, superseded, or deferred**, with the score or evidence
that decided it.

**Standing rule:** this buffer is read before any new edit to the
live skill, the brief templates, or the scorer is proposed. A proposal
matching a buffered entry must name what has changed since the
rejection — new evidence, a different mechanism, a bigger board — or
it does not proceed. Each round report appends its own rejected /
rolled-back / deferred items here.

Entry format: what was proposed · when · decided by what evidence ·
what replaced it (if anything).

---

## Seeded entries — from the trial record, 15 Dec 2026

### R-01 · Pre-patch Spec brief class wording
- **Proposed/standing:** Spec brief classes offered as "(a) requirements
  missing or partial" alongside "(c) implemented but wrong", with no
  rule for which governs a partially or incorrectly implemented
  requirement.
- **Rejected:** 15 Dec 2026 (Lens B). Evidence: 7 recorded
  missing-vs-wrong boundary incidents across the trial, the offloaded
  run, and rounds 1–2, on both routes (`reforged-probes.md`, scan
  table). Each incident cost 0.5 credit or a −0.25 FP.
- **Replaced by:** the decisive class rule in SPEC_BRIEF
  (`groq-run/run_groq.py`) — attempted-but-incorrect is "wrong",
  never "missing". Verified: 0 slips in 8 patched-brief runs.

### R-02 · Hand score adjustments
- **Proposed/standing:** correcting scores by hand after a run when
  the scorer's strictness manufactured a wrong result (done once, at
  Andy's order, for the offloaded run's task 1: 0.000 → 1.000;
  adjusted board 0.792 → 0.958).
- **Rejected as a standing practice:** 15 Dec 2026. A result that
  needs a human edit to be true is not a measurement.
- **Replaced by:** scorer v2's built-in duplicate absorption
  (modification 1), which reproduces the adjusted figures
  mechanically from the raw outputs. Scores are never hand-adjusted.

### R-03 · Unpaced Groq routing
- **Proposed:** run all Groq reviewer passes back-to-back with no
  pacing (first Groq protocol run).
- **Rejected:** 15 Dec 2026. Evidence: operational failure — HTTP 429
  from call 7 onward, hard cap hit at 14 calls, only 6 of 12 passes
  returned, task 6 never attempted (`groq-protocol-run.md`).
- **Replaced by:** paced routing — strictly sequential, ≥40 s between
  call starts, 60 s backoff, hard caps (variant §4). Paced runs since:
  0 × 429 across rounds 1–2 and the probes.

### R-04 · Universal α = 0.90 guard floor with single-run verdicts
- **Proposed/standing:** the paper's floor applied universally; a
  single run below the floor triggers rollback.
- **Rejected as a rule:** 15 Dec 2026 (modification 3). Evidence: the
  paper's own Gemma/SpreadsheetBench case — the 0.90 floor cost
  accuracy (47.1% → 45.7%); loosening 5 points recovered 47.9%.
- **Replaced by:** floor kept at 90% but declared non-universal; a
  marginal single-run failure requires a repeated run before any
  rollback decision.

### R-05 · Per-run scorer copies
- **Proposed/standing:** each run folder carried its own copy of the
  scorer script.
- **Rejected:** 15 Dec 2026 (modification 1). Divergent copies make
  cross-run comparisons unauditable.
- **Replaced by:** canonical `score.py` in this folder. The per-run
  copies in `groq-run/`, `hybrid-run/`, `offloaded-run/`, `rerun-own/`
  are frozen as part of their runs' records and are never edited.

### R-06 · Seed-pruning (prune a skill from a short seed)
- **Proposed:** EfficientSkill Phase 2 applied from scratch, without
  a validated warm start.
- **Rejected:** 15 Dec 2026, on the paper's own evidence — pruning
  from scratch collapsed (20% validation vs 50% warm start; the
  uptake research records the same collapse at 3.6% vs 72.5% on
  Gemini/SpreadsheetBench).
- **Replaced by:** warm-start only. The variant prunes skills already
  proven in the field, never seeds.

### R-07 · Groq reviewers on smell-heavy Standards passes
- **Proposed:** route all Standards passes through Groq like the
  other grunt passes.
- **Rejected:** 15 Dec 2026. Evidence: task 2 (the smell-baseline
  task) scored 0.167 and 0.417 under Groq vs 0.750 and 1.000 under
  full-model reviewers, with the same wrong smell-instance target
  twice — a reproduced targeting weakness, not noise.
- **Replaced by:** the hybrid routing split (variant §4): task-2
  Standards and task-5 Standards (suppression) run on own tokens;
  Groq takes the remaining passes.

### R-08 · Adjusting task 4's 0.750 in the offloaded-run adjustment
- **Proposed:** extend Andy's task-1 score adjustment to task 4,
  whose 0.750 in the offloaded run came from a classing slip.
- **Rejected:** 15 Dec 2026, by Andy's deliberate decision
  (`offloaded-protocol-run.md`, adjustment section): task 4's loss
  was a genuine classing error by the reviewer, recorded as boundary
  noise — not a scorer artefact. Only the scorer-manufactured zero
  (task 1) was adjusted.
- **Replaced by:** nothing. The 0.750 stands in the record.

### R-09 · Lens A as Groq-repetition probes
- **Proposed:** measure Groq's false-positive rate by repeating the
  three FP-prone passes on Groq ×5 each.
- **Rejected:** 15 Dec 2026, by Andy's redirect mid-run (stopped
  after 7 Groq calls; outputs kept and scored). Andy's ruling: Lens A
  runs on own tokens; Lens B becomes a fix, not a measurement.
- **Replaced by:** own-tokens Lens A (×5 per pass) + fix-it Lens B
  (`reforged-probes.md`). The redirect produced the audit's key
  finding — FPs are pass-specific, not route-specific.

---

## Appended by rounds

(Each round report adds its rejected / rolled-back / deferred items
below this line, dated, in the same format.)

### D-01 · Evidence-anchored judging + majority vote / abstain (audit fixes 1–2) — IMPLEMENTED (rig-side) 15 Dec 2026
- **Proposed:** briefs gain a file/line/quote evidence requirement for
  every filed defect; Groq-routed passes go 3× diversified with
  majority vote and an abstain queue (`fix-method-audit.md`, issues
  1–2).
- **Deferred:** 15 Dec 2026. Andy's harvest order covered SkillOpt
  only; these fixes are not SkillOpt mechanisms and were not part of
  the integration. They await Andy's tap as their own amendment cycle
  (and would consume most of its 4-edit budget).
- **Revisit when:** Andy taps the audit fixes, or a round's FP count
  makes the cost of waiting higher than the cost of the change.
- **Resolution — IMPLEMENTED rig-side, 15 Dec 2026, at Andy's order**
  (own tokens only, zero Groq calls, no board run, no live-skill or
  scorer change; report: `d01-implementation.md`). (a) Evidence
  anchoring landed in the brief templates (`groq-run/run_groq.py`):
  an EVIDENCE RULE beside the Lens B class rule, and the
  finding-object format gains `line` and `evidence` fields — a
  finding about code outside the diff is unfileable by construction.
  Scorer-side companion: `check_evidence.py` (standalone audit;
  demonstrated anchored-pass / unanchored-flag on synthetic filings,
  and flags all historical filings, which predate the fields — see
  D-03 for the wiring proposal). (b) Majority vote landed as
  `vote.py` (identity via score_v3's matchers; smell-baseline names
  name-locked; strict majority kept with modal class; non-majority to
  an abstain list) and was backtested on saved probe outputs only.
  Vote results, per set (single-run FPs → post-vote FP): task-5 Spec
  Groq ×5: reps [0,1,1,1,0] → **1 kept** (the "missing import" FP is
  systematic — filed by a 3/5 majority — so the vote cannot drop it;
  anchoring is its designated cure); task-3 Standards own ×5: reps
  [1,1,2,3,2], 9 total → **2 kept + 1 abstained** (Speculative
  Generality 5/5 and Divergent Change 3/5 survive as systematic;
  Feature Envy 1/5 abstained); task-4 Spec own ×5: 0 → 0, TP 2.0;
  task-4 Spec patched-Groq ×5: 0 → 0, and the class vote (wrong 4,
  creep 1) repairs the residual creep mislabel — aggregate axis
  score 1.000 vs single-run mean 0.950; task-4 Spec patched-own ×3:
  0 → 0, 1.000. Net: the vote does what Principle 5 claims (random
  label noise, one-off filings) and demonstrably does not do what it
  disclaims (systematic FPs). Live exercise — a board run under the
  amended briefs with 3× diversified Groq passes — has NOT happened
  yet and needs Andy's tap plus Groq budget.

### D-02 · Scorer matcher widening for task-1 Spec identity — RESOLVED, LANDED 15 Dec 2026 (proposed by Round 3)
- **Proposed:** widen score.py's task-1 Spec identity matcher to
  accept the "do not convert … raising ValueError instead" phrasing
  family (and equivalents) for the builtin error-conversion defect.
- **Deferred:** 15 Dec 2026. Round 3 diagnosis: Groq's Spec filing was
  the right defect in the right class with the spec line quoted, but
  fell outside the matcher's synonym set — scored as an FP, task 1
  0.250, board 0.792 (`reforged-round-3.md` §2). The scorer was frozen
  for the round by the harvest's scope, and R-02 bars hand-adjusting
  the recorded score.
- **Revisit when:** Andy taps it. Landing standard, per modification
  1: the widened scorer must re-score every recorded run to its
  recorded figures (except the single task-1 Spec filing it exists to
  fix), verified before adoption.
- **Resolution — LANDED as scorer v3 (`score_v3.py`), 15 Dec 2026, at
  Andy's direct retune order** (own tokens only, zero Groq calls;
  report: `scorer-v3-retune.md`; gate data: `rescore-v3/gate-results.json`).
  The retune order widened the diagnosis from D-02's single filing to
  the whole saved record; that diagnosis found exactly two instrument
  recall failures — this entry's task-1 filing, and one more of the
  same family: round 1's task-4 duplicate filing ("Zero discount
  missing for subtotal == 100"), already classified in the probes'
  incident table (#5) as the same defect, which v2 scored as an FP
  instead of absorbing. v3 widens only those two matchers (task-1 Spec
  conversion-failure family; task-4 threshold equality-at-boundary
  family); class logic and identity anchors unchanged. Regression
  gate over all 7 run sets + 30 probe repeats: **2 movements, both
  diagnosed instrument errors with the filings quoted in the report,
  zero unintended movements** — round 3 task 1 0.250 → 1.000 (mean
  0.792 → 0.917, matching round 3's own predicted figure) and round 1
  task 4 0.750 → 1.000 (mean 0.958 → 1.000), both as labelled
  re-scores; the round reports and their recorded scores stand
  unedited. Scope note: the second movement goes beyond D-02's
  original single-filing wording — the retune order's gate standard
  (every movement individually explained as a diagnosed instrument
  error, or the widening is wrong) was applied and met, and the
  deviation from D-02's narrower wording is recorded here and in
  `scorer-v3-retune.md` §5 rather than passed over. v3 is canonical
  in `test-protocol.md` from this date; `score.py` stays as the v2
  record.

### D-03 · Wire the evidence gate into canonical scoring — LANDED 15 Dec 2026 (scorer v4)
- **Proposed:** a future scorer (v4) treats a filing without a usable
  evidence citation (per `check_evidence.py`: file + line + verbatim
  quote) as invalid — excluded before matching, and reported — rather
  than letting it score as a finding or an FP.
- **Why not landed with D-01:** every saved output in the rig predates
  the `line`/`evidence` fields, so the gate flags 100% of historical
  filings; there is no regression gate it could pass against the
  recorded runs, and landing it silently would break comparability
  with rounds 1–3 (the D-02 landing standard cannot be met on this
  data). `score_v3.py` is untouched.
- **Landing standard:** fresh runs under the D-01-amended briefs
  first; the gate lands only when those runs show reviewers actually
  supplying citations (so the gate bites on the hallucination class,
  not on format non-compliance), and Andy taps it.
- **Status update — 15 Dec 2026 (Reforged Round 4):** the landing
  standard's evidence condition is now MET. Round 4 ran fresh under
  the amended briefs (all 36 passes own tokens, zero Groq):
  `check_evidence.py` over all 36 raw outputs — **38/38 filings
  anchored, 0 unanchored** — and every filing's evidence quote was
  verified present in the material its reviewer was shown
  (0 phantom-shape filings; the task-5 "missing import" class did
  not recur in any of the six task-5 passes). The wiring itself is
  still NOT landed: it remains Andy's tap, now unblocked on
  evidence. Record: `reforged-round-4.md` §4.
- **Resolution — LANDED as scorer v4 (`score_v4.py`), 15 Dec 2026, at
  Andy's tap** (given in voice ~18:47 AEDT, after Round 4; no new
  reviewer runs, no Groq calls, no live-skill change). Both landing-
  standard conditions verified and cited: (1) fresh runs under the
  amended briefs — Round 4, 36 passes, 38/38 filings anchored, 0
  phantom-shape filings (`reforged-round-4.md` §4); (2) Andy's tap.
  Design: v4 imports v3's matchers/GT/class logic unchanged — the
  gate is the only behavioural addition. Before matching, each
  filing is checked for a usable citation (file + line + verbatim
  quote, `check_evidence.filing_problems`) and, when the shown
  material is locatable, for the phantom shape (quote absent from
  what the reviewer was shown; diff markers de-prefixed, whitespace
  collapsed). **Gate mode** (default; canonical for amended-brief
  runs, round 4 onward) excludes a failing filing before matching
  and lists it under `unanchored_filings` with its reasons.
  **Legacy mode** (`--legacy`; all pre-D-01 sets) runs the check and
  reports but excludes nothing, so history scores exactly as v3
  scored it — chosen over excluding-with-a-legacy-column because
  pre-D-01 reviewers were never asked for citations: excluding
  their filings would measure brief format, not reviewer quality,
  and break comparability with rounds 1–3 (the failure this item's
  landing standard existed to avoid). One pipeline fix the wiring
  required: `vote.py`'s representative filing dropped `line`/
  `evidence` when synthesising aggregates, so a voted board would
  have reached the gate fieldless despite anchored reps — the
  representative now carries both fields (bounded edit, noted in
  vote.py). Regression gate (`rescore-v4/gate-results.json`,
  `rescore-v4/run_gate.py`): **PASS, five parts** — (A) 7 legacy run
  sets identical to v3 per task and board; (B) 30/30 probe repeats
  identical; (C) round 4 rep dirs in gate mode identical to recorded
  v3 (boards 0.917 / 0.875 / 0.917, 0 unanchored); (D) voted board
  0.917 both ways (recorded `voted/` under legacy mode, 12 aggregate
  filings reported; rebuilt voted dir under gate mode, 0
  unanchored, per-task identical); (E) negative test — a citation-
  stripped filing and a phantom-quote filing ("missing import"
  shape) that v3 scores as 2 FPs (board 0.833) are excluded by the
  gate with their distinct reasons (board 0.917 restored) and
  reported-not-excluded under legacy mode. `score_v3.py` untouched;
  `test-protocol.md` names v4 canonical from this date.

### Round 4 appends — 15 Dec 2026

- **Rejected this round: nothing.** No edit to the live skill, the
  briefs, or the scorer was proposed or landed. The round was a pure
  exercise of the in-force regime (class rule + evidence rule + vote
  + scorer v3) under a routing amendment.
- **Routing amendment (Andy's order, this round):** zero Groq calls —
  Groq ruled out of round 4 over its false positives and reserved
  for other work; all 36 passes ran on own tokens. Recorded as a
  round-specific amendment, not a standing routing change: the
  variant §4 hybrid split is unchanged, and R-07's carve-outs stand.
- **Deferred (unchanged, awaiting Andy):** D-03 wiring (evidence
  condition now met — see the status update above); the grown
  paired certification board (fix-method audit, issue 3).
- **Noted, not proposed:** task 3's "Divergent Change" FP is now
  confirmed systematic on the own-token route as well (3/3 reps,
  kept by the vote as designed) — the same pass-specific class the
  probes measured; and the task-1 Spec class boundary showed a
  genuine interpretive split (all 3 reps "missing" vs GT "wrong",
  on the stated ground that no conversion code exists at all). Both
  are recorded in `reforged-round-4.md` for Andy's review; neither
  is patched unilaterally.

### Round 5 appends — 15 Dec 2026 (final confirmation round)

- **Rejected this round: nothing. Hotfixes required: none.** The
  round ran the in-force regime unchanged (class rule + evidence
  rule + vote + scorer v4 gate mode) and surfaced no rig defect:
  prompts byte-identical to round 4, pre-flight PASS 12/12 ×6,
  vote aggregates carried `line`/`evidence` into gate mode with
  0 exclusions, and the v4 regression gate re-ran PASS (0 failures)
  (rig-only, recorded) with round 4's recorded figures unmoved. Per the round's hotfix
  rule, reviewer-behaviour findings were reported, not patched.
- **Routing ruling (Andy's order, repeated for this round):** zero
  Groq calls — all 36 passes on own tokens. Recorded again as a
  round-specific ruling; the variant §4 hybrid split is unchanged
  on paper, and R-07's carve-outs stand.
- **Noted, not proposed (carried forward, second round):** task 3's
  "Divergent Change" FP (3/3, kept by the vote) and the task-1 Spec
  class boundary (this round split "wrong" ×1 / "missing" ×2; the
  vote's modal class held half credit). Both remain brief/framework
  questions for Andy. A new one-off, abstained by the vote as
  designed: task-2 Standards "Primitive Obsession" (1/3).
- **Record correction noted (no edit made):** round 4's accounting
  table prints a sent-words total of 22,086; its own per-pass rows
  sum to 20,082, which is also round 5's exact total on identical
  prompts. The per-pass figures agree across both rounds; only
  round 4's total row is misstated. Historical reports are not
  edited (R-02's spirit); the correction is recorded here and in
  `reforged-round-5.md` §7.
- **Deferred (unchanged, by design):** the grown paired
  certification board (fix-method audit, issue 3) — the release
  gate's certification instrument, not a build defect.

### Independent-test fixes — 15 Dec 2026 (Grim Jr + Aether, landed)

Two independent testers ran the published rig from fresh checkouts
(Grim Jr at e3b54f8; Aether, installed as private skill-optimizer
v1.0.0). Their findings below are LANDED as fixes at Andy's order,
implemented and verified locally and staged into
`~/workspace/skill-optimizer-release/` — not pushed; Andy's tap
first.

- **F-01 (Grim Jr) — vote.py crash on an omitted field: FIXED.**
  Reproduction: the recorded task-4 patched-own probe reps (×3)
  with `detail` stripped from every filing crashed vote.py —
  `TypeError` in `score_v3.text_of`, because `aggregate()` built
  the representative with `rep_filing.get(k)`, writing
  `"detail": None` into it; a present-but-None key defeats the
  `.get` defaults downstream, and the crash only fires on a
  majority (kept) identity, whose representative gets scored.
  Fix: the representative carries only keys present in the rep
  filing — absent stays absent, so the evidence gate still judges
  a missing citation as missing — and vote.py's local token
  helpers tolerate explicit nulls. Regression: all five recorded
  vote backtests (task-5 Groq ×5, task-3 own ×5, task-4 own ×5,
  task-4 patched-Groq ×5, task-4 patched-own ×3) reproduce their
  recorded post-vote figures exactly (aggregated, per-rep, kept /
  abstain counts, votes, classes); the stripped repro now scores
  the aggregate at 1.000 with both identities kept 3/3.
- **F-02 (Grim Jr) — scorer silent success on zero tasks: FIXED
  (v4 only).** Reproduction (simulated fresh checkout, empty
  HOME): `score_v4.py` on an existing empty run dir scored zero
  tasks and exited 0 with board_mean 0.0 — a setup failure dressed
  as a result. Fix: `score_v4.main()` exits 3 with a clear stderr
  error, writing nothing, when (a) no tasks are discovered, or
  (b) no task has any axis with reviewer output behind it.
  `score_run()` is untouched, so no recorded figure can move —
  the full rescore-v4 gate re-ran PASS (0 failures) (rig-only,
  recorded) after the change, and a real run (round-4 rep1) still scores 0.917 via
  the CLI. Not applied to `score_v3.py`: it shares the flaw but
  is the frozen v3 instrument (imported, never edited); the fix
  lives in the canonical v4 entry path, noted in v4's header.
- **F-03 (Aether) — check_brief.py stopped at the first failing
  brief: FIXED.** Reproduction, her exact ordering test on a
  truncated brief (Message Chains / Middle Man / Refused Bequest
  removed, 9/12) plus a full brief: "trunc full" printed ONE
  verdict, "full trunc" printed two — `all()` over a generator
  short-circuited the batch, so the standing 12/12 pre-flight
  claim only covered briefs before the first failure. Fix:
  evaluate every brief, print a verdict per brief, exit non-zero
  if any fails. Verified: both orderings now print two verdicts
  and exit 1; the standing pre-flight on all six round-5
  Standards briefs still PASSes 12/12, exit 0.
- **F-04 (Grim Jr) — release repo not runnable from a fresh
  checkout: FIXED by bundling.** The release now carries the
  pruned code-review skill under `skill/` (SKILL.md +
  references/smell-baseline.md) and one complete benchmark task
  under `examples/` (task 1 — the anchor — with fixtures, diff,
  briefs, ground truth, and Reforged Round 5 rep-1 recorded
  outputs), plus `examples/run_example.py` and
  `examples/README.md`. Verified from the release dir and again
  from a copied checkout under an empty HOME: the example scores
  task 1 at 1.000 in gate mode (2.0/2 credits, 0 FP, 0 excluded,
  phantom check "verified"), exit 0. Supporting change:
  check_brief.py falls back to the bundled baseline where no
  live skill is installed — the live path still wins wherever it
  exists, so rig behaviour is unchanged (same baseline sha).
- **F-05 (Aether) — gate-mode trade + reproduction limit:
  DOCUMENTED, no behaviour change.** The release README's
  "Honest limits" and the variant doc's known limits now state
  plainly: in gate mode an uncited filing is excluded before
  scoring, so on a clean task uncited noise costs nothing (0.75
  counted reads 1.0 excluded) — "a trade, not a crash"; and the
  published rounds' run data is not in the repo, so the 0.917
  board cannot be re-derived from the checkout alone — the
  scripts and their gates are what reproduce.

### Independent-test fixes, second round — 15 Dec 2026 (Aether, landed)

Aether's test of the pushed F-01…F-05 commit (c7db62c0) found
two things she did not patch. Both are LANDED at Andy's order,
implemented and verified locally and staged into
`~/workspace/skill-optimizer-release/` — not pushed; Andy's tap
first.

- **F-06 (Aether) — score_v3.py silent success on zero tasks:
  FIXED, entry point only (revises the v3 carve-out recorded
  under F-02).** Reproduction, both shapes: (a) no tasks
  discovered — the fresh-checkout shape; on her box the tasks/
  tree is absent under the scorer's ROOT — scored zero tasks
  and exited 0 with board_mean 0.0, result file written;
  (b) an existing but empty run dir likewise exited 0
  (board_mean 0.167 — task 5 scores 1.0 on no findings). F-02
  had deliberately patched v4 only and left v3 frozen, so the
  published bundle still carried the footgun in its historical
  instrument. Fix: `score_v3.main()` now carries v4's identical
  guard — exit 3, v4's exact error messages, nothing written —
  in both shapes. `score_run()`, the GT matchers and the scheme
  are untouched. Justification for breaching the freeze: the
  freeze protects recorded scores; an empty-run exit guard
  changes no score ever recorded, because every recorded run
  scored >0 tasks. Regression (mandatory gate, new
  `rescore-v3/run_gate.py`): the full legacy rescoring under v3
  reproduces every recorded figure EXACTLY — 101 checks,
  0 failures (rig-only, recorded): all 7 recorded run sets (the rounds 1–3 boards
  among them) per-task and board-mean, all 30 probe repeats,
  all 5 D-01 vote backtests rebuilt from the saved probe
  outputs, and both recorded v2→v3 movements. The rescore-v4
  gate also re-ran PASS (0 failures) (rig-only, recorded) — no cross-effect.
  Documentation: v3's header records the guard, and v4's header
  no longer claims v3 is "never edited" (corrected in place;
  docstring/comments only, no v4 behaviour change).
- **F-07 (Aether) — check_brief.py baseline precedence shadows
  the bundled example: FIXED (the example pins its baseline;
  the rig default is unchanged).** Reproduction: with a 12-line
  stub planted at the live baseline path (two invented smell
  entries; the real file backed up first and restored
  byte-identically — sha256 aea542ca2855… before and after),
  the UNPINNED check of the bundled example's brief judged it
  against the stub: 0/2 entries, VERDICT FAIL, exit 1 — while
  the same brief passes 12/12 on a clean box. Her words:
  "Your behaviour, my fixture." Fix: check_brief.py gains an
  explicit baseline override — `--baseline <path>` or the
  CHECK_BRIEF_BASELINE environment variable — outranking both
  default paths; the precedence (override, then live, then
  bundled) is documented in the script and in the release
  README's Honest limits. `examples/run_example.py` now runs
  the pre-flight itself, baseline pinned to the bundled copy
  (skill/references/smell-baseline.md), before scoring, so the
  example is self-contained. Verified: (a) clean-box run
  (copied checkout, empty HOME) — pinned pre-flight 12/12,
  task 1 scores 1.000, exit 0; (b) under the planted stub, the
  pinned check passes 12/12 by flag, by environment variable,
  and through run_example.py (score 1.000, exit 0), while the
  unpinned check fails as above; (c) the rig's standing
  pre-flight on all six round-5 Standards briefs still PASSes
  12/12, exit 0, against the live baseline — and F-03's batch
  property survives the new argument parser (both orderings
  print two verdicts, exit 1; a nonexistent override exits 2
  with a clear error, checking nothing).

---

## Proposals from the 21 Dec 2026 upgrade

- **P-01 — Backtick-tolerant quote matching in the phantom check:
  LANDED 21 Dec 2026 (fix pass, Andy's tap given that morning).** Evidence (cert-board run, 21 Dec 2026):
  on the grown board, 20 of variant A's cert-missing filings were
  excluded as "phantom shape" solely because the reviewer quoted a
  spec line without its markdown backticks while the shown material
  carries them (``- `validate_order0(record)`: ...`` vs the quote
  `validate_order0(record): ...`). The shipped check collapses
  whitespace and de-prefixes diff markers but does not normalise
  markdown emphasis/backticks, so a faithful quote in stripped
  formatting reads as absent. The rig's historical corpus never hit
  this because its quotes are code lines. Candidate fix: strip
  backticks (and emphasis markers) from both sides inside
  `score_v4.quote_in_shown`. NOT landed in the 21 Dec upgrade: it
  changes a shipped instrument, and the landing standard is the
  full regression gate re-run plus Andy's tap. Until then the
  exclusion rate (P-00 below) keeps the cost visible on every
  affected score instead of silent.
  **Landing record (fix pass, 21 Dec 2026):** implemented as
  proposed — backticks and asterisks stripped from both the quote
  and the shown material inside `quote_in_shown` (exact-match path
  tried first, unchanged); underscores deliberately NOT stripped
  (identifier characters in code — stripping them would blur
  distinct names into false anchors). Full gate re-run at
  landing: v3 gate PASS (101 checks, 0 failures); rescore-v4 gate
  PASS (0 failures, incl. Part F) (rig-only, recorded); bundled example PASS (task 1 =
  1.000, gate mode). **No recorded historical score moved** — both
  gates pin the recorded figures exactly, and the cert board's
  legacy-mode comparison is byte-identical before/after (A 0.542,
  B 0.473, paired diff +0.068, p = 0.234 on the original 22-task
  pairing); legacy excludes nothing either way. Board effect
  (rep-1 passes re-scored under the fixed gate, original pairing):
  variant A exclusion rate 0.447 → 0.355 (34 → 27 of 76 filings);
  7 filings recovered, all cert-missing pure-backtick cases.
  The remaining phantom exclusions are different shapes — see
  P-03; they stay priced on the face of every score, not silent.
- **P-00 — Exclusion rate reporting: LANDED 21 Dec 2026** (Andy's
  order; not a buffer rejection — recorded here as the buffer is
  the project's change log). `score_v4.py` now reports
  `exclusion_rate` and `unanchored_rate` per task and board-wide;
  scoring maths unchanged; v3 gate 101/101 and rescore-v4 gate
  (incl. new Part F, 24 checks) PASS (rig-only, recorded). See
  `UPGRADE-REPORT-2026-12-21.md`.
- **P-02 — Board growth order (repeats before items): NOTED, not
  actioned.** Wang (arXiv:2512.21326, Dec 2025) shows paired
  prediction noise usually exceeds paired data noise, so repeat
  samples per fixture buy more power than more fixtures. The
  21 Dec board run bought items first (344 built, 102 findings
  live-scored at 1 rep per arm) — the opposite order. Any board
  round 2 should run 3 reps per arm on fewer fixtures before
  scoring more of the board. Design note only; no rig change.
- **P-03 — Remaining phantom-check formatting shapes: PROPOSED,
  not landed (found in the 21 Dec 2026 fix-pass re-score; needs
  Andy's tap + full gate re-run, same landing standard as
  P-01).** After P-01, variant A still carries 25 phantom-shape
  exclusions (of 96 filings, post-recovery rep-1 set), none of
  them the backtick shape: (i) multi-line code quotes wrapped by
  the reviewer in literal double quotes with newlines escaped as
  literal `\n` sequences (cert-creep / cert-hard filings, e.g.
  `"def extra_ticket0(record):\n    key = ..."`); (ii) a
  multi-line quote joining several spec lines with the same
  literal `\n` escapes (cert-missing-03); (iii) quotes that keep
  the spec line's `- ` bullet where the check's diff de-prefixing
  strips a leading `-` from the material line as if it were a
  diff marker — the cert-missing-04/05 quotes are byte-identical
  to the material lines yet fail (the check mangles the material
  side, not the quote side). Candidate fixes, in rising order of
  invasiveness: unescape literal `\n` and strip one pair of
  wrapping quotes in the quote normalisation; try the
  containment test against the material both de-prefixed and
  raw. NOT landed in the fix pass: P-01 was the tapped change;
  these shapes were only characterised by its re-score. Until
  landed, the exclusion rate keeps their cost visible.
  **Landing record (P-03 + P-04 pass, 21 Dec 2026, Andy's tap
  after Aether's review of the pushed bundle):** landed as
  proposed — the quote now receives the same diff de-prefixing
  as the material (shape iii), and quote-only rendering repairs
  unescape literal `\n` sequences and strip one wrapping quote
  pair (shapes i–ii); the material side is never repaired.
  Aether's review also found the hole P-01 opened, landed with
  it as **P-04**: a marker-only quote collapses under stripping
  to the empty string and anchored against anything; after all
  stripping a quote must keep >= 8 characters and >= 3
  alphanumeric characters of content, else unanchored, reason
  "degenerate evidence". (Aether specified an alphanumeric
  *run* of >= 3; the run form failed the gate on round 4's
  genuine task-2 quotes — "d = r[0]", "x2 = r[1] * r[2]" — so
  the total-count form landed; see `score_v4._degenerate`.)
  Full gate re-run at landing: v3 PASS (101/101), rescore-v4
  PASS incl. Part F (gate figures rig-only, recorded), example PASS (1.000). No legacy score
  moved anywhere; gate-mode movements are the intended
  recoveries — variant A exclusion 0.281 → 0.031 (rep 1,
  27 → 3 of 96) and 0.267 → 0.040 (rep 2, 20 → 3 of 75).
  Full record: `UPGRADE-REPORT-2026-12-21.md`, P-03 + P-04
  section. P-05 candidate (Aether): the line-set fallback is
  order-blind — noted, not landed, not a blocker.
  **Round-2 supersession (21 Dec 2026, later the same day;
  Aether's round-2 ruling, Andy's tap — landed LOCALLY, push
  held at Andy's order; the remote stays at the P-03 + P-04
  commit `252ad199`):** the P-04 floor recorded above
  (>= 8 characters AND >= 3 alphanumeric characters) is
  SUPERSEDED. Its length arm excluded `any(`, a genuine quote
  of a call-shaped defect — the same failure shape as the run
  form's exclusion of "d = r[0]". The floor is now Aether's
  specification: a quote is degenerate iff it contains ZERO
  alphanumeric characters after all stripping and
  normalisation. `_degenerate` is renamed
  `score_v4.is_degenerate_quote` (public; `cert-board/
  board_score.py` imports it). A new thin-quote rule rides
  with it: a quote passing the floor but under 8 characters
  after stripping carries the named reason "too thin to
  identify a defect" on the filing — reported as its own
  category, never an exclusion. Gates re-ran green; no legacy
  figure moved; the one gate movement is the intended
  recovery (rep-1 variant A exclusion 0.031 → 0.021, the
  cert-hard-03 `"except:"` filing, now thin-flagged instead of
  degenerate-excluded; its task score unmoved). Full record:
  `UPGRADE-REPORT-2026-12-21.md`, round-2 section.
- **P-05 — Line-set fallback is order-blind: LANDED
  (hole sweep, 21 Dec 2026, Andy's order; LOCAL ONLY, push
  held — the remote stays at `252ad199`).** Aether's candidate
  from the P-03 landing, confirmed by probe: the per-line
  containment fallback was a set-membership test, so a quote
  whose lines appeared anywhere in the shown material in any
  order anchored (`"charlie delta\nalpha bravo"` against
  material lines in the opposite order), and one material line
  quoted twice anchored against a single occurrence. The
  fallback now requires the quote's lines to appear among the
  material lines in the same order (`score_v4._lines_in_order`;
  a subsequence — excerpting non-adjacent lines in order still
  anchors; reordering and repetition do not). Corpus-tested
  alone and combined with P-06: v3 PASS (101/101),
  rescore-v4 PASS incl. Part F, example PASS (1.000) (gate
  figures rig-only, recorded); recorded-board comparison shows
  no score, exclusion, thin or degenerate figure moving
  anywhere. Full record: `UPGRADE-REPORT-2026-12-21.md`,
  hole-sweep section.
- **P-06 — Marker stripping blurs code operators: LANDED
  (hole sweep, 21 Dec 2026, Andy's order; LOCAL ONLY, push
  held).** Found by the same sweep: P-01's `_strip_md` removed
  every asterisk, so a quote of `"total = price ** qty"`, or
  one dropping the operator entirely, anchored against
  material reading `"total = price * qty"` — operator-distinct
  code collapsed to the same stripped string. `_strip_md` now
  strips backticks and `**` pairs only; a lone `*` is content.
  Named trade-offs: a quote dropping single-asterisk italic
  emphasis no longer anchors (no recorded filing uses that
  shape; the failure is a reported phantom exclusion, not a
  silent anchor), and a quote dropping a `**` still anchors —
  bold and the power operator are the same characters,
  irreducible in this scheme. Gates and board: no figure moved
  anywhere (see P-05 record). Full record:
  `UPGRADE-REPORT-2026-12-21.md`, hole-sweep section.
- **P-07 — Presence measures the raw evidence; escape-dressing
  pads a thin quote past it: PROPOSED, not landed (hole sweep,
  21 Dec 2026).** `check_evidence.filing_problems` requires a
  verbatim quote of >= 8 characters, measured on the raw
  evidence string. P-03b's normalisation only shrinks a quote,
  so escape-dressing inflates the raw count without adding
  content: the evidence `"a\n\n\n\n"` (11 raw characters)
  passes presence, normalises to the single character `a`, and
  anchors against any material containing that letter. The
  filing IS thin-flagged ("too thin to identify a defect")
  under the round-2 rule, so the weakness is reported, not
  silent. Not landed in the sweep for two reasons: presence is
  `filing_problems`, imported unchanged by the scorer's
  design; and Aether's round-2 ruling is that thin quotes are
  scored normally and reported, never excluded — a floor on
  the stripped length inside the evidence check would
  re-open that ruling. Candidate fix, for Aether's next
  round: measure the presence length on the stripped quote as
  well as the raw one, or route sub-8 stripped quotes to the
  degenerate reason. Until landed, the thin count keeps the
  cost visible.
  **RESOLVED (round 4, 21 Dec 2026; Aether's ruling 1, Andy's
  tap — LANDED and pushed).** Aether's answer went further
  than both candidates: presence is the last rule still
  measuring the RAW string, and it was wrong in both
  directions — the escape-dressed one-letter quote passed and
  scored, while `any(` (raw 4) and `qty` failed presence and
  were excluded in gate mode though genuine. Her spec,
  landed: presence = non-empty and not a placeholder, NO
  length test (`check_evidence.filing_problems` — the
  "imported unchanged" seal on that module is broken by this
  edit, at Andy's explicit order, on her written ruling; she
  declined to sign the no-touch fallback); "not evidence at
  all" moves entirely into the degenerate rule, redefined as
  no alphanumeric run of >= 2 after stripping — implemented
  as the alphanumeric PROJECTION (fewer than 2 alphanumeric
  characters in total), the reading consistent with her own
  10-shape probe set, which requires `d = r[0]` (isolated
  single alphanumerics; projection "dr0") to anchor; the
  divergence from the literal wording is named in
  `score_v4.is_degenerate_quote` and the round-4 report
  section for her next round. Thin is re-based on the same
  floor (projection >= 2 AND stripped length < 8; reported,
  never excluded; mutually exclusive with degenerate by
  construction). Measured effect: zero NEW exclusions
  anywhere (her prediction, confirmed); but her corollary —
  that variant-a's three sub-8 `except:` filings "keep
  scoring" — was wrong for the two bare forms, which were
  presence-excluded in gate mode and are now RECOVERED
  (variant-a gate exclusion 0.021 -> 0.0, cert-hard-01/02
  scores 0.0 -> 0.125; rep-2 variant-a exclusion 0.040 ->
  0.0, the recovered filings landing as FPs there). Legacy
  paired diff byte-identical (+0.0868, p = 0.1422). Full
  record: `UPGRADE-REPORT-2026-12-21.md`, round-4 section.
- **P-08 — board_score thin-flagged presence-failed filings in
  legacy mode, diverging from score_v4: LANDED (hole sweep 2,
  21 Dec 2026, Andy's order).** The round-2 thin rule is
  implemented twice: `score_v4.evaluate_filing` computes the
  thin annotation only for a filing that has passed presence
  (presence problems return before the thin check), while
  `cert-board/board_score.py` counted it under
  `(not problems or legacy)` — so in legacy mode a filing that
  failed presence (e.g. no line, evidence stripping to a thin
  quote) was thin-flagged on the cert board but never on a rig
  run: the same rule, two counts. Probe before: a presence-
  failed thin filing scored thin_filings 1 by board_score
  legacy, thin None by evaluate_filing. The annotation now
  requires the filing to have passed presence in both scorers
  (`presence_problems` is captured before the degenerate /
  phantom branches reassign `problems`). Board effect, named:
  legacy thin counts on the recorded board fell where the
  flagged filings were presence-failed — rep-1 variant-a
  3 → 1 (cert-hard-01/02, both "no verbatim evidence quote";
  the surviving flag is cert-hard-03's anchored thin filing),
  rep-2 variant-a 3 → 0 (cert-hard-01/02/03, all presence-
  failed) — and now agree with the gate-mode counts. No score,
  exclusion or degenerate figure moved anywhere. Full record:
  `UPGRADE-REPORT-2026-12-21.md`, hole-sweep-2 section.
- **P-09 — A non-dict item in a raw list crashed both scorers:
  LANDED (hole sweep 2, 21 Dec 2026, Andy's order).** The raws
  are model outputs; a file that parses as a JSON list but
  contains a non-dict item (a stray string) was neither
  parse_failed nor handled — `board_score` died with
  `AttributeError: 'str' object has no attribute 'get'` inside
  `filing_problems`, and `score_v4` died with
  `TypeError: 'str' object does not support item assignment`
  at the `_axis_pass` assignment, in both cases killing the
  whole run with no output. Both scorers now treat such a
  file/axis as `parse_failed`, the rig's existing recorded
  status for unusable raws: board_score asserts every item is
  a dict alongside the existing list assertion; score_v4
  guards in `score_run`, on its own side of v3's
  `load_findings` (imported unchanged). Probes after: no
  crash; the axis/file reports parse_failed (score_v4
  parse_failures 1). No recorded set contains a non-dict
  filing (every recorded run completed), and the gate re-run
  + board comparison at landing show no score moving. Full
  record: `UPGRADE-REPORT-2026-12-21.md`, hole-sweep-2
  section.
  **COMPLETED (round 4, 21 Dec 2026; Aether's ruling 3,
  Andy's tap — LANDED and pushed).** Aether measured what the
  sweep-2 form still did: a clean task whose raw list held one
  valid filing and one bare string reported `parse_failed`,
  0 filings received, score 1.0 — and `CALL FAILED` on a clean
  task also scored 1.0. Parse status was score-bearing; that
  is now impossible. Landed, her spec, in
  `cert-board/board_score.py` (and the same shape in
  score_v4's rig parse path): a raw list keeps its dict
  filings, drops ONLY the malformed (non-dict) items, counts
  them as a reported category `malformed_items: n` (per task
  and board-wide), and takes status `parse_partial`;
  denominators are items RECEIVED, malformed included. A file
  that yields nothing scoreable — CALL FAILED, unparseable,
  not a list, or all-malformed — is `not_scored`: score null,
  excluded from the board mean. The old `parse_failed` /
  `call_failed` task statuses are retired in board_score.
  One interpretation, named for her next round: her "empty" is
  read as an empty or contentless FILE; a valid empty list
  (`[]`) is a reviewer's genuine zero-filing answer — the
  board's clean tasks are scored on exactly that basis, and
  the rep-averaged analysis she reproduced rests on those
  scores — so `[]` stays status `ok` and scored. Probes (all
  pass post-landing; pre-landing they reproduce her
  measurements): clean task + one valid FP filing + one bare
  string -> parse_partial, score 0.75, malformed_items 1,
  filings_received 2; clean task + only a bare string ->
  not_scored, null; CALL FAILED on a clean task -> not_scored
  (was 1.0); truncated JSON on a clean task -> not_scored
  (was parse_failed, 1.0); board mean computed over scored
  tasks only. Recorded effect: rep2/variant-a's three
  truncated-JSON tasks (cert-smells-02/03/05) move
  parse_failed -> not_scored, and board_score's own mean for
  that run moves 0.229 -> 0.239 (72 -> 69 scored tasks); no
  recorded raw anywhere contains a malformed item (verified by
  scan), so the drop-and-count changed no recorded filing set.
  `malformed_items` is on the protocol's required report line.
  Full record: `UPGRADE-REPORT-2026-12-21.md`, round-4 section.
- **P-10 — one shared material resolver (Aether's round-4
  ruling 2a — LANDED and pushed, 21 Dec 2026)**
  (`shown_material.py`, new; imported by `score_v4.py` and
  `cert-board/board_score.py`): the two scorers resolved the
  shown material by different rules — board_score read
  `prompts/<task>.txt`; score_v4 read
  `prompts/<task>-<axis>.txt` with a parent-dir fallback — so
  the same filing could be not_verifiable in one scorer and
  phantom (excluded) in the other. One resolver now serves
  both, with a single fixed search order: (1)
  `<run_dir>/prompts/<task>-<axis>.txt`, (2)
  `<run_dir>/prompts/<task>.txt`, (3)
  `<run_dir.parent>/prompts/<task>-<axis>.txt`, (4)
  `<run_dir.parent>/prompts/<task>.txt`. The winning file is
  recorded in each scorer's output (score_v4 per task as
  `material_sources`, board_score per task as
  `material_source`). Aether's demonstrated case — only
  `<task>.txt` present — now resolves identically in both
  scorers (score_v4 `verified`, was `not_verifiable`). On
  every recorded run, material-locatability verdicts agree
  between the scorers. Full record:
  `UPGRADE-REPORT-2026-12-21.md`, round-4 section.
- **P-11 — one shared run-dir contract (Aether's round-4
  ruling 2b — LANDED and pushed, 21 Dec 2026)**
  (`score_v4.py`): the scorers also iterated different task /
  filing universes — score_v4 walked v3's rig tasks over
  `<task>-<axis>.txt` raws while board_score walked the board
  manifest over `<task>.txt` raws, so on
  `cert-board/runs/variant-a` the board scored 96 filings and
  score_v4 scored 0. The contract is now defined once: a run
  dir is in the cert-board layout when `raw/` holds
  `<task>.txt` files with `prompts/<task>.txt` material, and
  in the rig layout when `raw/` holds `<task>-<axis>.txt`
  files with `prompts/<task>-<axis>.txt` material.
  `score_v4.score_run` detects the board layout and processes
  it through the same evidence gate (`score_board_run`:
  `evaluate_filing` per filing over the board's task universe
  — the board/ task dirs, 72, including the 8 cert-clean
  tasks the manifest does not carry). Acceptance, measured:
  on variant-a both scorers process the same 96 filings in
  both modes, with filing-grain agreement on unanchored
  verdicts (task + defect + reasons + action), thin flags,
  and anchored counts — and the same agreement holds on
  variant-b (113 filings) and rep2/variant-a (75 filings);
  rep3/variant-a's raw dir is empty (cap-blocked rep), both
  scorers process 0. Ground truth is NOT unified — manifest
  keywords vs v3 matchers, by design — so a board mean and a
  v4 score are not comparable numbers; the protocol now says
  so where the claims live (test-protocol.md). Her block on
  the claim "both scorers agree" is lifted at filing grain on
  the shared contract, and not made at score grain. Rig run
  dirs score under score_v4 exactly as recorded (v4 gate
  Parts A–D pin this). Full record:
  `UPGRADE-REPORT-2026-12-21.md`, round-4 section.
- **P-12 — zero-content lines never match (Aether's round-4
  ruling 4 — LANDED and pushed, 21 Dec 2026)**
  (`score_v4.py`, `_quote_matches` / `quote_in_shown`): in
  the per-line fallback, lines that strip to zero content
  (marker-only lines: `---`, `***`, ` ``` `) are filtered from
  BOTH the quote's and the material's line lists before the
  in-order comparison, so a marker-only quote line can never
  match a different marker-only material line. Aether's
  reasoning is the landing standard: the seam moved no score
  only because the degenerate gate stops a marker-only quote
  first — "a rule that only holds because another rule holds
  is the same seam as P-04 and P-08". Deliberate consequence,
  named: a genuine multi-line quote carrying an internal
  marker-only line now anchors on its content lines in order
  (the marker line is ignored on both sides), where before
  the marker line itself had to be found in the material.
  Recorded-board comparison: no recorded filing's verdict
  changed. Full record: `UPGRADE-REPORT-2026-12-21.md`,
  round-4 section.
- **Floor supersession — the ≥1 ruling (Aether's round-5
  review; LANDED locally 21 Dec 2026 at Andy's order, final
  pass; NOT pushed — push held for Andy's word)**
  (`score_v4.py`, `is_degenerate_quote` /
  `is_thin_quote`): the round-4 landing implemented the
  degenerate floor as an alphanumeric projection of ≥ 2.
  Aether installed that build as her 1.2.2 (clean replace at
  `0dbfb8e6`), re-ran her own selftest (75/75) and the
  bundled example (PASS, 1.000 — separate measurements, not
  merged), added an exclusion audit (variant-a: 96 filings,
  0 exclusions under the ≥2 floor; positive control fires),
  and named the one remaining divergence: "their build
  implements alnum total >= 2; my ruling said >= 1. The
  residual is a single character symbol quote. Named, not
  patched, because the ruling is mine and theirs is
  shipped." Andy ordered it patched. The floor is now:
  degenerate iff the projection is EMPTY; thin iff
  projection ≥ 1 AND stripped length < 8. **Tension named
  for her correction:** her round-4 probe list required
  padded and bare one-letter quotes DEGENERATE, and her
  round-4 text warned a padded single character must not
  buy defect credit; the round-5 statement supersedes both
  on this shape. Under ≥ 1 her exclusion audit's positive
  control no longer fires as an exclusion — a one-character
  quote verbatim in the material anchors, thin-flagged.
  Corpus cost: zero recorded filings (board or rig) carry
  a projection of exactly 1; the recorded-board comparison
  moved zero fields. Full record:
  `UPGRADE-REPORT-2026-12-21.md`, final-pass section.
- **P-13 — contentless prompts files win the resolver
  (LANDED locally 21 Dec 2026, final pass)**
  (`shown_material.py`): the shared resolver returned the
  first EXISTING candidate; an empty or whitespace-only
  prompts file beat real material at a later candidate and
  returned "" as the material, judging every filing for
  the task phantom (gate-excluded) where a missing file
  yields not_verifiable (anchored). Fix: candidates with
  no content are skipped; all-contentless means not
  locatable, the missing-file outcome. No recorded prompts
  file is empty or whitespace-only; no recorded figure
  moves. Full record: final-pass section.
- **P-14 — evidence placeholder set collides with code
  tokens (LANDED locally 21 Dec 2026, final pass)**
  (`check_evidence.py`, `filing_problems`): whole-evidence
  quotes of "None", "null" or "TODO" presence-failed as
  "no verbatim evidence quote" even when verbatim in the
  shown material — the placeholder test judging the
  quote's words, the last presence arm doing so after
  round 4 removed the length arm. Fix: the evidence test
  uses EVIDENCE_PLACEHOLDERS (the full set minus those
  three code tokens; the phantom check arbitrates them);
  the line test keeps the full PLACEHOLDERS; a non-string
  evidence value is not a verbatim quote (a JSON null
  previously rode str() into the string "None" and
  collided from the other side; numeric evidence passed
  presence outright). No recorded filing carries
  placeholder-shaped or non-string evidence. Full record:
  final-pass section.
- **P-15 — standalone checker kept the P-09 crash (LANDED
  locally 21 Dec 2026, final pass)** (`check_evidence.py`):
  the module's CLI iterated raw lists straight into
  `filing_problems` and died with AttributeError on a
  non-dict item — the crash ruling 3 removed from both
  scorers, surviving in the third consumer. Fix:
  `filing_problems` returns ["malformed filing (not an
  object)"] for a non-dict, and the CLI labels it
  `<malformed>` and counts it unanchored (exit 1, a report
  instead of a traceback). Full record: final-pass section.
- **P-16 — stray file reroutes a rig run (LANDED locally
  21 Dec 2026, final pass)** (`score_v4.py`,
  `_board_layout`): layout detection read "board iff ANY
  raw stem lacks an axis suffix", so one stray file in a
  rig raw dir silently routed the whole run through the
  board contract. Fix: an axis-suffixed stem anywhere in
  raw/ decides for the rig (v3's writer always emits it);
  board layout requires raw files and no axis marker.
  Named residual: a board dir whose every task name ended
  in -spec/-standards would still read as rig — stems
  alone cannot separate the formats at that edge, and no
  recorded dir sits near either edge. Full record:
  final-pass section.
- **P-17 — rig-path denominators excluded malformed items
  (LANDED locally 21 Dec 2026, final pass)**
  (`score_v4.py`, `score_run`): both board paths count
  malformed items as received (ruling 3's denominator
  rule); the rig path dropped them before counting, so
  the same raw reported different rate denominators by
  layout path. Fix: the rig axis loop adds the malformed
  count to `received` and `total_filings`. No recorded
  rig raw contains a non-dict item; no recorded figure
  moves. Full record: final-pass section.
- **P-18 — quote_in_shown lacked a deprefix-only candidate
  (LANDED locally 21 Dec 2026, hole sweep 4)**
  (`score_v4.py`, `quote_in_shown`): the candidate set
  {raw, _normalise_quote} could not anchor a quote that
  carries BOTH a literal \n sequence and diff-prefixed
  lines — _normalise_quote unescapes before deprefixing,
  the material is deprefixed but never unescaped, and
  the raw form keeps prefixes the material lost. Found
  by seeded invariant fuzzing (verbatim containment:
  7 of 14,163 planted cases, seed 20261221; smallest
  repro: '-(->\n42' against itself). Fix: a third
  candidate, _deprefix(str(quote)) — P-03a's symmetry
  without P-03b's unescape — tried last, skipped when
  it duplicates an earlier candidate. Post-patch fuzz:
  0 violations on two seeds; recorded board unmoved.
  Full record: sweep-4 section.
- **P-19 — the shared resolver trusted paths and
  filesystem (LANDED locally 21 Dec 2026, hole sweep 4)**
  (`shown_material.py`): task strings built candidates
  outside the prompts dirs ("../secret" read the
  run-level file; "../../secret" read clean outside
  the run; "sub/hidden" read a subdir), a symlink
  inside prompts/ pointing outside was followed, a
  DIRECTORY candidate raised IsADirectoryError out of
  the gate, a FIFO candidate hung read_text() forever,
  invalid UTF-8 raised UnicodeDecodeError, and a
  300-char task name raised OSError. Fix: a candidate
  wins only as a regular file whose resolved parent is
  exactly its base's resolved prompts dir; reads are
  guarded (OSError/RuntimeError skip; errors="replace").
  Note: the fix's first form (resolved parent vs the
  candidate's own literal parent) failed its re-probe
  — "prompts/.." resolves to the run dir — and was
  corrected before landing; the failed form is
  recorded in the sweep-4 section. No recorded
  candidate is affected. Full record: sweep-4 section.
- **P-20 — raw-file reading unguarded in all three
  scoring paths (LANDED locally 21 Dec 2026, hole
  sweep 4)** (`cert-board/board_score.py`,
  `score_v4.py`): a raw path that is a directory
  raised IsADirectoryError and an invalid-UTF-8 raw
  raised UnicodeDecodeError in board_score,
  score_board_run and the rig path (via v3's
  load_findings, imported unchanged). Fix: board
  paths gate on is_file (directory/FIFO → "not_run")
  and decode with errors="replace"; score_run wraps
  load_findings in (OSError, UnicodeDecodeError) →
  "parse_failed". v3 itself is not edited. Full
  record: sweep-4 section.
- **P-21 — check_evidence CLI file-level tracebacks
  (LANDED locally 21 Dec 2026, hole sweep 4)**
  (`check_evidence.py`, `main`): P-15 fixed the
  item level; at file level a missing file, invalid
  JSON, an empty file, a BOM, or a valid-JSON
  non-list still ended the CLI in a traceback. Fix:
  per-file catch of (OSError, UnicodeDecodeError,
  JSONDecodeError, AssertionError) → a clean ERROR
  line on stderr, the file counted, remaining files
  still checked, exit 1. Full record: sweep-4
  section.
- **P-22 — _deprefix(None) raised AttributeError
  (LANDED locally 21 Dec 2026, hole sweep 4)**
  (`score_v4.py`): quote_in_shown(q, None) died on
  None.splitlines() while _collapse already tolerates
  None. Fix: _deprefix returns "" for None, mirroring
  _collapse. No in-repo caller passes None (both call
  sites guard), so no verdict changes; the public
  function's input domain stops raising. Full
  record: sweep-4 section.
- **P-23 — auxiliary loaders' file intake still
  unguarded (LANDED locally 22 Dec 2026, security-scan
  follow-up)** (`vote.py`, `score_v3.py` load_findings,
  `check_brief.py`): the 21 Dec security scan (rows
  14/15) found the P-19/P-20/P-21 species surviving in
  the three loaders the hole sweeps had not covered —
  unguarded read_text()/json.loads in vote.py's main,
  v3's load_findings (P-20 wrapped its calls from
  score_v4 instead of editing v3), and check_brief's
  brief/baseline reads. Missing, directory, FIFO,
  invalid-UTF-8 and malformed inputs tracebacked (or,
  on a FIFO, hung). Fix, in each file's own
  conventions: vote.py refuses a non-regular file
  before reading and reports every file-level failure
  as a clean ERROR on stderr, exit 1 (a bad rep aborts
  the vote — every rep is needed); load_findings now
  produces exactly the outcomes the score_v4 wrap
  already imposed (missing → "not_run"; existing
  non-regular or unreadable/invalid-UTF-8 →
  "parse_failed", refused before any read); check_brief
  refuses a non-regular brief per brief (ERROR, that
  brief fails, the batch continues) and its baseline
  gate asks is_file() (existing exit-2 error). No
  valid-input behaviour changes; v3 gate 101/101 and
  the rescore-v4 gate (parts A–F) both PASS after the
  change. Full record:
  ~/workspace/security/skill-optimizer-patch-rows14-15-2026-12-22.md.
  LOCAL ONLY — not pushed; push awaits Andy's tap.
- **Design note (hole sweep 4, NOT a patch) —
  normalisation is depth-1 and not idempotent.**
  Seeded fuzz: _stripped_quote changes under a second
  application on 425 of 20,000 quotes (families:
  deprefix depth, unwrap depth, cross-stage
  exposure); quote_in_shown verdicts differ for a
  pre-normalised quote on 3 of 20,000 pairs, all in
  the lenient direction, and no caller pre-normalises.
  The depth-1 forms are the reviewed spec (P-03a's
  one-pass symmetry; P-03b's "one wrapping quote
  pair"). A fixed-point normaliser is a spec change
  for Aether's layer, recorded here with counts
  rather than landed unilaterally. Full record:
  sweep-4 section, angle 1(b).
- **Rejected candidate (universality programme item 2,
  21 Dec 2026) — file-section scope for the TEXT adapter.**
  Measured in the rig before any landing (deliverable:
  `universality-impl/scope-measurement.md`): of 261 recorded
  filings that reach the anchor test, file-section scope
  flips 64 (24.5%) from verified to phantom — every one
  class (i), evidence legitimately in the material's
  preamble (spec/brief block), which is the citation form
  the briefs' EVIDENCE RULE demands for missing-behaviour
  defects. The scope would manufacture phantoms out of the
  exact filings the protocol asks for. Rejected for text;
  the text relation's scope is stated as whole-material in
  `verdict_core`'s TEXT_ANCHOR_RELATION. Span scope remains
  the design for the TRACE adapter (addendum §7.3), where
  steps are individually addressed and the preamble
  interleaving does not exist. Caveat recorded with the
  measurement: the corpus holds no recorded phantoms and
  every material has exactly one diff section, so the
  measurement cannot show whole-material scope catching a
  cross-file phantom — the choice is evidence-based for
  the false-positive direction and unproven for the other.
