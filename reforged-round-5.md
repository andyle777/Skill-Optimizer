# Reforged Round 5 — final confirmation round

Run 15 Dec 2026, at Andy's direct order ("one more test and just
any patches and hot fixes for this once you go through the last
round"), with his routing ruling repeated: **zero Groq calls** —
all 36 reviewer passes ran on own tokens. Same 6-task scoreboard
(cached ground truth, tasks/*/expected.md — never re-derived),
live pruned code-review skill (SKILL.md 5,192 bytes +
references/smell-baseline.md). Scorer: canonical `score_v4.py` in
**gate mode** (D-03) — the first round scored canonically through
the evidence gate rather than alongside it. No hand adjustments
(R-02). Denominator throughout: 6 tasks, 11 expected findings,
12 passes × 3 reps = 36 reviewer passes.

**What this round was for:** not a new mechanism — a confirmation
that the finished regime (Lens B class rule + D-01 evidence rule +
majority vote with abstain + scorer v4's evidence gate) reproduces
round 4's result when run again unchanged, and a standing offer to
hotfix any rig defect the run exposed. It exposed none (§6).

Noise caveat, attached to every figure below per protocol: the
missing-vs-wrong class boundary is a known ±0.5-credit-per-affected-
finding noise source on all routes. This round, exactly one
finding's credit turned on that boundary — task 1's Spec filing,
the same finding as round 4 (§2).

## 1. Execution — clean, single attempt

- **Prompts built fresh** from the current `groq-run/run_groq.py`
  construction (12 files, `reforged-round-5/prompts/`). Diff vs
  round 4's prompts, verified file by file with `cmp`: **all 12
  prompts byte-identical.** The one downstream change since round 4
  — vote.py's D-03 edit, making aggregate representatives carry
  `line`/`evidence` — touches aggregation output only, not prompt
  construction; verified, not assumed.
- **Pre-flight (check_brief.py):** all 6 Standards prompts PASS,
  12/12 smell entries in full; log at
  `reforged-round-5/preflight-log.txt`.
- **Reviewers:** 36 fresh-context sub-agent passes (3 independent
  reps per pass, identical prompt per rep). All 36 returned clean
  JSON in the brief's format on the first attempt — **parse
  failures 0 of 36**, no retries, no hand-fixes. 40 filings in
  total (round 4: 38).
- **Groq calls: 0.** No Groq runner was started; the round's only
  scripts are the prompt build, `vote.py`, `score_v4.py`,
  `check_evidence.py`, and the v4 regression-gate re-run (§6).

## 2. Scores (scorer v4, gate mode, no hand adjustments)

Per-task: the **voted** score (the round's result) beside the
single-run scores and their mean.

| Task | Voted TP / FP | **Voted score** | Rep scores | Single-run mean | R4 voted |
|---|---|---|---|---|---|
| 1 builtin-dispatch | 1.5 / 2, FP 0 | **0.750** | 1.000 / 0.750 / 0.750 | 0.833 | 0.750 |
| 2 baseline-smells | 3.0 / 3, FP 0 | **1.000** | 0.750 / 1.000 / 1.000 | 0.917 | 1.000 |
| 3 spec-missing-creep | 3.0 / 3, FP 1 | **0.750** | 0.750 / 0.750 / 0.500 | 0.667 | 0.750 |
| 4 spec-wrong | 2.0 / 2, FP 0 | **1.000** | 1.000 / 1.000 / 1.000 | 1.000 | 1.000 |
| 5 clean-suppression | 0 expected, FP 0 | **1.000** | 1.000 / 1.000 / 1.000 | 1.000 | 1.000 |
| 6 tooling-skip | 1.0 / 1, FP 0 | **1.000** | 1.000 / 1.000 / 1.000 | 1.000 | 1.000 |

**Voted board mean: 0.917** (5.500 ÷ 6) — identical to round 4's
voted board. Single-run board means: 0.917 / 0.917 / 0.875 —
**single-run mean 0.903**, also identical to round 4's. Guard floor
0.862 (90% of the 0.958 baseline): **the voted board clears the
floor by 0.055**, and so does the single-run mean (by 0.041).
Duplicates absorbed: 1 (task-2 Standards rep 1 filed Mysterious
Name twice, for the `d` and `x2` instances; absorbed by the
scorer, counted once by the vote — the same within-rep duplicate
as round 4).

Notes on the two sub-1.000 tasks — both are round 4's two, with
the same mechanisms:

- **Task 1 (0.750) — the class boundary, no longer unanimous.**
  Standards: the planted hard violation at full credit in all
  three reps. Spec: the defect filed in all three reps, but the
  class split — rep 1 classed it **"wrong"** (the GT class; its
  detail argues the dispatch runs and its errors escape), reps 2–3
  classed it **"missing"** (no conversion code exists at all).
  Single-run Spec axis scores: 1.0 / 0.5 / 0.5. The vote took the
  modal class, "missing" (2 of 3), so the aggregate scores the
  same half credit as round 4's unanimous reading — while the
  task's single-run mean rose from 0.750 to 0.833. Recorded
  plainly: this is the protocol's noise term on one finding, the
  interpretive split the framework already names, and the vote
  behaving exactly as specified (majority class wins). It is
  reviewer behaviour, not a rig defect, and per this round's
  hotfix rule it is reported, not patched.
- **Task 3 (0.750) — one systematic FP, one abstention.** The Spec
  pass was perfect in all three reps (3.0/3, classes exact). The
  Standards loss is again "Divergent Change" on export.py —
  filed 3/3, kept by the vote, now systematic across two
  full-regime rounds on the own-token route. "Speculative
  Generality" was filed by 1 of 3 reps (rep 3, whose single-run
  task score is 0.500) and **abstained** by the vote — the same
  abstention as round 4, which is why the voted 0.750 beats the
  single-run mean 0.667 for the task.

Task 2 carries the round's other vote event: rep 1 filed a
one-off "Primitive Obsession" (1/3) alongside the three planted
smells — **abstained** by the vote, so the voted task score is
1.000 against a single-run mean of 0.917. Task 4 was perfect in
every rep on both axes (both Spec defects classed "wrong" 3/3 —
the class rule holding on its home task for the third consecutive
round). Tasks 5 and 6 were clean: task 5 produced zero filings in
all six passes (the "missing import" hallucination class absent
again), task 6's hard violation was caught 3/3 with the two
tooling traps skipped in every rep.

## 3. Vote detail (vote.py, per pass)

12 identities kept, 2 abstained, across 12 passes:

- Kept at 3/3 with unanimous class: task-1 Standards (hard),
  task-2 Standards ×3 (Duplicated Code, Mysterious Name — 5
  filings over 3 reps including the within-rep duplicate —
  Message Chains), task-3 Standards "Divergent Change",
  task-3 Spec ×3 (header "missing", dates "missing", notify
  "creep"), task-4 Spec ×2 (threshold "wrong", ceil "wrong"),
  task-6 Standards (hard).
- Kept at 3/3 with a split class: task-1 Spec — class votes
  "wrong" ×1, "missing" ×2; modal class "missing" (see §2).
- **Abstained: task-2 Standards "Primitive Obsession" (1 of 3
  reps) and task-3 Standards "Speculative Generality" (1 of 3
  reps).** Both go to a full-model look under the design rather
  than scoring as noise; recorded here, not actioned inside the
  round.
- All other passes filed nothing in any rep (task-2 Spec, task-4
  Standards, task-5 both axes, task-6 Spec): kept 0, abstain 0.

Net vote effect on the board: +0.014 over the single-run mean
(0.917 vs 0.903) — the identical net effect to round 4, from the
same shape: two one-off filings abstained, one systematic filing
kept, one split class resolved to its majority. The reps agreed
almost everywhere, so there was little random error to remove;
the vote's value this round is the two abstentions, not the mean.

## 4. Evidence check (scorer v4 gate mode, live)

- `check_evidence.py` over all 36 raw outputs: **40 filings
  checked, 40 anchored, 0 unanchored** (exit 0; log at
  `reforged-round-5/evidence-check-log.txt`).
- **Gate mode as the canonical path:** all four scored dirs
  (rep1, rep2, rep3, voted) were scored with `score_v4.py` in
  gate mode. Every dir reports phantom check **"verified"** and
  **0 unanchored filings** — no filing was excluded by the gate,
  because none needed to be: every filing's evidence quote was
  verified present in the material its reviewer was shown
  (**0 phantom-shape filings of 40**). The vote's aggregates
  carried `line`/`evidence` through (the D-03 vote.py fix), so
  the voted dir passed the gate on its own filings, not on a
  legacy-mode pass.
- The recorded hallucination shape (task-5 Spec "missing import"
  for unseen code) **did not recur**: task 5 produced zero
  filings in all six of its passes, for the second consecutive
  round under the evidence rule.

## 5. Gate verdict (harvested gate rule, with its N-limit)

- Board gate: **PASS** — voted 0.917 vs floor 0.862, margin
  +0.055; the single-run mean (0.903) also clears it. No rollback
  question arises; no candidate edit was on the table.
- Per-task no-regression clause (vs round 4's recorded per-task
  voted scores): **does not fire.** All six tasks are identical
  to round 4 (deltas 0.000 across the board) — no task dropped at
  all, let alone by more than the noise term.
- **N-limit, as required:** this board is 6 tasks / 11 findings.
  The floor margin (+0.055 of the mean) is smaller than one
  task-scale event (a single finding's full-to-zero swing on a
  2-finding task moves the mean by 0.083). Two consecutive
  full-regime rounds reproducing the same voted board (0.917 /
  0.917) and the same single-run mean (0.903 / 0.903) strengthen
  the smoke-test verdict — the regime is stable and functioning —
  but at this N it remains a smoke test, not certification.
  Certification remains with the grown paired board proposed in
  the fix-method audit.

## 6. Hotfix ledger — none required, none applied

The round's hotfix rule covered defects in the rig (scorer, vote,
briefs, checkers). None surfaced:

- Prompt construction unchanged — all 12 prompts byte-identical
  to round 4 (cmp-verified, §1); pre-flight PASS 12/12 ×6.
- vote.py's D-03 representative fix held live: aggregates reached
  gate mode fully cited, 0 exclusions (§4).
- score_v4.py's regression gate was re-run after the round
  (`rescore-v4/run_gate.py`): **PASS, 0 failures** (rig-only, recorded) — all legacy
  sets, the 30 probe repeats, and round 4's rep/voted dirs
  reproduce their recorded figures; round 4's recorded scores did
  not move.
- Reviewer-behaviour findings (the task-1 class split, the
  task-3 systematic FP, two abstained one-offs) are not hotfix
  targets under the rule and were not patched mid-round.

One record discrepancy noted, not edited: round 4's accounting
table prints a sent-words total of 22,086, but its per-pass rows
sum to 20,082 — which is also this round's exact total on
identical prompts. The per-pass figures agree across both rounds;
only round 4's total row is misstated. Historical reports stand
unedited; the correction is recorded here and in the buffer.

## 7. Accounting (per-pass; protocol format)

Own tokens (words sent = prompt words × 3 reps; received = raw
output words):

| Pass | Sent | Received |
|---|---|---|
| task-1 standards | 2,181 | 115 |
| task-1 spec | 1,320 | 192 |
| task-2 standards | 2,175 | 447 |
| task-2 spec | 1,317 | 3 |
| task-3 standards | 2,082 | 142 |
| task-3 spec | 1,293 | 415 |
| task-4 standards | 1,995 | 3 |
| task-4 spec | 1,188 | 288 |
| task-5 standards | 2,067 | 3 |
| task-5 spec | 1,092 | 3 |
| task-6 standards | 2,166 | 107 |
| task-6 spec | 1,206 | 3 |
| **Total** | **20,082** | **1,721** |

Groq: **0 calls, 0 tokens** (Andy's routing ruling). No other
external calls. Artefacts: `reforged-round-5/` (build script,
prompts, preflight log, 36 raw outputs, rep1/rep2/rep3 and voted
run dirs with their `scores-rescore-v4.json`, `votes/` summaries,
evidence-check log).

## 8. Close-out — the variant's final state after Round 5

Two consecutive full-regime rounds (4 and 5) reproduce the same
board — voted 0.917 against a 0.862 floor, single-run mean
0.903 — with zero parse failures, zero phantom filings, and
every filing evidence-anchored. The build phase is complete.
Every mechanism and its proof status:

- **Warm-start pruning with the accuracy guard** (floor 90%,
  declared non-universal, repeat-before-rollback) — proven from
  the small trial onward; the pruned skill (6,706 → 5,192 bytes,
  −22.6%) has passed every board since, rounds 1–5.
- **Lens B decisive class rule** (attempted-but-wrong is "wrong",
  never "missing") — proven: 0 slips in 8 patched-brief probe
  runs; task 4 at full credit in every rep of rounds 3–5. Its
  one residual is a genuine interpretive split on task 1
  (absent-conversion "missing" vs attempted-behaviour "wrong"),
  which is a framework question for Andy, not a defect.
- **Scorer v4 with the evidence gate** (D-02/D-03 lineage:
  widened matchers, built-in duplicate absorption, gate mode
  excluding unanchored or phantom-quote filings before matching,
  legacy mode preserving history) — proven: the 60-check
  regression gate passed at adoption and re-ran clean after this
  round; rounds 4–5 scored identically under v3 and v4 because
  no filing triggered the gate.
- **Evidence-anchored briefs** (D-01a: file + line + verbatim
  quote required; findings about unseen code unfileable) —
  proven live twice: 38/38 anchored (round 4), 40/40 anchored
  (round 5), 0 phantom-shape filings in either round; the
  task-5 "missing import" hallucination class has not recurred
  since the rule landed.
- **Majority vote + abstain** (D-01b, vote.py) — proven live
  twice: net board effect +0.014 in both rounds, from abstaining
  one-off filings (Speculative Generality ×2 rounds, Primitive
  Obsession ×1) and resolving split classes by majority; its
  stated limit also confirmed live — a systematic FP filed 3/3
  (task 3 "Divergent Change") is kept, as designed.
- **Reference-integrity pre-flight** (check_brief.py) — PASS
  12/12 on every Standards brief of every round since adoption.
- **Hybrid routing** (own tokens for smell-heavy and suppression
  passes; paced Groq for grunt passes) — proven in rounds 1–3
  and the probes; rounds 4–5 ran all-own-tokens under Andy's
  ruling, Groq reserved for other work.
- **Rejected-edit buffer + bounded-edit discipline** — in force
  throughout; this round added no rejections and needed no
  hotfix, which is itself the confirmation result.
- **Honest ledger discipline** (scores carry the noise term;
  costs in words/bytes; no invented token figures) — held in
  every report, including this one.

**Gate verdict for the round and the build: PASS.** The variant
is finished, not failure-prone on any exercised path, and its
measurement apparatus now counts what reviewers actually earn.

**Open items that remain, by design (not defects):**

1. **The release gate's token criterion** — true token-level
   savings remain unmeasured (no tokenizer in this environment;
   the live ledger stands at 1 entry). It fills by *using* the
   skill, not by more test rounds; until it does, the relay gate
   Andy set stays shut on that criterion.
2. **Andy's proof-event review** — the whole trial series stays
   SEALED until Andy reviews this record and calls it a proof
   event.
3. **Andy's repo creation and rename** — he will create the
   GitHub repo himself under a new name of his choosing; the
   variant ships as his own tool, sharing with the original paper
   only the problem statement. Nothing in this rig blocks it.
4. **The grown paired certification board** (300–500 findings,
   fix-method audit issue 3) — designed, not built; it is the
   instrument that would turn this board's smoke-test verdicts
   into certification, if Andy ever wants release-grade evidence
   beyond two reproducing rounds.
5. **Two named reviewer-behaviour residuals** — task 3's
   systematic "Divergent Change" FP and task 1's class-boundary
   split — recorded for Andy as brief/framework questions;
   neither is a rig defect and neither blocks the close-out.

Status remains SEALED until reviewed with Andy.
