# Skill Optimizer

**By Andy and Samus** — Andy: direction and design; Samus: build
and testing.

A framework and test rig for optimising AI *skill files* — the
instruction documents an agent loads to do a job — under honest
measurement. It grows a skill by repairing measured failures, prunes
it only against a pre-declared accuracy guard, and refuses to report
any number it cannot stand behind: every score carries its noise
term, every cost is accounted net, and no efficiency claim is made
that the ledger cannot support.

The full framework is in `reforged-framework.md`. This README is the
short version.

## Current status (27 Dec 2026; baseline re-sealed 29 Dec 2026; candidate triage 30 Dec 2026)

The `6b23a4ea` follow-up was documentation-only; the held-out and cost claims remain tied to the recorded 26 Dec evidence, not a new benchmark.

- Upgrade evidence commit: `f89ad278` — the 26 Dec 2026 upgrade (trace-to-eval
  authorship in `cert-board/trace_eval.py` plus the sealed held-out
  regression gate in `cert-board/heldout_gate.py`; full record in
  `UPGRADE-REPORT-2026-12-26.md`).
- Test suite: **re-sealed 29 Dec 2026 at Andy's ruling — v3 gate
  94 / 101 (7 failures), rescore-v4 gate FAIL (6 failures)**,
  release-tree suite 20 tests passed / 0 failed, bundled example
  scoring 1.000. The original sealed figure was **101 / 0**
  (v3 gate 101/101, rescore-v4 gate parts A-F PASS), run twice
  for the upgrade with identical results, and was real when
  sealed on 26 Dec 2026; it no longer reproduces because the rig
  data in `groq-run/raw/` was overwritten by a re-run on
  28 Dec 2026, after sealing. The code at `26d5daea` was verified
  to produce byte-identical failure sets against the drifted
  data (no code regression), and all re-seal failures are inside
  the drifted groq-run set. See the baseline re-seal note in
  `checks-manifest.md`.
- Certification board: 114 of 344 findings scored (33.1%). The
  headline paired result stands at +0.0868 (p = 0.1422) — **not
  significant**, and token savings remain **unproven**. Both
  figures are stated with their denominators on purpose; see
  Honest limits.
- The 122 trace-authored candidate tasks under
  `cert-board/trace-candidates/` are proposals only, held
  unadopted at the owner's decision (principle 8 below).
  Triaged 30 Dec 2026: 20 of 122 candidates assessed adoptable
  (staged only — not adopted), 64 of 122 needs-evidence, and
  38 of 122 rejected. Nothing has entered the board.


## The eight principles

1. **No anchor, no prune.** Compression is only ever applied to a
   skill with a measured, passing baseline. Pruning from scratch
   collapses; the guard needs something worth guarding.
2. **A score without its noise is not a score.** Every figure
   carries its denominator, its run count, and its known noise
   sources. The accuracy floor is declared non-universal in
   advance, and a marginal failure buys a repeat run, not a
   rollback.
3. **Route by measured reliability, per pass, per route.** Which
   model runs a review pass is decided by that pass's measured
   error profile, not by price or habit.
4. **Make the error unfileable, don't tax it.** A recurring error
   class is fixed by changing the instrument so the error cannot
   be filed — decisive rules in the brief, evidence required for
   every finding — rather than by fining it after the fact.
5. **Aggregate before you trust a label.** A single run's label on
   a contested finding is a sample, not a verdict. Passes run in
   multiple independent reps; majority findings are kept,
   non-majority findings go to an abstain list for a human-grade
   look.
6. **Edit like a training loop, not a rewrite.** Changes arrive as
   small, bounded, individually gated edits. Rejected edits are
   kept in a buffer and read before the next proposal, so a
   rejected idea is never silently re-tried.
7. **Account net, or don't claim.** No efficiency claim leaves
   without four numbers: input cost, output cost, optimisation
   cost, and the running break-even count. Gross compression
   percentages are not savings.
8. **Nothing self-applies.** Every adoption — a prune kept, a rule
   patched, a result shared — is a human decision. The rig
   proposes and measures; the human disposes.

## The rig, and what is proven

- **Warm-start pruning with the accuracy guard** — the test skill
  was pruned 6,706 → 5,192 bytes (−22.6%) with no measured quality
  loss, and has passed every scoreboard since (rounds 1–5).
- **The class rule** — the project's central empirical finding,
  stated plainly: *AI reviewers systematically mislabel behaviour
  that code attempts but performs incorrectly as "missing" instead
  of "wrong", on every route tested.* A single decisive rule in
  the review brief — attempted-but-wrong is class "wrong", never
  "missing"; "missing" is reserved for behaviour no code attempts
  at all — eliminated the slip: 0 occurrences in 8 dedicated probe
  runs, and the boundary's home task scored at full credit in
  every rep of the final three rounds.
- **Evidence-anchored briefs** — every filed defect must cite file,
  line, and the code quoted verbatim; a finding about code the
  reviewer was never shown is invalid by construction. In the two
  final rounds, 38/38 and then 40/40 filings were fully anchored,
  with **zero phantom filings** — and the one hallucination class
  the rig was built to kill (a reviewer repeatedly inventing a
  "missing import" for code outside the diff) has not recurred
  since the rule landed.
- **Majority vote with abstain** (`vote.py`) — backtests and two
  live rounds agree on what it does: it repairs random label noise
  and abstains one-off filings (net board effect +0.014 in both
  live rounds), and it provably does *not* fix systematic errors —
  which is why the evidence rule, not the vote, carries that load.
- **Scorer v4 with the evidence gate** (`score_v4.py`) — duplicate
  filings of one defect are absorbed to the best-credited filing;
  in gate mode, filings that fail the evidence check are excluded
  before matching. Adopted only after a 60-check regression gate
  reproduced every previously recorded score exactly.
- **Reference-integrity pre-flight** (`check_brief.py`) — a review
  pass counts only if the brief it was sent provably contains the
  full reference material; it has passed 12/12 on every brief
  since adoption, and demonstrably fails a truncated brief.
- **The rejected-edit buffer** (`rejected-edit-buffer.md`) — every
  rejected, rolled-back, or deferred change, with its reason,
  standing as a required read before any new edit is proposed.
- **Trace → eval authorship** (`cert-board/trace_eval.py`,
  26 Dec 2026) — the board's recorded runs are censused for
  recurring failure modes (missed findings, wrong-class filings,
  false positives, evidence-gate exclusions), and any failure
  that recurs in at least two distinct recorded traces authors
  a candidate eval task in board layout: a focused re-test
  cloned from the source fixture, with provenance. Candidates
  are proposals — nothing enters `board/` without a human
  decision (principle 8). First pass over the four recorded
  traces (rep 1 + rep 2, both arms): 546 failure instances
  censused, 122 candidates authored.
- **The sealed held-out regression gate**
  (`cert-board/heldout_gate.py`, 26 Dec 2026) — a deterministic,
  stratified third of the board (27 of 72 tasks) is sealed by
  per-task fixture fingerprints, with its margins pre-declared
  in the seal (no mean regression; no single task past the
  ±0.5-credit floor). `analyze.py` gate-checks its paired arms
  against the seal automatically; a tampered fixture breaks the
  seal and the gate refuses rather than runs. First verdicts on
  the recorded pairs: ADOPT on both reps (gate-mode held-out
  mean diff +0.103 rep 1, +0.093 rep 2). The gate is a
  regression guard, not a certification — every verdict states
  its N-limit on its face.

**Final confirmation:** two consecutive full-regime rounds
(rounds 4 and 5, reports included) reproduced the same result —
voted board mean **0.917** against a guard floor of **0.862**,
single-run mean 0.903, zero parse failures across 36 reviewer
passes per round, per-task scores identical between the rounds.

**Baseline re-seal — 29 Dec 2026 (Andy's ruling).** The sealed
gate baseline — v3 gate PASS (101 checks, 0 failures) and
rescore-v4 gate incl. Part F PASS (0 failures), sealed
26 Dec 2026 — was real when sealed, but no longer reproduces:
the rig data in `groq-run/raw/` was overwritten by a re-run on
28 Dec 2026, after sealing. The code at `26d5daea` was verified
to produce byte-identical failure sets against the drifted data
(no code regression). Re-run on 29 Dec 2026 against the current
data, the baseline is re-sealed at: **v3 gate FAIL — 101 checks,
7 failures (94 passed)**, all in Part A / groq-run, inside the
drifted set; **rescore-v4 gate incl. Part F FAIL — 6 failures**,
same set; release-tree suite 20 tests passed / 0 failed, bundled
example PASS. The old 101/0 figure remains in the dated records
as history; the re-sealed figures are the current baseline.
Full re-seal note: `checks-manifest.md`.

## Honest limits

- **Token savings are unproven.** The 22.6% figure is a size cut
  to one skill file, not a measured token saving; this environment
  has no tokenizer, so costs are recorded in words and bytes and
  no token figure is invented. Whether the method pays back its
  optimisation cost is a question the usage ledger answers over
  time — it stands at six entries (one live use, four transfer
  runs, one board fix pass) and still records no proven saving.
- **The scoreboard is a smoke test, not certification.** Six
  tasks, eleven expected findings. It can detect catastrophic
  regression and confirm stability; it cannot resolve differences
  smaller than its noise term. A larger paired certification
  board was built on 21 Dec 2026 (72 tasks, 344 planted findings,
  six slices) and is being scored incrementally: as of the 21 Dec
  fix pass, 114 of its 344 findings (33.1%) are live-scored at up
  to 2 reps per arm, and its first paired result — anchored brief
  vs plain brief, legacy mode, 24 paired tasks — favours the
  anchored brief without reaching significance (+0.087, 95% CI
  [−0.035, +0.206], p = 0.142). The unscored remainder awaits
  reviewer budget (Groq free-tier daily caps); certification-grade
  resolution is not claimed. Re-measured 26 Dec 2026 with the
  current scorer: the paired figures reproduce exactly
  (+0.0868, [−0.035, +0.206], p = 0.142 legacy; +0.3871,
  p = 0.0002 gate) — the trace→eval and held-out-gate upgrade
  of that date changed no scorer behaviour and moved no
  recorded number.
- **Trace-derived candidates are unadopted proposals.** The 122
  candidate tasks under `cert-board/trace-candidates/` were
  authored from recorded failures, not hand-verified as board
  material; a stratified sample was live re-tested under the
  anchored brief (results in `UPGRADE-REPORT-2026-12-26.md`),
  but no candidate has entered the board, and scores on
  narrowed candidates are not comparable to scores on their
  source tasks.
- **Transfer is untested.** Results are for one skill, one board,
  and the routes exercised. Nothing here claims the numbers carry
  to other skills or other models.
- **The live ether-memories / senses prunes are UNVERIFIED.**
  On 21 Dec 2026 the staged transfer-run prunes for those two
  skills (ether-memories 2,954 → 2,383 B; senses 4,505 → 4,364 B
  of default-load size) were applied to the author's live
  installs. The transfer runs themselves are not published, and
  no behavioural test of the pruned skills has been run — the
  retention audit behind them proves no text was lost, not that
  the skills behave identically. Until either the transfer runs
  are published or a behavioural pass exists, the live prunes
  stand as unverified. (Marking made on Aether's round-2 review,
  21 Dec 2026; the power-suit prune remains staged and unapplied
  behind the same condition.)
- **The evidence gate trades a fine for an exclusion.** In gate
  mode, a filing that fails the evidence check is excluded before
  scoring — it counts neither as a finding nor as a false
  positive. So on a clean task, uncited noise costs nothing: a
  task that would score 0.75 with the filing counted reads 1.0
  with it excluded. That is a trade, not a crash (Aether's
  framing, from her independent run of this rig): the gate buys
  protection against phantom findings — defects invented about
  code the reviewer never saw — at the price of not fining
  unanchored noise. Legacy mode keeps the old behaviour (report,
  never exclude) for runs whose reviewers were never asked for
  citations. **Since 21 Dec 2026 the trade is priced on the face
  of every score:** scorer v4 reports an exclusion rate (filings
  excluded / filings received, per task and board-wide) beside
  every gate-mode score, and the test protocol makes a gate-mode
  score quoted without its exclusion rate an incomplete report.
  The trade itself is unchanged — it is no longer silent.
  **Later the same day, buffer item P-01 landed** (Andy's tap;
  full gate re-run passed, no recorded score moved): the phantom
  check now strips markdown backticks and asterisks from both the
  quote and the shown material before testing containment, so a
  faithful quote in stripped formatting anchors instead of being
  excluded — on the certification board this took variant A's
  exclusion rate from 0.447 to 0.355 (34 → 27 of 76 filings).
  The remaining exclusion shapes are logged as buffer item P-03:
  still excluded, still priced on the face of the score.
  **Later still the same day, P-03 and P-04 landed** (Andy's tap,
  after Aether's review of the pushed bundle; full gate re-run
  and board comparison in `UPGRADE-REPORT-2026-12-21.md`): the
  quote now receives the same diff de-prefixing as the material,
  quote-only rendering repairs (escaped newlines, one wrapping
  quote pair) make the remaining P-03 shapes matchable, and a
  degenerate-evidence floor (P-04) unanchors any quote that
  collapses under stripping to fewer than 8 characters or fewer
  than 3 alphanumeric characters of content — closing the hole
  where a marker-only
  quote anchored against anything. Gate-mode scores are now also
  reported as a (gate, legacy) pair under the test protocol:
  the exclusion rate alone does not say which way the exclusions
  cut.
  **Round 2, later the same day** (Aether's ruling on the pushed
  bundle; landed locally, push held at Andy's order): the P-04
  floor's length arm excluded `any(`, a genuine quote of a
  call-shaped defect, so the floor was replaced with Aether's
  specification — a quote is degenerate iff it contains zero
  alphanumeric characters after stripping. A quote that passes
  the floor but is too thin to identify a defect (fewer than 8
  characters, ≥ 1 alphanumeric) now carries that reason on the
  filing — reported as its own category, never an exclusion —
  and gate figures quoted in repo-facing text carry "rig-only,
  recorded" inline, with a names-only `checks-manifest.md`
  (101 v3 rows + 24 Part F rows) shipped beside them.
- **The published rounds cannot be re-derived from this repo.**
  The run data behind the round reports — the raw reviewer
  outputs and per-round prompts — is not included here, so the
  0.917 board cannot be reproduced from this checkout alone.
  What *is* reproducible is the machinery: the scorers, the vote,
  and the checks, plus one complete benchmark task with recorded
  outputs under `examples/`, which runs end-to-end. Two
  independent testers (Grim Jr and Aether) confirmed exactly this
  boundary from fresh checkouts.
- **The certification regression gates are rig-only and are NOT
  shipped in this repo.** The v3 gate and the rescore-v4 gate
  (`run_gate.py`, including Part F) re-score the project's
  recorded rig corpus — the legacy run sets, probe repeats and
  round-4 dirs — which lives outside this repo and is not
  published with it, so the gate scripts cannot stand alone here
  and are not included. The "gate PASS" figures quoted in this
  README and in `UPGRADE-REPORT-2026-12-21.md` were produced on
  that rig; they are recorded results
  (rig-only, recorded), not something an installer can re-run
  from this checkout. (Boundary named by Aether's
  review of the pushed bundle, 21 Dec 2026.)
- **Which baseline a brief check uses.** `check_brief.py` chooses
  its smell baseline in a fixed order: an explicit
  `--baseline <path>` (or the `CHECK_BRIEF_BASELINE` environment
  variable) first; then the live skill's baseline at
  `~/workspace/custom-skills/code-review/references/smell-baseline.md`,
  wherever that file exists; then the copy bundled here at
  `skill/references/smell-baseline.md`. Live-before-bundled is
  deliberate for the rig — the pre-flight exists to prove a brief
  carries the baseline the installed skill actually ships — but
  it means a stub or stale file at the live path silently shadows
  the bundled copy. On Aether's machine her own 12-line stub sat
  at the live path, and this bundle's example brief failed the
  pre-flight there while passing on a clean machine — her words:
  "Your behaviour, my fixture." The bundled example is therefore
  self-contained: `run_example.py` pins its pre-flight to the
  bundled baseline by path, so the example's result depends only
  on files in this repo.

## Credits — research basis

The design and its tests draw on published work. Each paper
below is listed with the part it played; the full sweep, with
the reasoning per paper, is in
`research-sweep-2026-12-21.md`.

**Founding inspiration**

- **EfficientSkill: Learning Skills for Token-Efficient
  Multi-Turn Agents**
  ([arXiv:2611.19823](https://arxiv.org/abs/2611.19823)) —
  two-phase order (accuracy anchor first, guarded pruning
  second); output-token and turn accounting.

**Skill evolution design**

- **SkillOpt**
  ([arXiv:2605.23904](https://arxiv.org/abs/2605.23904)) —
  bounded edit budget; rejected-edit buffer.
- **EvoSkill**
  ([arXiv:2603.02766](https://arxiv.org/abs/2603.02766)) —
  folder-level evolution; Pareto program selection.
- **EvoSkill v2**
  ([arXiv:2610.25931](https://arxiv.org/abs/2610.25931)) — the
  no-selection warning: selection on a small noisy board is
  itself an overfitting source.
- **CoEvoSkills**
  ([arXiv:2604.01687](https://arxiv.org/abs/2604.01687)) —
  information-isolated, escalating surrogate verifier.
- **Trace2Skill**
  ([arXiv:2603.25158](https://arxiv.org/abs/2603.25158)) —
  parallel consolidation over sequential editing.
- **GEPA**
  ([arXiv:2507.19457](https://arxiv.org/abs/2507.19457)) (ICLR
  2026 Oral) — per-instance Pareto retention during search.

**Compression**

- **LLMLingua-2**
  ([arXiv:2403.12968](https://arxiv.org/abs/2403.12968)) —
  the compression baseline to beat.
- **SAMMO**
  ([arXiv:2404.02319](https://arxiv.org/abs/2404.02319)) —
  symbolic-graph representation; break-even accounting.
- **SCULPT**
  ([arXiv:2410.20788](https://arxiv.org/abs/2410.20788)) —
  tree-structured, node-local edits.
- **SkillReducer**
  ([arXiv:2603.29919](https://arxiv.org/abs/2603.29919)) —
  routing-description compression split from body
  restructuring.
- **FrugalPrompt**
  ([arXiv:2510.16439](https://arxiv.org/abs/2510.16439)) —
  adopted as a failure boundary: token-level compression
  collapses on reasoning/procedure content.
- **Reason Wide, Not Deep**
  ([arXiv:2608.07885](https://arxiv.org/abs/2608.07885)) —
  distillation cost and per-episode saving as separate
  ledgers.

**Evidence and judging**

- **ALCE**
  ([arXiv:2305.14627](https://arxiv.org/abs/2305.14627)) —
  citation precision/recall as separate, entailment-checked
  metrics.
- **CiteCheck**
  ([arXiv:2605.27700](https://arxiv.org/abs/2605.27700)) —
  retrieve-then-verify; Exact / Minor / Major severity split.
- **Justice or Prejudice? (CALM)**
  ([arXiv:2410.02736](https://arxiv.org/abs/2410.02736)) —
  12-bias checklist for judges.
- **JudgeBench**
  ([arXiv:2410.12784](https://arxiv.org/abs/2410.12784)) —
  judge calibration on correctness pairs.
- **Style Outweighs Substance**
  ([arXiv:2409.15268](https://arxiv.org/abs/2409.15268)) —
  defect-injection probes for judge calibration.

**Board design and statistics**

- **Adding Error Bars to Evals (Miller)**
  ([arXiv:2411.00640](https://arxiv.org/abs/2411.00640)) —
  clustered standard errors; paired differences; power
  analysis.
- **Measuring All the Noises of LLM Evals**
  ([arXiv:2512.21326](https://arxiv.org/abs/2512.21326)) —
  noise decomposition; repeats-per-item before board size.
- **SkillsBench**
  ([arXiv:2602.12670](https://arxiv.org/abs/2602.12670)) —
  paired three-condition board template with deterministic
  verifiers.

**Net cost**

- **Cost-of-Pass**
  ([arXiv:2504.13359](https://arxiv.org/abs/2504.13359)) —
  cost per attempt ÷ pass rate.
- **CAPO**
  ([arXiv:2504.16005](https://arxiv.org/abs/2504.16005)) —
  racing in board evaluation; length-penalised objective.
- **CRAFT**
  ([arXiv:2606.04661](https://arxiv.org/abs/2606.04661)) —
  anti-scalarisation: return a Pareto front.
- **AI Agents That Matter**
  ([arXiv:2407.01502](https://arxiv.org/abs/2407.01502)) —
  fixed-vs-variable cost split; trivial-baseline controls.
- **FrugalGPT**
  ([arXiv:2305.05176](https://arxiv.org/abs/2305.05176)) —
  budget-constrained total-cost framing.

These papers informed the design and its tests; effect sizes
quoted from them are author-reported unless replicated on the
rig's own board.

## A note on the file names

The documents in this repository are the lab record of the build,
kept under the names they were written with — the framework
document, the variant specification, the test protocol, the round
reports, the buffer. Their cross-references are part of the
evidence trail and have not been mass-renamed for release. The
project itself is **Skill Optimizer**; the file names are history,
not branding.

---

*Inspiration: this project was inspired by **EfficientSkill**
([arXiv:2611.19823](https://arxiv.org/abs/2611.19823)), the source
of its core idea. The only thing that carried over intact is the
main idea; nothing else was taken. Everything in this project —
the framework, the rig, and every measurement in it — was built
by Andy and Samus.*
