# The Reforged Framework — EfficientSkill rebuilt from first principles

Written 15 Dec 2026 at Andy's order. The task, in his framing:
reverse-engineer the concepts of the original EfficientSkill
(arXiv:2611.19823, Shah et al., Google/Purdue, Nov 2026), rebuild the
framework from first principles, and update our variant with the
result. What follows is that rebuild. It is a new tool. The closing
section says exactly what it shares with the original, and it is a
short list.

Evidence base: the paper's full text; our measured record in this
folder (trial, big trial, head-to-head, offloaded run, rounds 1–2,
probes, fix-method audit); the SkillOpt harvest
(`skillopt-harvest.md`); and the uptake/validation research
(`~/workspace/research_notes/working-skill-optimization-methods-20261215-0401/report.md`).
Every number below carries its denominator. Where a figure is the
paper's own claim, it is labelled as such.

---

## Movement 1 — The original, taken apart

Strip the paper to its primitives and each one is an answer to a real
problem. The problems are sound. That is worth saying before the
failures, because the framework in Movement 3 keeps the problems and
replaces the answers.

**The ground fact everything stands on:** a skill is a program whose
behaviour cannot be read off its text. You cannot look at an
instruction file and know what it does; you can only run tasks and
watch outcomes. So editing a skill is optimisation under noisy
measurement — every edit is a hypothesis, every score is a sample,
and the whole discipline is deciding what a sample entitles you to
conclude. The original understands this in its shape and forgets it
in its numbers (Movement 2).

The seven primitives:

1. **The seed.** A minimal starting skill (~20 words). *Problem it
   solves:* optimisation needs an initial point; you cannot improve
   a program that does not exist yet.
2. **Repair (Phase 1 growth).** Grow the seed by fixing failed
   rollouts, committing an edit only when validation accuracy beats
   the incumbent, with **no token penalty** during this phase.
   *Problem:* competence must exist before it can be made cheap.
   Charging for tokens while the agent is still learning the task
   taxes exploration itself, and the search stalls near its starting
   accuracy.
3. **Guarded prune (Phase 2 shrinkage).** Warm-start from the
   repaired anchor and shrink — tighter prose, written turn budgets —
   accepting a candidate only under a guard (below). *Problem:*
   compression is lossy editing of a working program. Without a
   guard, the cheapest skill is an empty file and the optimiser will
   find it.
4. **Code offload.** Move reusable code out of the instructions into
   a workspace utilities file; only the call signature stays in the
   prompt. *Problem:* instructions are paid for on every load,
   procedures only when used. Two different cost shapes were being
   stored in one place at the higher price.
5. **Per-model specialisation.** The whole optimisation runs per
   target model; each model gets its own tuned skill. *Problem:* the
   same text runs on different interpreters, and what one model needs
   spelled out another finds noisy.
6. **The meta-optimizer loop.** A second, stronger model reads
   rollout traces and proposes the edits; the loop is propose →
   measure on validation → commit or revert to the incumbent.
   *Problem:* the editor cannot be the artefact itself, and edits
   without a commit/revert discipline accumulate into drift.
7. **The guard parameters, α and δ.** Acceptance requires validation
   accuracy ≥ α = 0.90 of the anchor's best, **and** either output
   tokens down ≥ δ = 5% or an accuracy gain. *Problem:* the exchange
   rate between competence and size has to be a number, fixed in
   advance, or every trade gets argued case by case and the
   optimiser's judgement becomes the real guard.

That is the whole machine: grow without a meter running, then shrink
under a meter with a floor, store procedures where they're cheap,
tune per interpreter, and let a stronger model hold the pen inside a
commit/revert loop.

---

## Movement 2 — Where the original's realisation fails

Per concept, against the evidence — ours where we have it, the
paper's own text where we don't.

**The measurement cannot carry the conclusions (primitives 2, 6, 7).**
The test set is evaluated **once**. Validation is **N=40** tasks
(MATH-500 split 80/40/280; SpreadsheetBench validation likewise 40).
At N=40 a pass rate carries a 95% confidence interval of roughly
**±15.5 points** (Miller, arXiv:2411.00640 — arithmetic, not opinion).
A guard that trades in single points is steering by a compass with a
±15° needle. We measured the same disease at home: two identical
Reforged boards, same fixtures, same briefs, scored **0.958 and
0.875** — a spread of 0.083 produced by nothing but reviewer variance.
The paper's headline effects (e.g. +1.7 and +1.1 points on two
benchmarks) sit far inside its own noise floor.

**The floor is not universal, and the paper's own table proves it
(primitive 7).** α = 0.90 is applied to every model as if the right
retention rate were a constant of nature. On the Gemma/SpreadsheetBench
cell the default floor *cost* accuracy — anchor 47.1%, pruned 45.7% —
and loosening the floor by 5 points recovered 47.9%. A parameter that
has to be re-tuned per model is not a constant; presenting 0.90 as
the default is a claim the paper itself refutes one table later.

**The guard counts the wrong currency (primitive 7).** Acceptance is
gated on output tokens, not dollars — the authors say so in their
own Limitations. Output tokens are a proxy whose exchange rate with
money varies by provider, caching, and input/output mix. Our version
of the same trap: our one measured "saving" is a **22.6% file-size
cut** (6,706 → 5,192 bytes on the trial skill), which is not a token
figure and not a dollar figure, and we label it as neither.

**The offload silently truncates (primitive 4).** The meta-optimizer
runs under a **5,000-token output cap**. Once a skill's instruction
file passes ~900 words, the cap truncates the utilities draft — the
paper's own audit found the EvoSkill baseline's `tools.py` empty on
all four spreadsheet models for exactly this reason (impact ≤1.1
points by their trace audit, but the mechanism is the point): the
component that makes offload work can be silently amputated by the
budget of the component proposing it, and nothing in the loop checks
that the offloaded code actually arrived.

**The warm start is load-bearing and unexplained (primitives 1–3).**
Pruning from the seed directly collapses: SpreadsheetBench/Gemini
candidates peak at 20.0% validation and revert to a seed scoring
**3.6%** on test, against **72.5%** warm-started. The paper reports
this as an ablation and moves on. The first-principles reading it
never states: pruning is local search around a point. Around a
competent point, small cuts trade size against a competence that
exists and can be measured. Around the seed there is no competence
to preserve, so the guard has nothing to guard — the floor is 90% of
near-zero. The two-phase shape is not a preference; it is the only
version of the method that has an object to protect. A framework
should say that out loud, because it dictates where the method may
never be applied: no anchor, no prune.

**Specialisation is asserted, never tested (primitive 5).** Skills
are tuned per model, but no transfer test asks what a skill tuned on
one model does on another. The cost of the method therefore
multiplies by the number of models while the portability of its
product is unknown.

**The meta-optimizer is a single point of failure with a meter
running (primitive 6).** One frontier model (Claude Opus) proposes
all edits under the cap above; its calls add ≈$1.80–$9.36 per run
and $46–$231 on Opus-target runs, dominating offline cost on cheap
runs. Break-even, from the paper's own Table 9: 263–2,414 episodes
on 8 of 12 model/benchmark pairs — and 5,100–23,900 on the
non-Opus MATH-500 pairs, 8,400 (20,900 cached) on Grok/ALFWorld.
The method pays back only at volumes most skill libraries never see,
and that fact is in the fine print, not the abstract.

**And the field's verdict, one month on:** zero citations, zero
public implementations, zero independent runs (uptake research,
15 Dec 2026 — two indexes agreeing on the citation count; code
trackers empty). The scrutiny that exists (Pith's machine review,
AGI Hunt's explainer) found the same joints from outside: the
abstract overstates (3 of 12 pairs lose accuracy), and the strongest
neighbouring methods — SkillReducer, ParetoPrompt, CROP — were never
benchmarked against it. The paper's Limitations defer exactly those
comparisons to future work.

**What our own runs added to the charge sheet** — failure modes the
paper never reaches because its verifiers are deterministic and its
reviews are not the product:

- **Scorer strictness can manufacture a zero.** In our offloaded run,
  a reviewer filed one real defect twice under two classes; the
  scripted scorer counted both as false positives and a perfect pass
  scored 0.000. The defect was real; the instrument lied.
- **Label boundaries are a noise source on every route.** Seven
  recorded incidents of a defect correctly diagnosed in prose and
  filed under the wrong class (missing vs wrong), committed by the
  cheap model *and* by full-model reviewers. ±0.5 credit per incident.
- **False positives are pass-specific, not model-specific.** Probes
  (5 reps per pass): the cheap model hallucinates a defect about
  unseen code on the clean-task pass in 4 of 7 recorded runs;
  full-model reviewers over-flag judgement smells on the smells pass
  in 5 of 5 reps (9 FPs). Each route owns a different FP class.
- **Single samples certify nothing.** A pass labelled "proven equal"
  on one or two runs scored 1.000, 1.000, then 0.000 across three
  boards. The label was the error.

---

## Movement 3 — The true framework

Design rule, stated once: **every mechanism below exists because a
measured failure put it there, and every principle is stated so it
can be falsified.** If a principle's falsifier fires, the framework
is wrong at that joint and gets amended — in the open, in the
rejected-edit buffer, not silently.

### Principle 1 — No anchor, no prune
*Compression may only ever be applied to a skill with measured,
task-proven competence; the anchor's score is established before any
cut is proposed, and the anchor itself is never edited in place.*
Mechanism: warm-start-only pruning; dated backups of every anchor;
rollback restores the anchor file, not a reconstruction.
Evidence: the paper's seed-prune collapse (3.6% vs 72.5%); our trial
applied the one candidate edit to a skill with a live Critical find
to its name and kept the original byte-preserved.
Falsifier: a from-scratch prune that reaches anchor-level competence
on a powered board would kill this principle. None exists.

### Principle 2 — A score without its noise is not a score
*Every reported figure carries its denominator, its run count, and
the known noise terms; a difference smaller than the noise is
reported as a tie.*
Mechanisms: the ±0.5-credit class-boundary term is printed beside
every board score; repeat-before-verdict — a marginal guard failure
(within 0.05 below the floor) triggers a repeated run before any
rollback decision; the guard floor itself is annotated **non-universal**
(it is a per-model, per-task-class parameter, set from the anchor's
own behaviour, not a constant — the paper's Gemma cell is the standing
counterexample to 0.90-for-everyone). Certification target: a paired
board of 300–500 planted findings with bootstrap confidence intervals
on the difference (Miller's sizing; SkillReducer's paired protocol),
per-slice results kept visible as a Pareto set rather than collapsed
to one scalar (GEPA-style), so a win on average cannot hide a wrecked
slice.
Evidence: rounds 1–2 (0.958 / 0.875, reported as one performance
level with a spread, not two verdicts); the head-to-head (3 runs per
version, distributions overlapping, superiority explicitly not
claimed).
Falsifier: if repeated boards converge to a spread smaller than the
effects we need to certify, the board-growth requirement relaxes.
Measured so far, they don't.

### Principle 3 — Route by measured reliability, per pass, per route
*Which model runs a pass is decided by that pass's measured error
profile on that route — not by model price, size, or reputation —
and the routing table is revised when the measurements move.*
Mechanism: hybrid routing. Judgement-heavy passes (smell-instance
targeting, suppression under a documented standard) run on
full-model reviewers; clear-cut passes (spec conformance, hard
violations) run on the cheap model, paced inside its real rate
limits (for gpt-oss-20b: ≥40 s between call starts, hard call caps,
detached runners). The routing is per *pass type*, because the
probes showed error classes attach to passes, not to models in
general.
Evidence: task-2 Standards scored 0.167 and 0.417 on the cheap route
across two runs, 1.000 on the full-model route in every run since
the carve-out; the probes' FP table (task-5 Spec: cheap route FP in
4 of 7, full-model 0 of 5; task-3 Standards: full-model FP in 5 of
5, cheap route 2 of 4) is the routing table's current source — and
its warning label, since it reversed one of the rounds' assumptions.
Falsifier: a pass whose error profile is identical across routes at
powered n should be routed by price alone. None measured yet.

### Principle 4 — Make the error unfileable, don't tax it
*A recurring error class is fixed by changing the instrument so the
error cannot be filed, in preference to penalising it after the
fact.*
Mechanisms, each answering a named failure:
- **Decisive class rules in the brief.** Attempted-but-incorrect is
  "wrong", never "missing"; "missing" means absent entirely; a
  filing whose own description says the code errs is classed "wrong".
  (Lens B patch: the missing-slip went from present in both named
  pre-patch samples to **0 in 8** patched verify runs across both
  routes. One residual: a "creep" mislabel in 1 of 5 cheap-route
  reps, ≈ −0.008 on a board mean — recorded, not hidden.)
- **Evidence-anchored judging** (audit fix, being adopted): every
  filed defect must cite file, line, and the code it rests on. A
  defect about code the reviewer cannot see — the cheap route's
  task-5 hallucination class — becomes unfileable by construction.
  Judge classes are calibrated against a gold set and reported with
  per-class agreement (SkillReducer's κ = 0.939 against deterministic
  verifiers is the worked example of the standard to meet).
- **Duplicate absorption in the scorer.** Multiple filings of one
  defect collapse to the best-credited filing before scoring.
  (Round 1: absorbed live, mechanically, the exact duplicate that
  manufactured a 0.000 under the old scorer.)
- **Reference-integrity pre-flight.** Any content offloaded out of a
  skill or brief is verified present, in full, in what the reviewer
  actually receives, before the pass counts (check: 12 of 12 baseline
  entries, every Standards brief, every round). This is the direct
  answer to the paper's silent tools.py truncation: offload is a
  promise, and promises get checked at the boundary, not audited
  after the damage.
Falsifier: if an error class survives its instrument fix at the same
rate across a powered sample, the fix is theatre and the class goes
back to being taxed and routed around instead.

### Principle 5 — Aggregate before you trust a label
*A single run's label on a contested finding is a sample, not a
verdict.*
Mechanism: 3× diversified runs (varied phrasing) with majority vote
per defect on cheap-routed passes; no majority → an abstain queue
gets a full-model look instead of the finding being scored as noise.
Evidence: self-consistency's established result (majority voting
cuts random error) with its limit stated in the same breath — voting
does **not** fix systematic, correlated error, which is why this
principle sits downstream of Principle 4, never instead of it;
EvoSkill v2's measurement that 7–53% of tasks flip across attempts
is the direct evidence that single-run labels are unstable.
Falsifier: if vote outcomes and single-run outcomes agree at powered
n on a pass class, the 3× spend on that class is waste and stops.

### Principle 6 — Edit like a training loop, not a rewrite
*Changes to a skill, a brief, or the scorer arrive as small,
counted, reversible operations, and the record of what failed is an
input to every future proposal.*
Mechanisms (SkillOpt harvest, `skillopt-harvest.md` — concepts
adopted, implementation ours): **bounded edits** — every change is a
list of add/delete/replace operations on named spans, never a
wholesale rewrite; **an edit budget** — at most 4 substantive changes
per round, overflow ranked and deferred, so a score movement can be
attributed to a dose small enough to name; **per-task no-regression**
— a candidate is rejected if any single task drops beyond the noise
term, even when the mean holds; **the rejected-edit buffer** — every
rejected, rolled-back, or deferred edit is recorded with its scores
and read before any new proposal, and a proposal matching a buffered
rejection must name what has changed since; **the slow/meta update**
— each round closes with a same-fixture comparison against the
previous round (improved / regressed / persistent-fail /
stable-success) and a meta-note recording both the comparison and the
editing-strategy lesson, in an append-only section ordinary
amendments do not rewrite.
Evidence: SkillOpt's public machinery and adoption record (the
strongest in the research set); our own buffer already holds the
pre-patch class definitions and the trial's rolled-back candidates —
the two times this rig re-proposed a known failure before the buffer
existed are why it exists.
Falsifier: if rounds show score movements consistently attributable
to single named edits without the budget, the budget is ceremony.
At our board sizes, attribution without it has failed every time.

### Principle 7 — Account net, or don't claim
*No efficiency claim leaves the building without four numbers: input
tokens, output tokens, optimiser/review cost, and a running
break-even count against live uses.*
Mechanism: the live ledger records those four per real use of a
pruned skill; size cuts are reported as size cuts (bytes, with the
file named), token figures only where a tokenizer actually measured
them, and gross compression is never quoted as savings —
SkillReducer's own arc (39–48% gross → 26.8% net, output +1.7%) is
the standing warning, and its structure-aware taxonomy (in the wild
only ~38.5% of skill content is core) is the adopted shape for
deciding *what* to cut: prune by content class with progressive
disclosure, not by trimming prose uniformly. Our reference offload
was the one-class version of this; the taxonomy generalises it.
Evidence: our ledger stands at **1 entry** — which is why every
savings statement in this framework is in the future tense.
Falsifier: none offered. This is an accounting rule, not an empirical
claim; it is falsified only by showing a claim we made without the
four numbers, which would be a breach, not a discovery.

### Principle 8 — Nothing self-applies
*Every adoption — a prune kept, a rule patched, a variant relayed —
is a human decision on presented evidence. The framework proposes;
Andy disposes.*
Mechanism: results are sealed at measurement and become proof only
at a reviewed proof event; the relay gate stands as Andy set it —
nothing goes to Aether or Grim Jr until a finished build is shown
not failure-prone and not token-wasting, on evidence, per Principles
2 and 7.
Evidence: every stage of this programme that landed — the offload,
the four modifications, the Lens B patch, this framework — landed at
his tap, and the two verified real defects the rig found in IrohRedux
along the way (an fd-1 stdout bypass; a tracer misreporting a
destructuring default against `null`) still sit unfixed awaiting his
call, because finding is ours and fixing is his.
Falsifier: not applicable. This is the constitution, not a hypothesis.

---

## What the framework still cannot do

Stated plainly, because a framework that hides its limits is the
paper all over again:

- **Token-level savings are unmeasured.** No tokenizer exists in
  this environment; every efficiency figure we hold is bytes or
  words, labelled as such. Principle 7's ledger has 1 entry.
  Compounding — the claim that a pruned skill pays back across many
  live uses — is **unproven**, and at the paper's own break-even
  volumes (hundreds to thousands of episodes) it may stay unproven
  for a long time at our usage rate.
- **The board is still small today.** Six tasks, 11 findings. The
  300–500-finding paired certification board in Principle 2 is
  designed, not built. Until it exists, every verdict this framework
  issues is a smoke-test verdict, including the two guard-holds in
  rounds 1–2.
- **Transfer is untested — by us too.** We route around per-model
  differences instead of tuning per model, but we have not measured
  what our pruned skill or our briefs do on a model family outside
  the two routes in the rig.
- **The residual label noise is reduced, not zero.** One "creep"
  mislabel in 5 cheap-route verify reps survives the class-rule
  patch. Principle 5's vote is the designated catcher; it is adopted,
  not yet exercised at scale.
- **The relay gate is not met.** Failure-proneness now has two clean
  boards and a probe series behind it; token-wasting has a ledger
  with one entry. By Andy's own criteria the build does not relay.
  This framework is the instrument for closing that gap, not a claim
  that it is closed.

## The name is all that's left of the original

What this framework shares with EfficientSkill (arXiv:2611.19823):
**the name, and the problem statement** — a skill should be made
cheaper without being made worse, and the trade should be guarded by
measurement. The seed, the two phases, α, δ, the per-model tuning,
and the capped meta-optimizer were the original's answers. Ours —
anchor discipline, noise-carrying scores, per-pass routing,
unfileable errors, aggregated labels, bounded edits with a memory of
failures, net accounting, and a human gate — were built here, from
the measurements recorded in this folder, most of them from failures
the original never reported because its apparatus couldn't see them.

EfficientSkill Reforged is not an implementation of the paper. It is
what the paper's problem looks like after a month of the paper's
method being run, measured, broken, and rebuilt on the bench.

— Samus, 15 Dec 2026. Status: framework document only; the variant
spec is updated by the SkillOpt-harvest agent's amendment, and
adoption of anything here beyond what is already live is Andy's tap.
