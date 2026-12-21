# MatMul-Free Skill Optimizer — an adaptation of arXiv:2406.02528

**Status: LOCAL ONLY, unpushed, awaiting Andy's review (21 Dec 2026).**
No release code was changed for this document. All experiments ran in
the rig (`~/workspace/samus/efficient-skill-test/matmul-free-exp/`)
against Skill Optimizer's own recorded runs. The shipped release is
untouched; §6 is a patch *plan* — Andy taps before any of it lands.

**The paper.** Rui-Jie Zhu et al., "Scalable MatMul-free Language
Modeling", arXiv:2406.02528 (v7, 25 Jul 2025). Its mechanisms, in
brief: (1) every dense layer's weights are ternarized to
{−1, 0, +1} (BitLinear), so a matrix multiply degenerates into
signed accumulation — additions and negations only; (2) self-attention
is replaced by the MLGRU, a linearised gated recurrent unit whose
token mixing uses element-wise products and a cumulative scan —
h_t = f_t ⊙ h_{t−1} + (1 − f_t) ⊙ c_t — giving O(T·d) total compute
and O(d) constant memory over a sequence, against attention's
O(T²·d) compute and a KV cache that grows with T; (3) channel mixing
is a GLU whose three dense transforms are likewise ternary; (4) a
fused BitLinear kernel (RMSNorm + quantisation + accumulation in one
on-chip pass) is where much of the measured saving actually comes
from — the win is *data movement*, not arithmetic. Author-reported
outcomes (their measurements, not ours): zero-shot parity trending
with Transformer++ up to 2.7B parameters (average 49.9 vs 50.7 across
six tasks at 2.7B); training memory 82 GB → 32 GB (−61.0%, fused vs
vanilla BitLinear, 1.3B model, A100); inference memory 4.19 GB vs
48.50 GB at 13B (that size simulated); on Intel Loihi 2, 59.4
tokens/s at 70.8 mJ/token for generation — ≥ 4× throughput and
≥ 10× less energy than the Jetson Orin Nano baselines they ran.

One lineage note, for the record only: first author Rui-Jie Zhu is
also first author of the tokenomics paper (arXiv:2606.24616) whose
claims were desk-tested against this rig earlier in Dec 2026. Same
lab, same doctrine applies: compass, not map.

---

## 1. The optimiser's "MatMul" — named and measured

In the paper, MatMul is the dense operation everything else pays
for. In Skill Optimizer, the dense operations are not arithmetic —
they are **re-reads and re-evaluations**: the same bytes pushed
through the same machinery once per unit of work, with nothing
carried forward. Five of them, in descending order of measured cost:

**(a) Whole-context reviewer re-evaluation per candidate edit —
the dominant cost.** Every candidate skill version is scored by
re-running a reviewer over every task with the full prompt (brief +
skill + task material) re-sent from zero. Measured on the three
recorded Groq campaigns in the rig (groq-run, hybrid-run,
offloaded-run, 14–15 Dec 2026): 28 reviewer passes, 31,820 tokens
total (17,971 prompt + 13,849 completion), producing 31 scored
dict filings — **≈ 1,026 tokens per scored filing** over that
window. Prompt tokens per pass ran 615–1,131. The cert-board
campaign has the same shape at board scale: per rep, 45,646 bytes
(variant-a prompts) and 33,598 bytes (variant-b prompts) are
shipped to reviewers for 24 tasks, and every new variant or rep
pays it again in full. Nothing about pass *k* is reused in pass
*k+1* — this is the optimiser's attention-with-no-cache.

**(b) Per-filing whole-material re-normalisation in the evidence
check.** `quote_in_shown` re-derives the material's normal forms
(deprefix, markdown-strip, whitespace-collapse, line lists) for
*every filing, for every candidate form of its quote*. Measured
by instrumenting one baseline scoring pass over the recorded
corpus (412 dict filings: 381 cert-board across variant-a/b and
rep2, 31 rig; 82 distinct materials, 161,086 bytes of distinct
material): the pass pushed **3,390,777 bytes through the
normalisers — 21.0× the distinct material size — 8,230 bytes of
normalisation work per filing** against materials averaging
~1,964 bytes. The material is re-read twenty-one times so it can
be read once.

**(c) The gate/legacy pair is scored as two full passes.**
`score_run` in gate mode recursively calls itself with
`legacy=True`, so every filing's evidence check runs twice to
produce the paired figures the protocol (rightly) requires.
Measured exactly: 22 vs 11, 24 vs 12, 16 vs 8 `evaluate_filing`
calls on the three recorded rig runs — a factor of exactly 2.

**(d) Findings × ground-truth matching in `_score_task`.** A
genuine all-pairs loop (each finding tested against each planted
defect's matcher for its task). It is named for completeness and
immediately acquitted: the sets are small (≤ 113 filings, ≤ 16
planted findings per task on the board) and the whole board
variant scores in ~0.17 s wall on this VM. Bounded, cheap, not
the problem.

**(e) Rep multiplication in `vote.py`.** Majority voting across
reps multiplies reviewer passes by the rep count. This one is a
cost paid *on purpose* — it is the protocol's noise control, and
the test-protocol's caveat regime depends on it. The adaptation
does not propose touching it; it is listed so the ledger of dense
operations is complete.

The honest summary of (a)–(e): **the optimiser's cost centre is
reviewer tokens (a), and its structural disease is the same as
the paper's — not expensive operations, but repeated movement of
the same data.** Scorer-side wall time (b, c) is small in
absolute terms at today's scale; it is treated below because it
is the part that can be desk-tested to a verdict, and because its
cost grows as filings × material bytes, which is exactly the
direction real agent traces (see §2b) push.

## 2. The abstract substrate, and the four instantiations

Strip the optimiser to what it actually operates on:

- an **artefact** A — the revisable thing (text, config, policy);
- **material** M — the recorded run output a reviewer was shown
  (or that a run produced), against which claims are checked;
- a **filing** — a claimed defect in A, carrying evidence that
  must *anchor* in M: the quoted evidence must be locatable in
  the material under stated normalisations, or the filing is
  phantom and does not count;
- a **gate** — checks that can fail a candidate version of A
  before it is promoted.

Everything in the shipped optimiser — presence tests, the
degenerate floor, the thin annotation, the phantom check, credit
accumulation — is defined over these four nouns and nothing
LLM-specific. That is what makes the generalisation below a
relabeling of load-bearing parts rather than a metaphor.

**(a) LLMs (as shipped).** A = skill/prompt text. M = task
material (diffs, specs) plus the reviewer's shown context.
Filings = defect reports with verbatim code quotes. Gate = the
rescore gate + evidence gate. This is the current system,
unchanged.

**(b) AI agents.** A = the agent's policy artefact: its system
prompt, tool definitions, planner config, guardrail text. M =
**execution traces** — the recorded sequence of tool calls,
arguments, observations and actions for a run. A filing = a
claimed behavioural defect ("the agent retried a failing call
five times", "it disclosed X to tool Y") whose evidence quote
must anchor *in the trace*: the cited call, arguments or
observation must be locatable verbatim (under the same
normalisation discipline) in the recorded trace, or the claim is
phantom. This is a stricter and more valuable discipline for
agents than for text review, because agent post-mortems are
exactly where plausible-but-invented failure stories breed. The
sequential form (§3) fits agents *better* than it fits static
text: a trace is already a sequence, so the scan is over the
artefact's native shape, and per-step state (retries so far,
budget spent, disclosures made) is precisely the carried state
the scan accumulates. Gate = replay of the failing trace prefix
in a sandbox, or a recorded-trace regression suite.

**(c) RLMs — read as Recursive Language Models** (Zhang et al.,
2025: the model treats its own context as an external
environment, decomposing a problem and recursively calling
itself over chunks, with the transcript of sub-calls as the
working record). Under this reading: A = the decomposition
policy — the prompts/heuristics that decide how context is
chunked and sub-calls are composed. M = the **recursion tree**:
the transcript of sub-calls, their inputs, and their returns.
A filing = a claimed defect in the decomposition (a chunk
boundary that split a definition from its use; a sub-call whose
return was mis-composed) whose evidence must anchor in the
sub-call transcript. The scan recurses with the tree: state is
carried per branch, and a parent's verdict is an accumulation
over its children's ternary verdicts — the accumulation form
survives recursion unchanged, which is the strongest evidence
the substrate is the right one. (Alternative reading, one line:
if "RLM" means *reasoning* language model, M is the
chain-of-thought instead of a recursion tree and nothing else in
the machinery changes.)

**(d) Future / unknown system types — the applicability
condition.** The machinery applies to a system type if and only
if all three hold: (i) the system exposes a **revisable
artefact** whose versions can be diffed and rolled back;
(ii) its runs produce **inspectable material** against which a
claimed defect's evidence can be anchored under a stated
equivalence (verbatim today; a future type may need a different
anchor relation, but it must be *stated and checkable*, not
vibes); (iii) there exists a **gate** — some check, replay or
test that can fail a candidate artefact before promotion. If any
leg fails, the optimiser's output for that type degrades to
unverifiable advice, and the honest move is to say so rather
than to score it anyway. This is a condition, not a hope: a
system with no inspectable material cannot have phantom-checked
filings, full stop.

## 3. Mechanism mapping

**Ternary weights → three-state evidence accounting.** The
paper's move is to make every weight one of {−1, 0, +1} so the
aggregate is a pure signed accumulation and zero-weight terms
cost nothing. The optimiser's verdict layer is *already*
ternary-shaped, and saying so precisely matters:

| filing outcome (today) | ternary state | effect on the sum |
|---|---|---|
| anchored, phantom check **verified** | **+1** | eligible for credit (1.0 right class / 0.5 wrong class) |
| presence-failed or **degenerate** (zero-alphanumeric projection) | **0** | excluded (gate) or reported-only (legacy); contributes nothing |
| **phantom** — evidence not in the material | **−1** | excluded in gate mode; in legacy accounting it is the FP-risk term (−0.25 each if scored) |

What is the same: the accumulation in `_score_task` is already
additions over signed terms; no filing's contribution is ever a
product of two filing-level quantities. What is genuinely new in
this adaptation: (1) naming the three states as the *only*
verdict currency, so every future aggregate (per-agent,
per-branch-of-recursion, per-rep) is the same accumulation —
this is what lets §2(b)/(c) reuse the scorer unchanged in
shape; (2) the dual-ledger scan of candidate C2 — gate and
legacy are two accumulations over one ternary stream, so the
second pass in §1(c) is not a re-check but a re-*sum*, and can
be folded into the first; (3) one deliberate non-adoption: the
0.5 wrong-class credit is a fractional weight the ternary scheme
would round away. We keep it. It carries real information (the
defect is real, the label is wrong) that a pure {−1, 0, +1}
scheme would have to spend a second channel to recover — the
paper accepts exactly this kind of loss at 370M scale and
recovers it with scale; at 412 filings we cannot, so the
fraction stays. Also recorded: `not_verifiable` (material not
locatable → filing anchored by default) is today an implicit
+1; under ternary discipline it should be *reported* as an
unknown, not silently summed as a positive. No recorded run in
the corpus produced a `not_verifiable` verdict (0 of 412), so
this is a definitional tightening for the patch plan, not a
measured correction.

**MLGRU scan → sequential/streaming scoring.** Replace "for each
filing, re-derive the world" with one pass that carries state.
The scan over a run's filings, in filing order, carries
h = (the material's prepared normal forms; the per-defect credit
accumulator; the ternary ledger). Three gates decide what
enters and leaves the state, and they map one-to-one onto parts
that already exist: the **presence gate** (`filing_problems`) is
the input gate — a filing that fails it never touches the
material; the **degenerate gate** (zero alphanumeric projection)
is the forget gate's zero — the term is dropped from the
accumulation at zero further cost; the **thin flag** is the
output gate — it modulates how a verdict is *reported* (named,
counted separately) without changing the state update, exactly
as the MLGRU's output gate g_t modulates o_t without entering
the recurrence. Candidates C1 and C2 below are the first two
increments of this scan; neither changes a single verdict.

**Element-wise-only → a constraint vocabulary.** The discipline
to import is not "no MatMul" (we have none) but: *optimiser
operations must be local to one evidence unit, composable by
accumulation, and priced per unit* — no operation whose cost is
(all units × all material) recomputed per unit. Where the
current code already satisfies it: the alphanumeric projection
is a true quantisation step — it reduces a quote to a counting
problem (additions over characters) before any string machinery
runs, and the degenerate/thin decisions are made from the
projection alone; the presence tests are per-filing and O(filing);
the line fallback is an order-only subsequence test, not a cross
product. Where it violates it: §1(b) (per-filing whole-material
re-normalisation — the material side is re-processed per unit),
§1(c) (the dual full passes), and §1(a) (the reviewer loop
re-sends the whole context per candidate — the largest violation
and the one this doc can only bound, not fix; see C4).

## 4. The paper's efficiency claims, translated honestly

"Memory" for an optimiser is **bytes that must be resident or
re-sent per unit of work**: distinct material bytes (161,086 B
across the recorded corpus) and reviewer prompt tokens (615–1,131
per pass, recorded). "Energy" is **tokens burned and wall time**
— ≈ 1,026 tokens per scored filing over the three recorded Groq
campaigns; 0.17 s wall per board variant for the scorer. No
joules are measured anywhere in this pipeline, and none will be
claimed.

- **−61% training memory (fused vs vanilla BitLinear):**
  *transfers in kind, not in size.* The paper's saving is a
  data-movement effect (fuse the passes, read the activation
  once), and its exact analogue here is C1: eliminating the
  21.0× normalisation re-read. Our measured effect is on the
  evidence phase's time (C1 below), not on any memory figure —
  at our scale nothing is memory-bound, and quoting "61%" in
  either direction would be theatre.
- **>10× inference memory:** *does not transfer.* That figure is
  KV-cache elimination at 13B simulated scale. Our scorer keeps
  no per-token growing state, and the reviewer-side analogue
  (not re-sending context) is bounded by the measured shared
  prefix of recorded prompts — 612 of ~3,935 chars (15.6%,
  standards axis) and 394 of ~1,819 chars (21.7%, spec axis) in
  the hybrid-run prompts — i.e. a ceiling near 1.2×, not 10×.
- **4× throughput / 10× energy on Loihi 2:** *does not
  transfer.* It is an architecture–hardware co-design result
  (asynchronous neurocores executing exactly the operations the
  model was restricted to). What transfers is the *design
  principle* underneath it: restrict the operation vocabulary
  until the cheap operation is the only operation, and the
  system runs well on whatever substrate it lands on — for us,
  this VM and CI, no accelerators, which §3's constraint
  vocabulary states.
- **Parity at scale / the 10²³-FLOP crossover projection:**
  *no analogue.* It is an author-reported projection about
  neural training. Our entire recorded corpus is 412 filings;
  at this scale asymptotics are irrelevant and constants —
  re-reads, duplicate passes — are the whole game. Anyone
  quoting a scaling law at 412 filings is selling something.

## 5. Candidate improvements — desk-tested in the rig

All experiments: `~/workspace/samus/efficient-skill-test/
matmul-free-exp/exp_matmul_free.py`, run 21 Dec 2026 on this VM
against the recorded corpus above. Quality gate for C1/C2:
verdict identity with the shipped scorer. Nothing here has
touched the release.

**C1 — Fused prepared material (the Fused-BitLinear analogue).**
Compute each material's normal forms once per (task, axis),
cache them beside the existing `_shown_cache`, and let
`quote_in_shown` consume the prepared forms. *Result:* **0 of
412 recorded filings changed verdict.** Evidence-phase time:
0.283 → 0.067 ms per filing on a cold pass (4.2×), and
0.262 → 0.014 ms per filing in the warm, repeat-scoring pattern
the rescore gate actually runs (18.7×). Stated plainly: the
absolute stakes are small today (a full board variant scores in
~0.17 s), and the value is structural — it removes the
filings × material-bytes growth term before agent traces (§2b)
make materials long.

**C2 — Single-pass dual accounting (the ternary-accumulation
analogue).** One evidence pass carrying two accumulators — the
gate ledger and the legacy ledger — replacing `score_run`'s
recursive second pass; `_score_task` runs per mode on the two
finding sets (matching is cheap; the evidence check was the
dense part). *Result:* **outputs identical to the shipped
scorer on all three recorded rig runs** (per-task scores,
credits, FPs, paired gate/legacy scores, board means), with
`evaluate_filing` calls exactly halved (22→11, 24→12, 16→8)
and wall time 0.004→0.001 s, 0.016→0.001 s, 0.004→0.001 s on
runs of 11, 12 and 8 filings respectively. The call count is
the robust figure; the wall times are at timer resolution's
mercy at this size.

**C3 — Projection pre-filter (ternary counting as a necessary
condition).** A quote whose alphanumeric-projection character
multiset is not contained in the material's projection multiset
cannot anchor by any existing path, so the expensive normalised
substring machinery could be skipped for such filings.
*Result:* **null.** The filter is sound — 0 false rejections
across all 184 recorded filings that reach the phantom check
(171 verified in the main corpus, 13 in the gate's negative-test
fixture) — but it rejects **0 of the 1 recorded phantom failures**
(the negative-test's injected phantom), and the main corpus
contains no phantom failures at all under current code (of 412
filings: 171 verified, 241 presence-failed upstream, 0 failed
the phantom check). Realistic phantoms are fabricated *from the
material's own alphabet*, so a character-counting filter cannot
see them. A stronger (token- or n-gram-level) filter would no
longer be counting-only and would need its own false-rejection
evidence. **Recommendation: do not land.** Recorded here as a
tested-and-rejected candidate so it is not re-proposed on the
paper's authority alone.

**C4 — Sequential state-carrying review (the MLGRU analogue on
the reviewer side).** Review a run's tasks in one session that
carries state forward (defects already filed, material already
seen) instead of independent full-context passes, attacking
§1(a), the real cost centre. *Result:* **not desk-testable with
existing data** — every recorded run used independent passes, so
there is no recorded state-carrying run to compare scores
against, and this order does not run live reviewers. The
measured ceiling components: the within-axis shared prompt
prefix is 15.6% (standards) / 21.7% (spec) of mean prompt chars
in the recorded hybrid-run prompts, so naive prefix reuse
bounds the saving near a fifth of prompt tokens; a genuine
state-carrying session could do better (later tasks' material
need not be re-shown where it overlaps) but by an amount no
recorded data speaks to. What would settle it: one paired live
campaign — same tasks, same candidate skill, independent passes
vs state-carrying session — scored under the protocol's existing
noise caveats, comparing board mean and tokens per scored
filing. Until that exists, C4 is a hypothesis with a price tag
unknown, and it is presented as exactly that.

## 6. Patch plan — for Andy's tap, ordered by measured value

1. **C1, fused prepared material** — land in `score_v4.py`
   (prepared-forms cache beside `_shown_cache`; `quote_in_shown`
   consumes it). Measured: 0/412 verdict changes; evidence phase
   4.2× cold / 18.7× warm. Gate: rescore-v4 gate must stay
   green, board figures byte-identical.
2. **C2, single-pass dual accounting** — land in `score_run`
   (delete the recursive legacy re-run; accumulate both ledgers
   in one pass). Measured: identical outputs on all recorded
   rig runs; evidence checks exactly halved. Same gate.
3. **Reporting tightening (from §3)** — count `not_verifiable`
   as its own reported state, never silently inside the
   anchored total. No recorded figure moves (0 instances in the
   corpus); it is a definitional fix that costs nothing now and
   prevents a quiet +1 later, when agent traces make missing
   material common.
4. **C4** — proposal only. No code. Settle by paired live
   campaign or not at all.
5. **C3** — do not land (null result, §5). Recorded in the
   buffer as tested-and-rejected.

Items 1–3 are rig-verified or definitional; none is landed by
this document. The release stays exactly as pushed until Andy
says otherwise.
