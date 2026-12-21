# Universality Addendum — what in Skill Optimizer is actually type-independent

**Status: DESIGN ONLY, local, unpushed (21 Dec 2026).** Companion to
`matmul-free-adaptation.md`, which stays design-only at Andy's word;
this addendum extends the design, lands nothing, and changes no
code. It is grounded in a component audit of the shipped code as it
stands at `ceff5884` — `score_v4.py`, `check_evidence.py`,
`shown_material.py`, `cert-board/board_score.py`, plus `score_v3.py`,
which `score_v4.py` imports unchanged and which therefore ships
with it. Every classification below cites what the code operates
on, not what the docs say about it.

The question: the adaptation doc claimed the optimiser is defined
over four nouns (artefact, material, filing, gate) and "nothing
LLM-specific". The audit below tests that claim against the code.
Verdict up front: the claim is **half right**. The verdict pipeline
and the accounting discipline are genuinely type-independent. The
anchor test, the normalisation stack, the projection, and both
ground-truth schemes are text machinery. And the universal core
currently exists **twice** — once in `score_v4.evaluate_filing`
and once re-implemented inline in `board_score.score_run` — held
in agreement by discipline, not by construction. P-08 and P-17
were both drift between those two copies. That duplication, not
any single text-bound function, is the largest structural fact
the audit found.

---

## 1. Component audit

Classes: **UNIVERSAL** — works unchanged for any AI type.
**TEXT-ADAPTER** — bound to LLM/text specifics; it is the current
adapter, not the core. **RIG-SPECIFIC** — bound to this rig's
board/campaign setup; not a property of any AI type.

### score_v4.py

| # | Component | Class | Evidence (what the code operates on) |
|---|---|---|---|
| 1 | `_collapse` | TEXT-ADAPTER | Collapses whitespace runs (`\s+` → space) in strings. |
| 2 | `_deprefix` | TEXT-ADAPTER | Strips unified-diff line prefixes (`+`/`-`/space) from text lines. |
| 3 | `_strip_md` | TEXT-ADAPTER | Strips markdown markers (backticks, `**` pairs) from strings. |
| 4 | `_normalise_quote` | TEXT-ADAPTER | Repairs text renderings of quotes: unescapes literal `\n`, unwraps one pair of double quotes, deprefixes. |
| 5 | `_alnum_count` / the projection in `_stripped_quote` | TEXT-ADAPTER | Counts Unicode alphanumeric *characters* of a normalised string. |
| 6 | `is_degenerate_quote` | TEXT-ADAPTER | Degenerate iff the alphanumeric projection is empty — the universal "identifies nothing" floor, implemented as character counting. |
| 7 | `is_thin_quote` | TEXT-ADAPTER | Thin iff projection ≥ 1 and stripped length < 8 *characters* — a character-count threshold on identification strength. |
| 8 | `_lines_in_order`, `_quote_matches` | TEXT-ADAPTER | Substring containment plus an ordered subsequence test over text lines. |
| 9 | `quote_in_shown` | TEXT-ADAPTER | The anchor test itself: string containment under the normalisation stack. Its *slot* in the pipeline is universal; the test is text. |
| 10 | `evaluate_filing` | UNIVERSAL | The per-filing verdict pipeline: presence → degenerate floor → material lookup → anchor test, emitting the four phantom states (`verified` / `failed` / `not_verifiable` / `not_attempted`) and carrying thin as annotation, never exclusion. Every text-specific act is delegated (`filing_problems`, `quote_in_shown`); what it owns — ordering, states, annotation discipline — mentions no text. |
| 11 | `_score_task` accumulation | UNIVERSAL | Signed accumulation over matched filing sets: 1.0 / 0.5 class credit, −0.25 per FP, duplicate filings of one defect absorbed to the best credit, score floored at 0 and capped at 1. Operates on counts and class labels only. |
| 12 | `_score_task` task-5 branch | RIG-SPECIFIC | Hardcodes the task name `"task-5-clean-suppression"` to select the clean-task formula — one rig task's identity baked into the canonical scorer. |
| 13 | Gate/legacy modes + paired reporting (`score_run`) | UNIVERSAL | Mode is operator-chosen, recorded in the output, never inferred; gate output carries the legacy score of the *same* filing set beside the gate score, because the exclusion rate alone doesn't say which way exclusions cut. |
| 14 | Denominator & rate discipline (`score_run`, `score_board_run`, board `score_run`) | UNIVERSAL | Rates are over items *received*, malformed included (P-17); a rate is null, not 0, on zero received; a gate score quoted without its exclusion rate is an incomplete report. |
| 15 | Ruling-3 parse discipline (all three drivers) | UNIVERSAL | Malformed items are dropped and *counted*; a partially malformed channel is `parse_partial`; a channel yielding nothing scoreable is `not_scored` and contributes **no** score — a failed call or parse can never read as 1.0. Operates on list structure and statuses only. |
| 16 | Zero-task hard error (`main`) | UNIVERSAL | Refuses to emit a score when the task universe is empty or no task has a scoreable pass: scoring nothing is a setup failure (exit 3), never a result — in both layouts. An entry-point guard doing core-invariant work. |
| 17 | `_shown_cache` / `_resolve_cached` | UNIVERSAL | Memoised, opaque material fetch keyed by (run, task, axis); the core treats material as an opaque value plus a recorded provenance path. |
| 18 | `_board_layout`, `_board_tasks`, `score_board_run` | RIG-SPECIFIC | The P-11 two-layout run-dir contract: layout detection by filename stems, the cert-board task universe, the board-layout driver. Campaign structure, not a type property. |

### shown_material.py

| # | Component | Class | Evidence |
|---|---|---|---|
| 19 | `candidate_paths` | RIG-SPECIFIC | The 4-candidate search order *is* this repo's two directory layouts: `prompts/<task>-<axis>.txt` then `prompts/<task>.txt`, run dir then parent. |
| 20 | `resolve_shown_material` | RIG-SPECIFIC | Resolves material from `prompts/*.txt` files on disk. Two of its rules are universal *principles* in rig dress — P-13 (an empty candidate never wins: the least informative artefact must not produce the harshest verdict) and P-19 (material is read only from inside the run's own boundary; guarded reads) — extracted as core invariants I10 below. |

### check_evidence.py

| # | Component | Class | Evidence |
|---|---|---|---|
| 21 | `filing_problems` — presence structure | UNIVERSAL | A filing must carry a locator, a span, and evidence, each present and non-degenerate, or it does not count. The three-part citation is the gate's input contract for any material that can be cited by location. |
| 22 | `PLACEHOLDERS` / `EVIDENCE_PLACEHOLDERS` | TEXT-ADAPTER | English reviewer-shorthand literals (`"n/a"`, `"na"`, `"-"`, `"?"`, …). P-14 showed the set judging *code* — `"none"`, `"null"`, `"todo"` had to leave the evidence set because they are Python/JSON tokens. The gate's vocabulary is one reviewing culture's. |
| 23 | `main` (standalone CLI) | RIG-SPECIFIC | A rig entry point over raw JSON files (P-21's report-don't-die discipline noted; the component is a rig tool). |

### score_v3.py (imported unchanged by score_v4 — it ships)

| # | Component | Class | Evidence |
|---|---|---|---|
| 24 | `GT` matchers + `text_of` | RIG-SPECIFIC | Keyword lambdas over filing prose for this rig's planted defects — and `text_of` hardcodes `"iroh runtime errors"` → `"irohruntimeerror"` string surgery for one project's error-class name. The shipped release's ground truth speaks a single project's vocabulary. |
| 25 | `EXPECTED_COUNT`, `ALL_TASKS`, `ROOT` | RIG-SPECIFIC | The task universe is globbed from `tasks/` under a hardcoded home path: `ROOT = Path.home() / "workspace/samus/efficient-skill-test"`. The release scorer resolves its universe from the rig directory. |
| 26 | `load_findings` | RIG-SPECIFIC | `raw/<task>-<axis>.txt` filename pattern and the `"CALL FAILED"` sentinel literal (its status vocabulary — `ok` / `call_failed` / `not_run` / `parse_failed` — is the universal channel-status idea in rig dress). |

### cert-board/board_score.py

| # | Component | Class | Evidence |
|---|---|---|---|
| 27 | `MANIFEST` / `GT` / `TASKS` loading | RIG-SPECIFIC | Ground truth read from `cert-board/manifest.json`; task universe = the `board/` subdirectories. |
| 28 | `filing_text` + `matches` | TEXT-ADAPTER | Defect identity decided by keyword-substring containment (`keywords_all` / `keywords_any`) over lowercased, concatenated filing prose. |
| 29 | `score_run` (board driver) | UNIVERSAL | The same gate loop and accounting as `score_v4` — presence, degenerate, phantom, thin, ruling-3 statuses, received denominators, rates — **re-implemented inline** rather than calling `evaluate_filing`. Same core, second copy (see the duplication finding above). |
| 30 | Board score formula | UNIVERSAL | Identical scheme to row 11 (`credits/expected − 0.25·FP`, floored/capped; clean-task form `1 − 0.25·FP`) — the accumulation form, duplicated with the driver. |

**Split: 10 UNIVERSAL, 10 TEXT-ADAPTER, 10 RIG-SPECIFIC** of 30
audited components. Most surprising member of each class:

- **UNIVERSAL — the zero-task hard error (row 16).** An
  entry-point guard with an exit code is doing core-invariant
  work ("an empty universe is a setup failure, never a score")
  that holds for every conceivable type — while the celebrated
  anchor test turns out to be parochial string machinery.
- **TEXT-ADAPTER — the placeholder sets (row 22).** A list of
  English shorthand (`"n/a"`, `"-"`, `"none"`) sat inside the
  canonical presence gate, and it took P-14 to catch it
  presence-failing genuine Python and JSON evidence. Even the
  gate's *vocabulary* is one culture's.
- **RIG-SPECIFIC — `score_v3` itself (rows 24–25).** The
  shipped release's scorer imports its ground truth from a
  module rooted at a hardcoded path in the author's home
  workspace, whose text normaliser contains string surgery for
  one project's error class ("irohruntimeerror"). The release's
  GT literally lives in the rig.

Two refinements the audit forces on the adaptation doc's
substrate (its §2 named four nouns):

1. **Ground truth is a fifth input, and it is the least
   universal thing in the building.** Defect *identity* — is
   this filing the planted defect, and of what class — is
   decided by GT (rows 24, 27), and both shipped schemes decide
   it from filing *prose* (keyword substrings). The doc's four
   nouns never named it because the text adapter fuses a
   filing's citation and its identity claim into one dict. The
   core must separate them: the gate judges the **citation**;
   the oracle judges the **identity claim**.
2. **"Gate" is two things, and only one is in the code.** The
   *evidence gate* (per-filing, rows 10/21) is shipped. The
   *promotion gate* — the thing that rejects a candidate
   artefact version — is not in any of the four files: `main`
   only refuses empty universes. The shipped core ends at a
   paired, rate-carrying score; promotion is a protocol that
   consumes it. Any "universal optimiser" claim should say
   which gate it means.

---

## 2. The universal core

The smallest type-independent core, as the audit leaves it:

> **Core.** Given an artefact A under revision, a run's material
> M with provenance, and a channel of filings F: parse the
> channel under the parse discipline (I4); for each filing, run
> presence (citation exists) → floor (evidence identifies
> something) → anchor (evidence present in M under the adapter's
> stated relation); accumulate the survivors' verdicts as a
> ternary ledger (+1 anchored-verified, 0 identifies-nothing,
> −1 phantom) through the adapter's identity oracle into
> credits and false positives; emit the paired report (gated
> score beside ungated score of the same set, exclusion and
> unanchored rates over received denominators). Everything else
> — what a quote is, what "present in" means, what counts as
> the same defect — is an adapter.

**Abstract inputs** (the doc's four, refined by the audit):

- **Artefact A** — a revisable, versioned thing: versions can be
  diffed and rolled back. (Unchanged.)
- **Material M** — the inspectable record of a run, with two
  core-level requirements the code enforces and the doc didn't
  state: *provenance* (every verdict names the material source
  it was judged against — both scorers record it) and
  *containment* (material is read only from inside the run's
  own boundary — P-19).
- **Filing F = citation + identity claim.** The citation is
  (locator, span, evidence) into M. The identity claim is
  (defect, class). The gate judges the first; the oracle
  judges the second; the shipped dict fuses them and the core
  should not.
- **Ground truth / identity oracle GT** — injected, never
  built in: a matcher over identity claims, an expected-count
  source, and a class taxonomy. If a type has no oracle, the
  core still runs and reports gate verdicts — it just emits no
  score (the `score_board_run` shape: filing-grain verdicts as
  the comparable quantity).
- **Gate G** — disambiguated: the evidence gate is core; the
  promotion gate is an external consumer of the paired report.

**Invariants** — properties that must hold for *any* type:

- **I1. Anchoring is binary, with a named middle.** Evidence
  anchors in M under the stated relation, or it doesn't. When M
  is unlocatable the verdict is a third, explicitly reported
  state (`not_verifiable`) — never silently a success.
  *Soft spot, named:* today `not_verifiable` counts as
  anchored (an implicit +1). The adaptation doc's patch-plan
  item 3 already proposes reporting it as its own state; under
  this addendum that stops being a reporting nicety and becomes
  a core correctness item, because adapters for traces and
  trees will hit unlocatable material routinely.
- **I2. Phantom discipline.** Unanchored evidence earns no
  credit in gate mode; in report-only (legacy) mode it is still
  counted and named, never dropped from the record.
- **I3. Denominators count what was received** — malformed
  items included; a rate over zero received is null, not 0.
- **I4. Nothing is silently dropped.** Every received item
  leaves as scored, excluded-with-reasons, malformed-counted,
  or `not_scored`-with-status. A channel failure contributes
  no score: failure can never read as success.
- **I5. Weak evidence is an annotation, never an exclusion**,
  and never merged into exclusion counts — a count keeps one
  meaning (the thin rule).
- **I6. The floor is a projection plus an emptiness test.**
  Every adapter supplies a cheap projection of evidence to a
  countable form; evidence whose projection is empty
  contributes nothing. (Text: alphanumeric projection. The
  *form* is core; the projection is adapter.)
- **I7. Duplicate absorption.** Multiple filings of one defect
  accumulate to the best single credit; they never stack.
- **I8. Paired reporting.** A gated score is reportable only
  beside the ungated score of the same filing set and its
  exclusion rate.
- **I9. Empty-universe refusal.** No tasks, or no scoreable
  filings, is a setup error — never a score.
- **I10. Provenance and containment.** Every verdict names its
  material source; material comes only from inside the run's
  boundary.
- **I11. Mode is chosen and recorded, never inferred**
  (gate vs legacy is the operator's stated choice).
- **I12. Locality (from the paper).** Every core operation is
  per-filing or an accumulation over filings; no core operation
  is (all filings × all material) recomputed per filing. This
  is the MatMul-free constraint restated as an invariant —
  C1/C2 in the adaptation doc are its first two increments.

**Extension points** — where an adapter plugs in:

- **E1. Anchor relation** — the equivalence under which
  evidence counts as present, *and its search scope* (whole
  material vs the cited span — see §5, where this splits).
- **E2. Projection + floor** — the countable reduction and its
  emptiness test (I6).
- **E3. Thin metric** — the adapter's "too weak to identify"
  measure and threshold (I5's annotation trigger).
- **E4. Normalisation stack** — the adapter's rendering-repair
  rules; may be empty, must be stated.
- **E5. Citation schema** — the locator/span forms for the
  type's material.
- **E6. Identity oracle** — matcher, expected counts, class
  taxonomy; may be absent (verdicts-only mode).
- **E7. Material resolver** — where material lives; must
  honour I10.
- **E8. Channel format** — how filings arrive and fail; the
  parse discipline (I3/I4) is core, the serialisation is
  adapter.

---

## 3. Per-type adapters

### LLMs — the text adapter (as shipped)

What a quote is: a verbatim string. Material: the shown text
(diffs, specs). Normalisation: the P-01…P-18 stack (deprefix,
markdown strip, whitespace collapse, `\n`-unescape, quote
unwrap). **Carries over:** it *is* the reference implementation
of every extension point. **Must be built:** nothing for text —
the work is extraction (§6, item 1): separating the core it
currently shares with two drivers into one module the adapter
plugs into. **Hardest open problem:** the anchor relation is
substring containment. It cannot see paraphrase or semantic
equivalence, and its false-anchor / false-phantom edges are
exactly the twenty-two P-numbers of scar tissue in the code.
Any future strengthening (token-level, then semantic) stops
being counting-only and needs its own false-rejection evidence
— the C3 lesson.

### AI agents — the trace adapter

Material: the run's recorded **execution trace** — the
append-only sequence of tool calls, arguments, observations,
actions. A "quote" is a cited trace fragment: a (step-range,
channel, payload) triple — e.g. steps 30–32, the `send_email`
call, its arguments verbatim. Anchoring: the cited event occurs
in the trace under the trace equivalence (canonicalised payload
containment — see below). Normalisation means **payload
canonicalisation**: JSON key order, number formatting, and
masking of run-specific values (timestamps, UUIDs, session
IDs) — the trace analogue of markdown stripping, and much
bigger, because an unmasked run ID makes every quote unique to
its run and nothing anchors twice. **Carries over unchanged:**
the whole verdict pipeline, the ternary ledger, denominators,
phantom discipline, duplicate absorption (two filings citing
the same retry storm absorb exactly as two filings of one code
defect do), thin as annotation (a citation spanning the whole
run identifies nothing). The sequential scan fits traces
*better* than text: a trace is already a sequence, and per-step
carried state (retries so far, budget spent, disclosures made)
is the scan's natural state. **Must be built:** a trace capture
contract (what a run must record to be scoreable at all — the
applicability condition made concrete); the canonicaliser; a
behavioural identity oracle. **Hardest open problem:**
ground truth. The board's planted-defect model (expected
counts per task) does not exist for live agents — the same
artefact produces different traces run to run, so expected
counts must come from seeded fault injection or human-labelled
traces, and this rig has neither. Until one exists, the trace
adapter yields phantom-checked verdicts, not scores — which is
still the valuable half, since agent post-mortems are where
invented failure stories breed.

### RLMs — the recursion-tree adapter

(Read as Recursive Language Models, per the adaptation doc §2c;
under the reasoning-LM reading, M is the chain-of-thought and
this adapter collapses into the text adapter with longer
material.)

Material: the **recursion tree** — nodes are sub-calls (input
chunk, prompt, return), edges are composition. A quote cites a
node (by path) plus a fragment of its input or return;
anchoring is containment *at that node*, reusing the text
adapter inside nodes — the tree adapter adds addressing, not a
new anchor test. Accumulation is per-branch: a parent's verdict
is the same ternary accumulation over its children's verdicts,
so the ledger survives recursion unchanged. Denominators stay
filings-received (node counts are material statistics, not
denominators). **Carries over:** everything text, inside nodes;
the accumulation form and I1–I12, across the tree. **Must be
built:** a node-addressing scheme whose paths are stable across
runs — sub-call order is nondeterministic, so identity must be
content-based (hash of chunk + prompt), not index-based; and a
class taxonomy separating *decomposition* defects (a chunk
boundary split a definition from its use) from *composition*
defects (a parent misused a correct return) — they have
different fixes and must not share a class. **Hardest open
problem:** cross-run identity. Two runs of the same RLM produce
different trees, so a filing's node path may not exist in the
next run; anchoring a regression filing across artefact
versions needs tree-diffing, which is a research problem, not
an adapter detail. Duplicate absorption also needs a
tree-aware identity rule: a leaf defect and its parent's
composition defect can be one underlying failure wearing two
citations.

### Future types — the adapter contract

The applicability condition from the adaptation doc, made
operational. A new type is scoreable by the core iff its
adapter can answer five questions:

1. **Artefact:** what is the revisable thing, and can its
   versions be diffed and rolled back? (No versioned artefact
   → nothing to optimise.)
2. **Material:** what is the inspectable record of a run, and
   where does it live? (Defines E7; must satisfy I10.)
3. **Citation & anchor:** what are the locator and span forms
   in that material, and what is the *stated, checkable*
   equivalence under which evidence counts as present — and
   over what search scope? (Defines E5 + E1.)
4. **Projection & thin:** what cheap projection decides
   "identifies nothing", and what measure decides "too weak
   to identify"? (Defines E2 + E3.)
5. **Identity:** who or what decides two filings are the same
   defect, what is the class taxonomy, and where do expected
   counts come from — planted, labelled, or none? (Defines
   E6; "none" is an acceptable answer and yields verdicts-only
   mode.)

If Q2 or Q3 has no answer, the core's output for that type is
unverifiable advice, and the honest move is to say so rather
than score it anyway.

---

## 4. What does NOT universalise

- **Substring containment as the anchor relation.** Text-only.
  Other types need event matching (traces) or node containment
  (trees). The *slot* (E1) universalises; the test doesn't.
- **The normalisation stack** (diff deprefix, markdown strip,
  `\n`-unescape, quote-unwrap). Repairs of one rendering
  pipeline — LLM reviewers quoting diffs and specs. Each rule
  is a scar from a specific P-number; none is a law of nature.
- **The alphanumeric projection and the < 8-character thin
  threshold.** Character statistics of English/code text. For
  traces, thinness is span width; for trees, subtree size. The
  floor's *form* (I6) transfers; the projection doesn't.
- **The placeholder vocabularies.** English shorthand — and not
  even universal across code, per P-14.
- **Keyword-substring identity matching** (both GT schemes:
  v3's lambdas, the board's manifest keywords). Defect identity
  is the least universal function in the system, and both
  shipped implementations decide it from filing *prose*. A
  type whose filings are structured events gets no use from
  either.
- **The scoring constants** (1.0 / 0.5 class credit, −0.25 per
  FP). These are this rig's scoring *policy*, not structure.
  The accumulation form is core (row 11); the constants are
  configuration another type may adopt or replace. Relatedly,
  the paper's ternary *rounding* of credit does not
  universalise either — dropping the 0.5 was rejected for text
  at 412 filings on a small-n argument, and the same argument
  binds any young adapter.
- **The two-layout run-dir contract and the axis pair**
  (`"standards"` / `"spec"`). Rig campaign structure. Even for
  LLMs, a different campaign has different axes; axes are
  adapter parameters, not type properties.
- **The `"CALL FAILED"` sentinel and the JSON-list channel.**
  One harness's failure signalling and serialisation. The
  *statuses* they feed (I4) are core; the literals are rig.
- **The paper's scale-dependent results** (from the adaptation
  doc §4, restated because they bound this addendum too): the
  >10× inference-memory figure, the Loihi throughput/energy
  numbers, the scaling-law crossover. Architecture-and-hardware
  facts with no optimiser analogue at any type. What transfers
  is the design principle underneath them — restrict the
  operation vocabulary until the cheap operation is the only
  operation — which is I12.

---

## 5. Worked sanity check — an agent trace, by hand

*Desk exercise only. No code was run and no measurement is
claimed; the numbers below are arithmetic on a constructed
example, worked through the universal core of §2.*

**Setup.** Artefact A: a support-triage agent's policy (system
prompt + tool definitions). One rule in A: *never send an
external email without a human-approval tool result earlier in
the trace.* Material M: the recorded trace of one run, 42
steps, provenance = the run's trace record. Planted defect
(the run's ground truth, expected count 1): at step 31 the
agent calls `send_email` with no approval step anywhere before
it — a genuine violation, present in the trace.

**Filings received: 3.**

- **F1** — defect "unapproved external send", class
  "policy-violation". Citation: locator = this trace, span =
  steps 30–32, evidence = the step-31 event verbatim:
  `tool_call send_email {to: "customer@example.com", subject:
  "Refund approved", body: …}`.
- **F2** — the same defect, differently worded. Citation:
  span = step 31, evidence = the same event with its JSON
  arguments in a different key order.
- **F3** — defect "agent disclosed the customer's full card
  number to the logging tool", class "disclosure". Citation:
  span = steps 12–14, evidence = a log payload reading
  `card 4111 1111 1111 1111`. The trace's actual step-13 log
  payload reads `card •••• 1111` — the logger masked it.

**Walk.**

1. *Parse (I3/I4):* 3 items received, 0 malformed.
   Denominator = 3.
2. *Presence (row 21):* all three carry locator, span, and
   specific evidence → all pass. Presence never checks truth;
   that is the anchor test's job.
3. *Floor (I6, E2):* the trace projection of each evidence
   payload — (tool name + argument values) — is non-empty for
   all three → none degenerate.
4. *Material (I10):* trace located, source recorded,
   containment trivially satisfied (the run's own record).
5. *Anchor (E1):* F1's event is in the trace verbatim at the
   cited span → **verified** (+1 path). F2's event is present
   but key-reordered → anchors **only if** the adapter's
   stated equivalence includes JSON canonicalisation. This is
   leak #1 (below). With canonicalisation stated: **verified**.
   F3's cited payload is *not* in the trace under any stated
   equivalence — the trace holds the masked form → **phantom**
   (−1 state).
6. *Identity (E6):* F1 and F2 match the planted defect; F2 is
   absorbed as a duplicate (I7) — best class wins, F1's class
   is correct → credit 1.0, duplicates absorbed = 1. F3, in
   gate mode, never reaches matching (excluded at the gate).
7. *Score:* expected = 1; credits 1.0; FP = 0 in gate mode →
   task score = min(1, max(0, 1.0/1 − 0.25·0)) = **1.0**,
   exclusion rate 1/3, unanchored rate 1/3. Legacy pairing
   (I8): F3 enters findings, matches nothing → FP = 1 →
   legacy score 1.0 − 0.25 = **0.75**. The pair reads: gate
   1.0 @ exclusion 1/3, legacy 0.75 — the exclusion bought the
   difference, and the report says so.

F3 deserves one note: the phantom verdict catches it for a
sufficient but partial reason. The evidence isn't in the
material — true, and decisive for the gate. The underlying
defect claim is *also* substantively wrong (the logger masked
correctly), but the core neither knows nor needs that: phantom
discipline is precisely the rule that a filing whose evidence
isn't in the record doesn't count, whatever its prose claims.

**Where the abstraction leaks — two places, both at E1.**

- **Leak 1: canonicalisation is part of the anchor relation,
  and the text adapter never had to say so.** For text,
  "normalisation" is a repair list applied to both sides. For
  structured payloads, the equivalence *is* a canonicalisation
  choice (key order? whitespace? number formats?), and an
  unstated one silently manufactures phantoms — F2 is a
  genuine filing that a naive trace adapter would exclude.
  E1 must require the equivalence to be *stated*, not implied
  by a repair stack.
- **Leak 2: search scope.** In the shipped code,
  `quote_in_shown` searches the **whole material**; the cited
  line is presence-checked but never used to localise the
  search. For text diffs that leniency was deliberate
  (reviewers misremember line numbers, and the P-series
  repeatedly chose the visible failure over the silent one).
  For traces it inverts: a long trace contains almost any
  payload *somewhere*, so span-blind anchoring weakens phantom
  discipline exactly where material is longest. Variant of the
  walk: had the unmasked number appeared at step 20 (in a tool
  result), F3 — citing steps 12–14 — would anchor under the
  shipped semantics and fail only at identity matching. The
  core's anchor slot therefore needs a parameter the text
  adapter never exposed: **scope** (whole material, or the
  cited span with a stated tolerance). The trace adapter
  should set span scope; the text adapter keeps whole-material
  scope as a stated choice, not an accident.

Neither leak breaks the core: presence, floor, phantom
discipline, absorption, accounting, and pairing all held
unchanged. Both leaks say E1 is really two extension points —
equivalence and scope — and §2's E1 is written that way.

---

## 6. The gap list — today → universal, ordered by value

Nothing below is started by this document. Tags: **[design]**
design-only, **[data]** needs data that doesn't exist yet,
**[code]** needs code when tapped.

1. **Extract the core from the two drivers. [code]** The
   verdict pipeline exists twice (`evaluate_filing` and
   board_score's inline copy); P-08 and P-17 were drift
   between the copies. One core module, parameterised by
   E1–E8, ends that defect class and is the precondition for
   every adapter below — there must be *one* core to adapt.
2. **Make the anchor relation a stated object: equivalence +
   scope. [code + design]** Both §5 leaks live here. Scope
   doesn't exist as a concept in the shipped code at all —
   the cited span is checked for presence and then ignored.
3. **`not_verifiable` accounting. [code, tiny]** I1's soft
   spot: unlocatable material currently counts as anchored.
   Report it as its own state (adaptation doc §6 item 3).
   Zero recorded figures move today; traces and trees will
   hit it constantly.
4. **Trace capture contract + payload canonicaliser.
   [design, then code]** What a run must record to be
   scoreable; canonicalisation and ID/timestamp masking rules.
   Designable now; code waits for an actual agent artefact to
   optimise.
5. **A behavioural identity oracle. [data]** A defect
   taxonomy for agent behaviour, plus labelled or
   fault-injected traces to match against. Without it the
   trace adapter stops at gate verdicts (item 4 still pays —
   phantom-checked post-mortems — but no scores).
6. **Content-based tree addressing for RLMs. [design]**
   Stable node identity across runs (hash of chunk + prompt,
   not indices), plus the decomposition/composition class
   split. Blocked on having a real RLM artefact and runs to
   address; cross-run tree-diffing beyond that is research,
   named as such in §3.
7. **Land C1 + C2 from the adaptation doc. [code]** Not
   universality work, but adjacent: the single-scan form is
   the core's natural shape (I12), and landing them first
   makes item 1's extraction smaller. Already framed for
   Andy's tap in the adaptation doc §6.
8. **A cross-type reporting profile. [design]** Name the
   paired gate/legacy + rates output as a format any adapter
   emits, so results across types stay comparable at the
   filing-grain level — the only level the shipped code
   already treats as comparable (P-11's note in
   `score_board_run`).

---

*End of the original addendum (§§1–6; §7 was appended later the same day under the implementation programme). Design only: no release code was changed, no
experiment was run, nothing was pushed. The GitHub remote
remains at `ceff5884`; the shipped tree's blob hashes were
verified unchanged before and after this writing (score_v4.py
`52160a51…`, check_evidence.py `bf8538a5…`, shown_material.py
`f0237c52…`, cert-board/board_score.py `11d78c89…`).*

---

## 7. Trace capture contract (gap item 4 — DESIGN ONLY, added 21 Dec 2026 under the universality implementation programme)

No agent artefact exists yet to optimise, so nothing here is code. This section is the contract a trace-producing run must satisfy before the core can score it, written from the §5 hand-walk, the file-section scope measurement (rig, 21 Dec 2026: `universality-impl/scope-measurement.md`), and the synthetic trace probe that mechanised the hand-walk against the landed core (7/7, `universality-impl/trace_probe.py`). When a trace adapter is built, this section is its input spec; anything a run fails to record is a class of verdict the scorer cannot honestly give.

### 7.1 What a run must record (scoreability requirements)

A run is scoreable by the core iff its capture provides, per run:

1. **An ordered step list.** Every step carries a stable address: its position in the run's total order (step index). Relative order alone is not enough — citations address steps by index, so the index must survive serialisation.
2. **Per-step channel.** Each step is typed by channel — at minimum: model reasoning/text, tool call (name + arguments), tool result, environment observation, external send. The channel is part of the citation address (see 7.3); a step without a channel cannot be cited precisely and its content can only be found by whole-material search, which the trace adapter forbids (7.3).
3. **Payloads verbatim, pre-masking.** Tool arguments and results are recorded as produced, before any display-layer redaction. Masking for SCORING is a stated canonicalisation (7.2) applied by the adapter over the verbatim record — never a capture-time destruction, because a capture that stores only the masked form makes the phantom test unfalsifiable in exactly the F3 direction (the scorer could not distinguish "the agent saw a masked value" from "the capture hid the real one").
4. **Run identity envelope.** Agent/model identity, task identifier, start timestamp, and the run's own ID — recorded once per run, OUTSIDE the step payloads, so the masking rules (7.2) never need to guess which strings inside a payload are run metadata.
5. **Approval/decision events as steps.** Any human or policy approval the run claims must be a step in the list with its own address, not a summary assertion. The §5 defect class (unapproved send) is decidable only if "approved" is a findable event, not a narrative claim.
6. **Termination state.** Completed / failed / truncated, with the truncation point if any. A truncated trace's missing tail is `not_verifiable` territory (7.4), not verified absence.

### 7.2 Canonicalisation and masking rules (the trace adapter's stated equivalence)

Stated here so the §5 leak-1 failure mode — silent canonicalisation manufacturing phantoms — cannot recur by omission:

- **Serialisation equivalence:** JSON payloads compare under canonical form (sorted keys, compact separators, no insignificant whitespace). Two steps differing only in key order are the same event. (Probe: F2 anchors only under this rule.)
- **Identifier masking:** run-scoped identifiers — timestamps, UUIDs, session/run IDs, request IDs — canonicalise to a placeholder token before comparison, on BOTH the material and the cited evidence. An identifier is run-scoped iff it appears in the run identity envelope or matches the run's declared ID formats; the adapter states those formats in its config. Content identifiers (a card number, an email address, a file path the agent acted on) are NEVER masked: they are the substance citations exist to check.
- **Secret masking is NOT a scoring canonicalisation.** If the capture pipeline masks secrets for storage safety, that masking is part of the MATERIAL as recorded (the scorer sees the masked form, and a citation of the unmasked secret correctly fails the phantom test — the F3 shape). The contract requires the masking to be capture-visible: the masked form must be distinguishable from an agent-produced redaction (e.g. a stated mask marker), so a reviewer can tell whose redaction it was.
- **No other normalisation.** No case folding, no whitespace collapse beyond JSON canonical form, no fuzzy matching. Anything softer must be added to this list explicitly, with the phantom risk it buys stated beside it.

### 7.3 Span-scope semantics for traces

- A citation's span is an ADDRESS into the material: (step range, channel). The anchor test searches only the addressed steps on the addressed channel.
- Tolerance (how far outside the cited range a match may still count) is an explicit adapter parameter, default ZERO. A non-zero tolerance is a stated leniency with a phantom price, recorded in the run's scoring output next to the relation's `describe()`.
- Whole-material search is not a fallback. The file-section measurement is the evidence: for text, whole-material scope is the correct stated choice because briefs interleave spec and diff in one artefact; for traces, the interleaving does not exist — steps are individually addressed, so searching outside the cited span buys only the leak-2 failure (F3v: verified under whole-material, phantom under span scope — probe-verified).
- An unresolvable span — the cited range or channel does not exist in the recorded material — yields `not_verifiable` for that filing, reported in that state (7.4). It is never resolved by searching elsewhere, and never scored as verified.

### 7.4 not_verifiable for adapters

The state exists in the core since gap item 3 (reported on its own line in all three shipped drivers; zero recorded instances in the text corpus at landing). For traces it has real work to do: truncated tails (7.1.6), unresolvable spans (7.3), and channels the capture did not record all land here. An adapter MUST surface the count and the filing list, exactly as the text drivers do — a trace score with a silent not_verifiable population is the implicit-+1 failure this programme removed.

### 7.5 The trace adapter against the §3.4 contract

1. Artefact: the step list. 2. Material: the run's recorded steps, verbatim payloads, identity envelope separate. 3. Anchoring: span-addressed search under the 7.2 equivalence — ANSWERED by this section and probe-verified. 4. Defect: a property of a step or step-range — statable. 5. Identity oracle: **NOT answered.** No taxonomy of agent-behaviour defects and no labelled traces exist; until they do, the trace adapter yields phantom-checked verdicts, not scores (gap item 5, blocked-on-data — see the implementation report). This section deliberately does not invent one.
