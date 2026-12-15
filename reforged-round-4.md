# Reforged Round 4 — first live board under the full D-01 regime

Run 15 Dec 2026, at Andy's direct order, with his routing amendment:
**zero Groq calls** — Groq ruled out of this round over its false
positives and reserved for other work. All 36 reviewer passes ran on
own tokens. Same 6-task scoreboard (cached ground truth,
tasks/*/expected.md — never re-derived), live pruned code-review
skill (SKILL.md 5,192 bytes + references/smell-baseline.md). Scorer:
canonical `score_v3.py`, no hand adjustments (R-02). Denominator
throughout: 6 tasks, 11 expected findings, 12 passes × 3 reps = 36
reviewer passes.

**What is new in this round:** the first live exercise of D-01 as a
system — briefs carrying the Lens B class rule AND the D-01 evidence
rule, every pass run 3× and aggregated by `vote.py` (strict majority
kept with modal class; non-majority → abstain), the aggregated result
scored canonically, and `check_evidence.py` run over every raw
output. Each individual rep was also scored, so the voted result is
reported alongside the single-run mean it is compared against.

Noise caveat, attached to every figure below per protocol: the
missing-vs-wrong class boundary is a known ±0.5-credit-per-affected-
finding noise source on all routes. This round, exactly one finding's
credit turned on that boundary — task 1's Spec filing (see §2).

## 1. Execution — clean, single attempt

- **Prompts built fresh** from the current `groq-run/run_groq.py`
  construction (12 files, `reforged-round-4/prompts/`). Diff vs
  round 3's prompts, verified file by file: every Spec prompt differs
  by exactly the appended EVIDENCE RULE block in the brief line plus
  the `line`/`evidence` fields in the finding-object format (the
  class rule is unchanged, already present in round 3); every
  Standards prompt differs by the smell-naming sentence ("For every
  smell filing, name the smell-baseline entry…") plus the EVIDENCE
  RULE block, and the same two finding-object fields. Nothing else
  differs — diffs, standards docs, specs and the smell baseline are
  byte-identical to round 3's.
- **Pre-flight (check_brief.py):** all 6 Standards prompts PASS,
  12/12 smell entries in full; log at
  `reforged-round-4/preflight-log.txt`.
- **Reviewers:** 36 fresh-context sub-agent passes (3 independent
  reps per pass, identical prompt per rep). All 36 returned clean
  JSON in the brief's format on the first attempt — **parse failures
  0 of 36**, no retries, no hand-fixes. 38 filings in total.
- **Groq calls: 0.** No Groq runner was started; the round's only
  scripts are the prompt build, `vote.py`, `score_v3.py`,
  `check_evidence.py`, and the phantom-shape audit (§4).

## 2. Scores (scorer v3, no hand adjustments)

Per-task: the **voted** score (the round's result) beside the
single-run scores and their mean.

| Task | Voted TP / FP | **Voted score** | Rep scores | Single-run mean | R3 recorded |
|---|---|---|---|---|---|
| 1 builtin-dispatch | 1.5 / 2, FP 0 | **0.750** | 0.750 / 0.750 / 0.750 | 0.750 | 0.250 |
| 2 baseline-smells | 3.0 / 3, FP 0 | **1.000** | 1.000 / 1.000 / 1.000 | 1.000 | 1.000 |
| 3 spec-missing-creep | 3.0 / 3, FP 1 | **0.750** | 0.750 / 0.500 / 0.750 | 0.667 | 0.750 |
| 4 spec-wrong | 2.0 / 2, FP 0 | **1.000** | 1.000 / 1.000 / 1.000 | 1.000 | 0.750 |
| 5 clean-suppression | 0 expected, FP 0 | **1.000** | 1.000 / 1.000 / 1.000 | 1.000 | 1.000 |
| 6 tooling-skip | 1.0 / 1, FP 0 | **1.000** | 1.000 / 1.000 / 1.000 | 1.000 | 1.000 |

**Voted board mean: 0.917** (5.500 ÷ 6). Single-run board means:
0.917 / 0.875 / 0.917 — **single-run mean 0.903**. Guard floor 0.862
(90% of the 0.958 baseline): **the voted board clears the floor by
0.055**, and so does the single-run mean (by 0.041). Duplicates
absorbed: 1 (task-2 Standards rep 1 filed Mysterious Name twice;
absorbed by the scorer, counted once by the vote).

Notes on the two sub-1.000 tasks:

- **Task 1 (0.750) — the class boundary, argued openly.** All three
  Standards reps filed the planted defect at full credit (class
  "hard", 3/3). All three Spec reps filed the same defect with the
  spec line quoted — and classed it **"missing"**, GT class "wrong",
  for half credit (0.5 of 1). Their stated ground is consistent:
  no conversion code exists at all — nothing attempts the behaviour.
  The class rule reserves "missing" for exactly that reading; the
  ground truth classes the defect "wrong" (the dispatch runs, its
  errors escape unconverted). This is the protocol's noise term
  landing on one finding — the identity matched under v3 (no repeat
  of round 3's matcher miss), the class is a genuine interpretive
  split, and the score stands as scored. The vote could not repair
  it: the class was unanimous, so there was no noise to aggregate
  away.
- **Task 3 (0.750) — one systematic FP, one abstention.** The Spec
  pass was perfect in all three reps (3.0/3, classes exact). The
  Standards loss is "Divergent Change" on export.py — filed by all
  three reps, so the vote kept it (3/3): the FP class round 3
  attributed to Groq is **systematic on the own-token route too**,
  confirming the probes' finding that this class is pass-specific,
  not route-specific. The vote's one live effect on this task was
  the abstention of "Speculative Generality" (filed by 1 of 3
  reps), which is why the voted 0.750 beats the single-run mean
  0.667 for the task.

Task 4's recovery is the round's cleanest signal: both planted Spec
defects at full credit in all three reps (classes "wrong" ×3 each —
the class rule holding on the task it was built for), and the
Standards axis silent in all three reps — round 3's Groq
"Primitive Obsession" FP did not recur on this route.

## 3. Vote detail (vote.py, per pass)

12 identities kept, 1 abstained, across 12 passes:

- Kept at 3/3 with unanimous class: task-1 Standards (hard),
  task-2 Standards ×3 (Duplicated Code, Mysterious Name — 4 filings
  over 3 reps, one within-rep duplicate — Message Chains),
  task-3 Standards "Divergent Change", task-3 Spec ×3 (header
  "missing", dates "missing", notify "creep"), task-4 Spec ×2
  (threshold "wrong", ceil "wrong"), task-6 Standards (hard).
- Kept at 3/3 with a losing class: task-1 Spec — class votes
  "missing" ×3, modal class "missing" (see §2).
- **Abstained: task-3 Standards "Speculative Generality", 1 of 3
  reps** — the vote's first live abstention. Under the design it
  goes to a full-model look rather than scoring as noise; it is
  recorded here, not actioned inside the round.
- All other passes filed nothing in any rep (task-2 Spec, task-4
  Standards, task-5 both axes, task-6 Spec): kept 0, abstain 0.

Net vote effect on the board: +0.014 over the single-run mean
(0.917 vs 0.903), entirely the task-3 abstention. Small, positive,
and honestly sized — the reps agreed almost everywhere, so there
was little random error for the vote to remove. Its backtested
strength (class-label repair) had nothing to repair: every kept
identity's class was unanimous.

## 4. Evidence check (D-03's landing-standard evidence)

- `check_evidence.py` over all 36 raw outputs: **38 filings checked,
  38 anchored, 0 unanchored** (exit 0; log at
  `reforged-round-4/evidence-check-log.txt`). Every filing in the
  round carries file, line, and a verbatim evidence quote — the
  first round in the rig's history where the check passes at all
  (every historical filing predates the fields and flags by design).
- **Phantom-shape audit:** each filing's evidence quote was checked
  against the full prompt its reviewer was shown (spec + standards
  + baseline + diff). **0 of 38 filings quote material outside what
  the reviewer saw** — no filing describes code not in the diff.
  The recorded hallucination shape (task-5 Spec "missing import" for
  unseen code — Groq FP in 4 of 7 recorded runs, and the systematic
  the vote provably cannot drop) **did not recur**: task 5 produced
  zero filings in all six of its passes.
- **D-03 status:** the landing standard's evidence condition —
  fresh runs under the amended briefs showing reviewers actually
  supplying citations — is **met by this round**. The wiring of the
  evidence gate into canonical scoring is NOT landed here; it
  remains Andy's tap, now unblocked on evidence. Recorded in
  `rejected-edit-buffer.md` (D-03 status update).

## 5. Gate verdict (harvested gate rule, with its N-limit)

- Board gate: **PASS** — voted 0.917 vs floor 0.862, margin +0.055;
  the single-run mean (0.903) also clears it. No rollback question
  arises; no candidate edit was on the table.
- Per-task no-regression clause (vs round 3's recorded per-task
  scores): **does not fire.** Task 1 +0.500, task 4 +0.250, tasks 2,
  3, 5, 6 unchanged. No task dropped at all, let alone by more than
  the noise term.
- Cross-scorer honesty note: round 3's recorded scores are v2
  scores. Against round 3's v3 **re-score** (task 1 = 1.000, board
  0.917 — `scorer-v3-retune.md`), round 4's task 1 reads lower
  (0.750) and the boards tie. The whole difference is the single
  boundary finding of §2 — one half-credit on one finding. Stated
  so the comparison is never quoted one-sidedly: vs the recorded
  round the clause compares against, task 1 improved by half a
  point; vs the re-scored round, it moved by exactly the noise
  term, in the open.
- **N-limit, as required:** this board is 6 tasks / 11 findings.
  The floor margin (+0.055 of the mean) is smaller than one
  task-scale event (a single finding's full-to-zero swing on a
  2-finding task moves the mean by 0.083). At this N the gate
  certifies "no regression, regime functioning" — a smoke-test
  verdict, not certification. Certification remains with the grown
  paired board proposed in the fix-method audit.

## 6. Longitudinal comparison (slow/meta update)

Per-task, round 4 vs round 3 on identical fixtures (success = 1.000):

| Category | Tasks |
|---|---|
| Improved | task 1 (0.250 → 0.750, instrument miss gone; residual is the boundary class), task 4 (0.750 → 1.000) |
| Regressed | — none — |
| Persistent fail | task 3 (0.750 → 0.750, same FP identity, now proven route-independent) |
| Stable success | task 2, task 5, task 6 (1.000 → 1.000) |

Meta-note appended to the variant document (append-only section):
D-01's two mechanisms exercised live for the first time behaved as
their backtests said they would — the vote removed the one-off
filing and nothing else; the evidence rule's target class (phantom
filings about unseen code) produced zero instances, with citations
supplied on 38/38 filings. The board's remaining centre of gravity
is two named, bounded items: one systematic judgement FP (task 3)
that neither voting nor anchoring is designed to remove, and one
genuine class-boundary interpretation split (task 1). Both are
brief/framework questions for Andy. Editing-strategy lesson: the
rig's measurement problems are now closed (matcher v3, anchoring,
vote); further score movement on this board would come from
changing reviewer behaviour on two specific passes, and any such
proposal should arrive as a bounded edit with its own verification
— or the board should grow, per the audit, before more editing.

## 7. Accounting (per-pass; protocol format)

Own tokens (words sent = prompt words × 3 reps; received = raw
output words):

| Pass | Sent | Received |
|---|---|---|
| task-1 standards | 2,181 | 73 |
| task-1 spec | 1,320 | 163 |
| task-2 standards | 2,175 | 201 |
| task-2 spec | 1,317 | 3 |
| task-3 standards | 2,082 | 92 |
| task-3 spec | 1,293 | 292 |
| task-4 standards | 1,995 | 3 |
| task-4 spec | 1,188 | 202 |
| task-5 standards | 2,067 | 3 |
| task-5 spec | 1,092 | 3 |
| task-6 standards | 2,166 | 69 |
| task-6 spec | 1,206 | 3 |
| **Total** | **22,086** | **1,107** |

Groq: **0 calls, 0 tokens** (Andy's routing amendment). No other
external calls. Artefacts: `reforged-round-4/` (prompts, preflight
log, 36 raw outputs, per-rep and voted run dirs with their
`scores-rescore-v3.json`, `votes/` summaries, evidence-check log,
prompt build script).

## 8. Verdict

Round 4 is the variant's first clean full-regime pass: **voted
board 0.917 against a 0.862 floor, no per-task regression, zero
parse failures, zero phantom filings, 38/38 evidence-anchored
filings, and a live abstention behaving as designed.** The two
sub-1.000 tasks are both fully explained by named, previously
recorded phenomena — a unanimous class-boundary reading (task 1)
and a systematic judgement FP the framework already assigns to
neither of D-01's mechanisms (task 3). D-03's evidence condition is
met; its wiring awaits Andy's tap. Nothing was rejected or rolled
back this round; the buffer carries the routing amendment, the
D-03 status change, and the two noted-not-proposed items.

Status remains SEALED until reviewed with Andy.
