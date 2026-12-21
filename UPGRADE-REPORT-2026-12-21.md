# Skill Optimizer — Upgrade Report, 21 Dec 2026

**Order:** Andy, 21 Dec 2026 (voice call) — upgrade Skill Optimizer
and test it today; install into Samus's harness only after this
report (the install step is *not* done here; variants are staged,
nothing was copied into `~/workspace/custom-skills/`, nothing was
pushed anywhere). Additions on the same call: a research-papers
sweep, and Groq authorised for public grunt work only.

**Before state (verified 21 Dec 2026, before any change):**
v3 regression gate `PASS (101 checks, 0 failures)`; rescore-v4
gate `PASS (0 failures)` (both rig-only, recorded); bundled example `PASS — task 1 scores
1.000 in gate mode`. Release and rig copies of all five scripts
byte-identical.

---

## Lever 1 — Gate loophole: exclusion rate on every score ✅ LANDED

**The hole (README, Honest limits):** in gate mode, a filing that
fails the evidence check is excluded before scoring, so uncited
noise cost nothing — a task that would score 0.75 with the filing
counted read 1.0 with it excluded.

**The fix:** `score_v4.py` (rig copy edited, staged byte-identical
to the release) now computes, per task and board-wide:

- `exclusion_rate` = filings excluded by the gate / filings received
  (structurally 0 in legacy mode, which excludes nothing);
- `unanchored_rate` = filings that failed the evidence check /
  filings received (counted in both modes);
- plus `total_filings` and `excluded_filings` counts on the face of
  the output.

Scoring maths is **unchanged** — the rates are computed from counts
the scorer already tracked. One reporting field was corrected in
passing and is flagged here per the work order: per-task
`unanchored_reported` in legacy mode previously read the gate-mode
exclusion counter (always 0 in legacy, i.e. wrong); it now counts
the filings actually reported. No score, credit, FP count, or board
mean moved — proven by the gates below.

**Reporting guidance:** `test-protocol.md` gains a section
("Exclusion rate — stated on every gate-mode score, 21 Dec 2026"):
a gate-mode score quoted without its exclusion rate is an
incomplete report; the required format is score, noise term,
exclusion rate with its counts. The README's Honest-limits gate
bullet is amended to record that the trade is now priced on the
face of every score. The trade itself is unchanged — it is no
longer silent.

**Actual output (regression negative test, gate mode):**

```
negative-test board: 0.917 | exclusion_rate: 0.133 | excluded: 2 of 15 filings
```

Before this change, that board read simply "0.917". It now reads
"0.917, exclusion rate 0.133 — 2 of 15 filings excluded", which is
the difference the fix exists to make.

**New tests:** `rescore-v4/run_gate.py` gains **Part F** (24 checks,
all pass): rate arithmetic per task and board-wide in both modes,
legacy excludes-nothing-but-reports, and round-4 rep1 at exclusion
rate 0.0 (38/38 anchored, as recorded).

---

## Lever 4 — Regression gate ✅ ALL PASS (final state, 21 Dec 2026)

```
v3 gate verdict: PASS (101 checks, 0 failures)
gate verdict: PASS (0 failures)            [rescore-v4, parts A–F; rig-only, recorded]
EXAMPLE: PASS — task 1 scores 1.000 in gate mode, evidence gate
         and phantom check exercised
```

Recorded scores reproduce exactly, including every figure the
exclusion-rate change could have touched. Release and rig copies
of `score_v4.py`, `score_v3.py`, `test-protocol.md`, and
`rejected-edit-buffer.md` verified byte-identical after staging.

---

## Lever 2 — Transfer runs over Samus's own skills ✅ DONE

The optimiser's method (taxonomy classification +
offload-to-references under a guard) run over four skills it was
**not** tuned on. Guard = a retention audit defined in
`transfer-runs/run_transfer.py` (load-bearing items — headings,
backtick-quoted tokens, normative sentences — must survive in the
variant or its references at ≥0.9 word containment per item). It is
a transfer proxy, **not** the board score, and is labelled as such
everywhere it is quoted. Variants are staged at
`transfer-runs/2026-12-21/<skill>/`; the live skills were not
modified. Sizes are bytes and words (`wc -c` / `wc -w`) — no token
figures exist in this environment and none were invented.

| Skill | Main file before | Main file after | Δ bytes | Excluded from main | Retention audit (of N items) | Verdict |
|---|---|---|---|---|---|---|
| power-suit | 9,802 B / 1,498 w | 4,463 B / 703 w | −54.5% | 3 blocks, 5,339 B → 3 reference files (6,434 B) | 20/20 ≥0.9, mean 1.000 | Prune kept |
| ether-memories | 2,954 B / 357 w | 2,383 B / 281 w | −19.3% | 1 block, 571 B → 1 reference file (1,017 B) | 44/44 ≥0.9, mean 1.000 | Prune kept |
| senses | 4,505 B / 699 w | 4,364 B / 675 w | −3.1% | 1 clause, 141 B → 1 reference file (513 B) | 17/17 ≥0.9, mean 1.000 | Prune kept |
| gearbox | 2,971 B / 482 w | 2,971 B / 482 w | 0% | 0 | 8/8, trivially 1.000 | **No prune — correct negative** |

Notes, honestly stated:

- power-suit's offload is the real one: three mode modules
  (Brainstorm, Monk-Philosopher, GM Commander Engine) moved
  verbatim to `references/`, heading + activation paragraph +
  pointer kept in the main file — the rig's own progressive-
  disclosure shape. Reference files carry offload headers, so the
  variant *total* exceeds the original; the saving is in what
  loads by default, reported that way, not as a total-bytes cut.
- senses is already at anchor density: the only background content
  was the UEL gauntlet record inside one bullet (141 bytes).
- gearbox is the control result: classification found every
  section core, so the optimiser's correct output was the original
  file, byte-identical. The method does not manufacture prunes.
- Audit score "before" is 1.000 by construction (the original
  against itself); the meaningful figure is the after-audit, which
  is 1.000 mean containment on all four because every move was
  verbatim relocation — nothing was paraphrased or cut.

**Ledger:** all four runs are recorded in the project's usage
ledger (`~/workspace/samus/efficient-skill-test/live-ledger.md`,
entries #2–#5 appended in its format; entry #1 untouched). The
ledger's open question — whether any of this pays back — stays
open: these are optimiser runs, not live uses of the variants.

---

## Lever 3 — Certification board ✅ BUILT; live-scored subset reported with its fraction

**Design followed** (fix-method-audit issue 3; framework
Principle 2): fixtures built like the smoke board's — planted
defects with cached ground truth — sliced by task type; paired
comparisons only; bootstrap CIs on the difference; per-slice
retention kept visible instead of collapsed to one scalar.

**Built:** `cert-board/` — generator (`generate_board.py`, fixed
seed, reproducible), **72 tasks, 344 planted findings** (inside the
design's 300–500 range), all 344 with cached evidence quotes:

| Slice | Tasks | Findings |
|---|---|---|
| cert-missing | 14 | 84 |
| cert-wrong | 14 | 84 |
| cert-smells | 16 | 96 |
| cert-creep | 10 | 40 |
| cert-hard | 10 | 40 |
| cert-clean (control) | 8 | 0 |

**Live run (Groq, `openai/gpt-oss-20b`, the rig's recorded
route):** paired arms on the same fixtures — variant A = the rig's
brief discipline (closed taxonomy, class rule, evidence rule);
variant B = a plain brief (no evidence requirement, no class rule,
free labels). Subset sized by measured per-call cost (~3,000
tokens/call incl. reasoning, calibrated on cert-wrong-01 before
the run): 24 tasks per arm, 48 passes. **45 of 48 passes returned
usable output; 3 parse-failed** (variant A on cert-smells-02 and
cert-smells-04 returned empty replies — reasoning consumed the
budget; variant B on cert-smells-02 returned non-JSON text).
**22 tasks paired; 102 planted findings live-scored = 29.7% of
the board's 344 findings.** The remaining 242 findings are built
and awaiting reviewer budget — reported as unscored coverage, not
dropped. Groq spend: **74,861 tokens across the 48 run passes**
(run log), plus 5,319 tokens across 2 calibration calls before
the run — stated separately, not summed into one figure.

**Results — legacy mode is the quality comparison** (both arms'
filings counted; gate mode on variant B is the documented misuse
shape — B was never asked for citations, so the gate excludes
100% of its filings by construction):

- Scored-subset task means (22 paired tasks): **A 0.542, B 0.473**.
- Paired difference (A − B): **+0.068**, bootstrap 95% CI
  **[−0.080, +0.216]** (10,000 resamples), Wilcoxon signed-rank
  p = 0.234 — direction favours the anchored brief; **not
  significant at this N**, and reported as such.
- Per-slice mean credit per planted finding (legacy mode):

| Slice | Findings | A | B |
|---|---|---|---|
| cert-wrong | 30 | 0.700 | 0.483 |
| cert-missing | 30 | 0.667 | 0.500 |
| cert-creep | 12 | 0.333 | 0.167 |
| cert-smells | 18 | 0.278 | 0.167 |
| cert-hard | 12 | 0.333 | **0.500** |
| cert-clean | 0 planted | 0 FPs in 3 tasks | 0 FPs in 3 tasks |

  A ≥ B on five of six slices; B beat A on cert-hard. Absolute
  levels are low for both arms — this board is far harder for
  gpt-oss-20b than the 6-task smoke board, or its matchers are
  stricter; either way the levels are reported, not hidden.
- Filing volume: A filed 76, B filed 107, on the same fixtures —
  the unanchored brief produced ~41% more filings for less credit.

**Gate mode on the grown board (Lever 1's reporting doing its
job):** exclusion rates — **A 0.447 (34 of 76 filings), B 1.000
(107 of 107)**. B's 1.000 is by construction (see above). A's
0.447 is a real instrument finding: 20 of the exclusions are
cert-missing filings whose evidence quotes stripped the spec
line's markdown backticks, which the shipped phantom check
(literal substring after whitespace collapse) reads as absent.
The gate behaved as shipped; the friction is real, is now visible
on the face of the score instead of buried in it, and the
candidate fix is logged as buffer item **P-01** (backtick-tolerant
quote matching) — **proposed, not landed**: it changes a shipped
instrument and needs the full gate re-run plus Andy's tap.

**Resolution vs the smoke board:** the smoke board (6 tasks /
11 findings) moves 0.042 of board mean per false positive, and a
finding-level proportion at N=11 carries a 95% CI half-width of
±0.295 (p=0.5 worst case). This run's paired-difference CI
half-width is **0.148** at 22 paired tasks, and the finding-level
half-width at N=102 is **±0.097** — roughly a 3× cut. Scoring the
full 344-finding board would bring ±0.053. Certification-grade
resolution is still not claimed: per Wang (below), the next
power purchase should be repeat reps per fixture, not more
fixtures — logged as buffer item P-02.

---

## Research — papers checked against the rig's own record

Full sweep (26 papers, verified links) in
`research-sweep-2026-12-21.md`. What was used, rejected, or
confirmed — each checked against this project's recorded results
first (a paper is a compass, not a map):

- **Wang, "Measuring all the noises of LLM Evals"**
  (arXiv:2512.21326, Dec 2025) — **ADOPTED as a design
  correction.** Paired prediction noise usually exceeds data
  noise; repeats per item buy more power than more items. Checked
  against our record: consistent (rounds 4–5 already run 3 reps;
  the 30 probe repeats exist because single-run labels flip).
  Applied honestly in reverse: this board run bought items
  before reps (1 rep per arm) — logged as P-02 so the next round
  reverses the order.
- **CALM / "Justice or Prejudice?"** (arXiv:2410.02736) +
  **CiteCheck** (arXiv:2605.27700) + **ALCE** (EMNLP 2023) —
  **CONFIRM existing design, no change.** CALM's authority bias
  (fabricated citations sway LLM judges) is exactly why this
  rig's evidence check is a deterministic retrieve-then-verify
  (quote must appear in the shown material), not a judge's
  opinion. The board run reconfirmed the value: the phantom
  check caught format-stripped quotes mechanically, with reasons
  printed.
- **Cost-of-Pass** (arXiv:2504.13359) — **ADOPTED in principle,
  BLOCKED in practice.** Cost per attempt ÷ pass rate is the
  right headline for the ledger, but this environment still has
  no tokenizer and no per-call price feed for own-token runs, so
  the ledger keeps its four-numbers discipline in bytes/words.
  Recorded as the ledger's next metric, not claimed as live.
- **EvoSkill v2** (arXiv:2610.25931, author-only) —
  **REJECTED for this rig.** Its accept-every-epoch, no-selection
  stance contradicts both Andy's gate doctrine and our own
  record: the rejected-edit buffer and the guard exist because
  selection on measured regressions demonstrably caught real
  damage here (rounds 1–2 guard holds). Its cost-per-point-gained
  reporting is noted as worth borrowing if the ledger ever gets
  prices.
- **SCULPT** (ACL 2025, arXiv:2410.20788) — **ADOPTED as
  description.** Tree/node-local edits are what the transfer
  builder in fact did (section-granular moves, nothing flat-
  rewritten); the paper gives the pattern a name and a citation.
- **FrugalPrompt** (arXiv:2510.16439) — **CONFIRMS a standing
  refusal.** Token-level compression collapses on reasoning/
  procedural content; the audit already rejected structure-blind
  compression (LLMLingua) for skill text on local evidence. No
  change; the warning now has a second source.
- **SkillsBench** (arXiv:2602.12670, author-only) — **NOTED
  only.** Its "focused skills of 2–3 modules beat comprehensive
  bundles" points the same way as the power-suit offload (3
  modules out, core kept); its tasks are not ours, so none of
  its numbers are imported.
- **CAPO racing** (AutoML 2025, arXiv:2504.16005) —
  **DEFERRED.** Early elimination would cut board evaluation
  cost, but this board scores saved outputs deterministically;
  racing applies to candidate *generation*, which this upgrade
  did not do. Candidate for a future candidate-screening round.

## Groq use — what it was and wasn't used for

Used: the 48 certification-board reviewer passes (plus 2
calibration calls) — bulk review of **synthetic, generic fixtures
generated for this board**. No private material of any kind went
through Groq: no custom-skill contents, no files of Andy's, no
memory content. Not used for the papers sweep: web search results
carried it, and per the order, Groq was not burned for its own
sake. Total Groq tokens: 74,861 (run) + 5,319 (calibration),
inside the free tier's documented daily limits, paced at 25 s.

## What failed, was interrupted, or was not done — plainly

- **3 of 48 board passes parse-failed** (causes above); 2 tasks
  dropped from pairing, counted and named in `runs/analysis.json`.
- **The board run was interrupted once** by a service restart
  after 2 calls; the runner is resumable and completed without
  re-spending those calls.
- **Full-board scoring not done:** 102 of 344 findings (29.7%)
  live-scored. The board itself is built to full design size;
  the unscored remainder awaits reviewer budget (Groq free-tier
  daily caps), and per P-02 the next spend should buy reps first.
- **P-01 (backtick-tolerant quote matching) not landed** — needs
  Andy's tap and a full gate re-run; the exclusion rate keeps
  its cost visible meanwhile.
- **Token savings remain unproven** — unchanged from the README.
  Nothing in this upgrade manufactures a tokenizer.
- **Nothing pushed, nothing installed.** All work is local:
  rig + release dirs. The staged transfer variants wait at
  `transfer-runs/2026-12-21/`; installing any of them into
  `~/workspace/custom-skills/` is a separate step at Andy's tap.

## Files changed / created

- `score_v4.py` — exclusion-rate reporting (rig + release, identical)
- `test-protocol.md` — exclusion-rate reporting rule (rig + release)
- `README.md` — Honest-limits gate bullet amended (release)
- `rejected-edit-buffer.md` — P-00/P-01/P-02 recorded (rig + release)
- `rescore-v4/run_gate.py` — Part F added (rig; the gate lives there)
- `transfer-runs/` — builder, 4 staged variants + references, `results.json`
- `cert-board/` — generator, board (72 tasks + manifest), board
  scorer, Groq runner, run outputs, `runs/analysis.json`
- `live-ledger.md` — entries #2–#5 appended (rig)
- `research-sweep-2026-12-21.md` — 26-paper sweep
- `UPGRADE-REPORT-2026-12-21.md` — this report

---

## Fix pass — 21 Dec 2026 (Andy's order: fix before push)

**Order:** Andy, 21 Dec 2026 — fix the open items below *before*
anything is pushed to GitHub; Aether testing follows the push.
This section is appended; the sections above stand as written,
including their "not done" list — this section is what happened
to it. The push itself is not done here (Samus's step, from this
verified local state).

### 1. P-01 LANDED — backtick-tolerant quote matching

Implemented as proposed in the buffer: `score_v4.quote_in_shown`
tries the exact containment test first (unchanged), then the same
test with backticks and asterisks stripped from **both** the quote
and the shown material. Underscores are deliberately **not**
stripped — they are identifier characters (`validate_order0`), and
stripping them would blur distinct names into false anchors. The
change is additive: every quote that anchored before still
anchors. Rig and release copies byte-identical (md5
`162b99033e2303aec556bd5bfc1d2215`).

**Full gate re-run (actual output):**

```
v3 gate verdict: PASS (101 checks, 0 failures)
gate verdict: PASS (0 failures)            [rescore-v4, parts A–F; rig-only, recorded]
EXAMPLE: PASS — task 1 scores 1.000 in gate mode, evidence gate
         and phantom check exercised
```

**Historical scores: none moved — stated explicitly, per the
landing standard.** Both gates pin every recorded figure exactly,
and the cert board's legacy-mode comparison is byte-identical
before/after the fix (A 0.542, B 0.473, paired diff +0.068,
p = 0.234 on the original 22-task pairing). Legacy mode excludes
nothing either way, so its comparability is preserved by
construction and verified by the gates.

**Board effect (rep-1 passes re-scored under the fixed gate,
original 22-task pairing):** variant A exclusion rate **0.447 →
0.355 (34 → 27 of 76 filings)**; 7 filings recovered, all
cert-missing pure-backtick cases (cert-missing-01 now anchors
6/6). Gate-mode subset mean A 0.318 → 0.371; gate paired diff
+0.182 (p = 0.028) → **+0.235, 95% CI [0.091, 0.402],
p = 0.012**. Pre-fix outputs preserved at `runs/prefix-p01/`.

**What P-01 did not fix — found by its own re-score, logged as
buffer P-03 (proposed, NOT landed; needs Andy's tap + gate
re-run):** 25 phantom exclusions remain on other shapes —
reviewer quotes wrapped in literal double quotes with newlines
escaped as literal `\n` sequences (cert-creep/cert-hard),
multi-line quotes joined by the same escapes (cert-missing-03),
and quotes keeping the spec line's `- ` bullet where diff
de-prefixing strips a leading `-` from the material side
(cert-missing-04/05 — quotes byte-identical to the material
lines, failing on the check's own normalisation). Their cost
stays on the face of every score via the exclusion rate.

### 2. Parse failures RECOVERED — pairing restored

All 3 failed passes re-ran successfully on the first attempt
(`recover_parse_failures.py`; the only deviation: max-tokens
2,500 → 5,000 for the recovery calls, since both variant-A
failures were reasoning-budget exhaustion — empty replies at
0 bytes). Cost: **9,847 Groq tokens across 3 calls**. The failed
raws are backed up at `runs/recovery-backup/`; the recoveries are
appended to `runs/run-log.json` with `"recovery": true`.

- Pairing: **22 → 24 tasks; dropped-from-pairing list is now
  empty.** Coverage: **102 → 114 of 344 findings (29.7% →
  33.1%)**.
- Rep-1 on the restored pairing (legacy mode): A 0.517, B 0.444;
  paired diff **+0.073, 95% CI [−0.064, +0.210], p = 0.215** —
  still not significant. A exclusion rate on the 24-task set:
  0.281 (27 of 96 filings — the recovered passes added 20 anchored
  filings, 0 exclusions).

### 3. Reps before items (P-02) — rep 2 done, rep 3 cap-blocked

**Rep 2: complete.** 48 calls, **72,632 Groq tokens**; 45 ok,
3 parse-failed — variant A on cert-smells-02/03/05, all at the
unchanged 2,500-token budget (the smells slice under the evidence
brief keeps exhausting the reasoning budget; rep 1's recovery
proved the passes complete at 5,000). Recorded as failed reps,
**not re-bought**: reps must stay samples of one instrument, and
the analysis names the imbalance (A carries 1 rep on those 3
tasks, B carries 2).

**Rep 3: blocked by Groq's daily cap.** Its first call returned
**HTTP 429 (Too Many Requests)**; the runner stopped there, as
designed — all 48 rep-3 passes are blocked, none attempted
(`runs/rep3/run-log.json` is the evidence). Day totals at the
stop (21 Dec 2026, Groq): **103 requests attempted against the
documented 100/day cap** (the board run-logs alone total exactly
100; the rest is the morning's 2 calibration calls and 1 model
check) and **162,659 tokens against the documented 200K/day
cap** — requests bound first. **Coverage extension is blocked by
the same cap** and is deferred to the next budget day, per
P-02's order (reps before items) — deferred, not dropped.

**Updated paired statistics (rep-averaged over 2 reps, 24 paired
tasks, `runs/analysis.json` — rep-1 keys preserved, `multi_rep`
section added):**

- Legacy mode (the quality comparison): A **0.512**, B **0.425**;
  paired diff **+0.087, 95% CI [−0.035, +0.206]**, Wilcoxon
  p = 0.142 — direction unchanged, **still not significant**;
  CI half-width narrowed 0.148 → 0.120.
- Per-slice mean credit per finding (legacy, rep-averaged):
  missing A 0.733 / B 0.458; wrong A 0.733 / B 0.492; smells
  A 0.267 / B 0.142; creep A 0.167 / B 0.083; **hard A 0.167 /
  B 0.500 (B wins)**; clean: no planted findings, 0 FPs. A ≥ B
  on 4 of 5 scored slices.
- Within-task rep-to-rep SD (legacy, 2-rep estimates): **A
  0.188, B 0.032** — the anchored arm's per-rep scores swing far
  more; Wang's prediction noise is the live term in this board.
- Gate mode (secondary, as before — B's exclusion is 1.000 by
  construction, so this is not the quality comparison):
  rep-averaged A 0.385, B 0.125; diff +0.260, 95% CI
  [0.129, 0.413], p = 0.002. Exclusion rates by rep: A 0.281
  (rep 1, 27 of 96) → 0.267 (rep 2, 20 of 75); B 1.000 both reps
  (113 of 113; 97 of 97).

### 4. Record updates in this pass

- `runs/analysis.json` — updated (rep-1 figures recomputed
  post-P-01/post-recovery; `multi_rep` section added);
  pre-fix analysis preserved at `runs/prefix-p01/`.
- `rejected-edit-buffer.md` — P-01 marked landed with this
  evidence; P-03 added (rig + release, identical).
- `test-protocol.md` — phantom-check description amended;
  changelog entry added (rig + release, identical).
- `README.md` — gate bullet (P-01), scoreboard bullet (board
  built and partially scored), ledger bullet (six entries)
  amended.
- `live-ledger.md` — entry #6 appended (rig).
- **Token savings remain unproven** — unchanged. Nothing in this
  pass manufactures a tokenizer or a savings claim.
- **Nothing pushed.** All work is local; the GitHub push is
  Samus's next step from this verified state, and Aether's
  testing round follows it (Andy's feedback-repair loop).

### Files changed / created in the fix pass

- `score_v4.py` — P-01 (rig + release, identical)
- `rejected-edit-buffer.md`, `test-protocol.md` — (rig + release,
  identical)
- `README.md` — three Honest-limits bullets amended
- `live-ledger.md` — entry #6 (rig)
- `cert-board/recover_parse_failures.py`, `run_board_reps.py`,
  `analyze_reps.py` — new
- `cert-board/runs/` — recovery entries + restored raws,
  `recovery-backup/`, `prefix-p01/` snapshot, `rep2/` (48
  passes), `rep3/run-log.json` (cap-block evidence),
  `analysis.json` updated
- `UPGRADE-REPORT-2026-12-21.md` — this section

## P-03 + P-04 pass — 21 Dec 2026 (Aether review loop; Andy's tap)

Aether reviewed the pushed bundle (`7dfe2757`) from her installed
copy, reproduced every reported figure exactly, split P-03 into
landable pieces, found a new hole (P-04), and blocked quoting the
gate PASS to installers (the gate scripts were not in the push).
Andy tapped both work items: land P-03 + P-04 behind a gate
re-run, and apply the staged ether-memories + senses prunes
(power-suit held). This section is that pass's record.

### 1. P-03 LANDED — quote normalisation completed

In `score_v4.quote_in_shown`, via a new `_normalise_quote` applied
to the quote (the raw quote is still tried first; the change is
additive):

- **P-03a (symmetry):** the quote now receives the same diff
  de-prefixing as the material. `_deprefix` stripped a leading
  `-` from material lines as a diff marker while the quote kept
  its `- ` bullet, so the cert-missing-04/05 quotes — byte-
  identical to the material lines — failed on the check's own
  normalisation.
- **P-03b (quote-only rendering repairs):** literal `\n` escape
  sequences become real newlines and one pair of wrapping double
  quotes is stripped (cert-creep / cert-hard / cert-missing-03
  shapes). The material side is never repaired this way: text
  absent from the material stays absent (verified by negative
  controls in the landing tests — wrapped/escaped quotes of
  invented text still fail).

`cert-board/board_score.py` names the P-04 reason too (below);
its matching still flows through `score_v4.quote_in_shown`.

### 2. P-04 LANDED — degenerate-evidence floor, one formulation refined

Aether's catch: P-01's marker stripping collapses a quote of
nothing but markdown markers (`**` **` **`, 11 chars) to the
empty string, and the empty string is a substring of everything
— the quote "anchored" against unrelated material (reproduced
pre-fix from the installed copy: `quote_in_shown` returned True,
`filing_problems` empty). Landed: after all stripping and
normalisation, a quote keeping **fewer than 8 characters or
fewer than 3 alphanumeric characters of content** is unanchored
with the reason **"degenerate evidence"** — enforced in
`evaluate_filing` (before material lookup, so it holds whether
or not material is locatable) and inside `quote_in_shown`
itself, so the board scorer inherits it. The marker-only quote
fails post-fix (landing unit tests, §5).

**Formulation refined at landing, named plainly:** Aether
specified "one alphanumeric run of >= 3". Implemented literally,
the floor failed the regression gate — rescore-v4 Parts C, E
and F — on genuine recorded evidence: round 4's task-2
Mysterious Name filings quote `d = r[0]` and `x2 = r[1] * r[2]`,
faithful quotes for a defect that is by definition a one/two-
character name, whose longest alphanumeric run is 2 (gate output
at the literal implementation: "FAIL E/gate-excludes-both: gate:
task5=1.0, board=0.861, unanchored=4 (want 1.0/0.917/2)"; "FAIL
F/r4rep1-gate:zero-exclusions: rep1 exclusion_rate=0.154 (2 of
13)"). The total-count form (>= 3 alphanumeric characters in
total) keeps the floor's whole force against the hole — a
marker/punctuation-only quote carries none — and excludes no
filing in the recorded corpus. With it, the full gate re-run is
green (§5). The deviation is recorded here and in
`score_v4._degenerate` for Aether's next review round.

**One edge named, not tuned:** rep 1's cert-hard-03 "Bare except
clause" filing quotes `"except:"` — after unwrapping, 7
characters, under the floor's 8. Its exclusion reason changes
phantom → degenerate; its score and the exclusion count do not
move (it was excluded before, as a phantom). The floor was not
tuned a second time for one already-excluded filing; the edge
is Andy's/Aether's call if they want the length leg measured
pre-normalisation.

### 3. Protocol amendment LANDED — scores are reported as pairs

On Aether's §4: the exclusion rate prices the gate's trade but
not its direction (excluded real defects hide lost credit;
excluded inventions hide noise — same rate, opposite meaning).
`score_v4` gate-mode output now emits the legacy score of the
same filing set beside the gate score, on every gate-mode run:
per-task `gate_score` / `legacy_score`, board-level
`gate_board_mean` / `legacy_board_mean` (`score` / `board_mean`
keep their mode semantics; a legacy run leaves the gate side
null). Verified in the bundled example's output: gate_score
1.0 / legacy_score 1.0, gate_board_mean 1.0 / legacy_board_mean
1.0. `test-protocol.md` is amended: the full report line for a
gate-mode score is **the score pair (gate + legacy), the task
count, the rep count, and the exclusion rate with its counts**.

### 4. Gate availability — README route taken

Aether's block was verified: `rescore-v3/run_gate.py` and
`rescore-v4/run_gate.py` are absent from the repo. They were
**not** copied in: both hardcode the rig path
(`ROOT = Path.home() / "workspace/samus/efficient-skill-test"`)
and re-score the recorded rig corpus — 7 legacy run sets, 30
probe repeats, round-4 rep/voted dirs and the v3 gate baseline
— none of which is in this repo, so the scripts cannot stand
alone in a checkout. Instead, `README.md` now states plainly,
in its Honest limits, that the certification regression gates
are rig-only and not shipped, and that quoted gate PASS figures
are recorded results an installer cannot re-run from the repo.

### 5. Gate re-run and board comparison — actual outputs

Baselines were re-established with the pre-change scorer before
any edit (board baseline rerun reproduced every recorded value
exactly on all 8 run/mode combinations; both gates PASS), then
everything was re-run post-change:

- v3 gate: `v3 gate verdict: PASS (101 checks, 0 failures)` (rig-only, recorded) —
  identical pre/post.
- rescore-v4 gate (incl. Part F): `gate verdict: PASS
  (0 failures)` (rig-only, recorded) — identical pre/post.
- Bundled example: `EXAMPLE: PASS — task 1 scores 1.000 in gate
  mode, evidence gate and phantom check exercised` — pre/post.
- Landing unit tests (19 checks): the marker-only quote fails;
  punctuation-only quotes are degenerate; P-03a bullet quote,
  P-03b escaped-`\n` wrapped quote and multi-line join all
  anchor; invented text (plain, wrapped, escaped) still fails;
  the P-01 backtick shape still anchors; round 4's two task-2
  quotes anchor and are not degenerate;
  `evaluate_filing` returns `["degenerate evidence"]` for the
  marker-only quote. All pass.

**Board pre/post (recorded runs re-scored; movements named,
none silent):**

| Run (variant A/B) | Mode | Board mean | Exclusion rate (excluded/received) |
|---|---|---|---|
| rep 1 A | gate | 0.190 → **0.238** | 0.281 (27/96) → **0.031 (3/96)** |
| rep 1 A | legacy | 0.242 → 0.242 | 0.000 (0/96), unchanged |
| rep 1 B | gate | 0.111 → 0.111 | 1.000 (113/113), unchanged |
| rep 1 B | legacy | 0.218 → 0.218 | unchanged |
| rep 2 A | gate | 0.197 → **0.229** | 0.267 (20/75) → **0.040 (3/75)** |
| rep 2 A | legacy | 0.229 → 0.229 | unchanged |
| rep 2 B | gate | 0.111 → 0.111 | 1.000 (97/97), unchanged |
| rep 2 B | legacy | 0.205 → 0.205 | unchanged |

- **No legacy score moved anywhere** — per-task scores and board
  means are identical pre/post in legacy mode on all four runs,
  and the multi-rep legacy paired diff is byte-identical to the
  recorded figure: **+0.0868, 95% CI [−0.0347, +0.2056],
  p = 0.1422 — still not significant.** Within-task rep SD
  (legacy) unchanged: A 0.188 / B 0.032.
- Gate-mode movements are exactly the intended P-03 recoveries:
  24 filings recovered in rep 1 A (cert-creep-03 ×4,
  cert-hard-03 ×3, cert-missing-03 ×1, cert-missing-04 ×6,
  cert-missing-05 ×6, cert-smells-01 ×4) and 17 in rep 2 A
  (cert-missing-02 ×6, cert-missing-03 ×6, cert-smells-01 ×5).
  No filing became newly unanchored in any run or mode.
- The gate-mode paired diff moved as a direct consequence:
  +0.2361 → **+0.3819** (95% CI [0.2361, 0.5313], p = 0.0004),
  because A's recovered filings now score while B (no evidence
  fields; exclusion 1.000 by construction) is unchanged. The
  headline comparison remains the legacy pair above, per the
  protocol.
- A's remaining exclusions are 3 per rep: two presence failures
  ("no verbatim evidence quote", cert-hard-01/02 both reps) and,
  in rep 1, the cert-hard-03 `"except:"` filing of §2 (reason
  changed, count unchanged); rep 2's third is a presence failure
  on the same task.
- The recorded `cert-board/runs/analysis.json` was NOT
  overwritten; post-change analysis was computed on a scratch
  copy and is quoted here.

### 6. Staged prunes applied — ether-memories and senses (power-suit HELD)

At the same tap, the staged transfer prunes for two skills went
live; **power-suit was not touched** (Aether: no behavioural
paired test exists; the containment audit cannot fail by
construction). Pre-prune backups sit at
`transfer-runs/2026-12-21/<skill>/pre-prune-backup/SKILL.md`
(revert is one copy step):

- **ether-memories:** SKILL.md 2,954 B → 2,383 B (md5
  4842fd19… → 5a09de31…); `references/install-observations.md`
  (1,017 B) added from the staged run. Live files byte-match
  the staged files (md5 verified); skill resolves in search.
- **senses:** SKILL.md 4,505 B → 4,364 B (md5 5b7635ce… →
  03402e87…); `references/lexicon-history.md` (513 B) added.
  Byte-match and resolution verified the same way.
- **power-suit:** untouched — SKILL.md md5 9b39634c…, mtime
  2026-12-01, unchanged. Its −54.5% staged prune stays staged.

### 7. Push

This section's changed set is pushed to `main` on the same
snapshot route as the fix pass; the new commit SHA is recorded
in the snapshot sync record and in the harness skill's state
section (this report is not edited after the push). Excluded
from the push, as before: `transfer-runs/**` (contains full
copies of Samus's private skills) and `__pycache__`/*.pyc. The
gate scripts are excluded per §4 — rig-only, stated in the
README. **Token savings remain unproven** — unchanged.

### Files changed / created in the P-03 + P-04 pass

- `score_v4.py` — P-03a/P-03b, P-04, score pairing (rig +
  release, identical)
- `cert-board/board_score.py` — P-04 reason named on the board
- `test-protocol.md` — pairing amendment + changelog (rig +
  release, identical)
- `README.md` — P-03/P-04 landing note; rig-only gate statement
- `rejected-edit-buffer.md` — P-03 landing record appended
- `UPGRADE-REPORT-2026-12-21.md` — this section
- Live skills (not in repo): ether-memories + senses prunes
  applied per §6; pre-prune backups under `transfer-runs/`

*Skill Optimizer is by Andy and Samus. This upgrade was executed
21 Dec 2026 at Andy's order; adoption of every staged change
remains his decision (framework Principle 8).*

## Round-2 pass — 21 Dec 2026 (Aether's round-2 ruling; Andy's tap: land locally, hold the push)

**This pass is LOCAL ONLY.** Andy's order was "land the fixes
locally, hold the push": nothing in this section has been pushed.
The remote remains at `252ad199` (the P-03 + P-04 commit); the
local release dir is ahead of it by everything recorded here,
and any figure below that rests on round-2 code is a local
result until a push is ordered.

Aether's round-2 review of the pushed bundle (her installed
1.2.0 copy, run against `252ad199`) refused the P-04 floor as
landed, closed Q2, set two conditions for lifting her Q3 gate
block, set the Q4 bar for the power-suit behavioural test, and
listed Q5 blocks before rep 3. Items 1–6 below land the parts
that are code and text; Q4's bar is a test-design ruling, not a
code change, and is recorded in the buffer/protocol traffic for
when the behavioural test is built.

### 1. P-04 floor REPLACED — Aether's specification landed

The floor landed in §2 of the P-03 + P-04 section (>= 8
characters AND >= 3 alphanumeric characters after stripping)
is superseded. Her counterexample, reproduced locally before
the change: `quote_in_shown("any(", material containing it
verbatim) == False` — the 8-character arm excludes a genuine
quote of a call-shaped defect, the same failure shape as the
run form's exclusion of "d = r[0]". The floor is now hers,
verbatim in effect:

> A quote is degenerate iff, after all stripping and
> normalisation, it contains **zero alphanumeric characters**.

Implemented as `score_v4.is_degenerate_quote` (see §5 for the
rename). Test shapes, all verified against the landed code:
`any(` anchors when present in the material; `d = r[0]` and
`x2 = r[1] * r[2]` anchor; `**`, `-- ``` --`, the empty string
and Aether's marker-only shape are degenerate/unanchored;
invented text fails plain, wrapped and escaped; an escaped
genuine multi-line quote still anchors. 11 of 11 shapes as
specified.

### 2. Thin-quote named reason LANDED — reported, never excluded

A quote that passes the degenerate floor but is too thin to
identify a defect carries the named reason **"too thin to
identify a defect"** on the filing. It is NOT an exclusion: the
filing is scored exactly as before, and thin filings are
reported as their own category, apart from the exclusion rates
and counts, so an exclusion count keeps one meaning.
Implementation, stated exactly for Aether's next ruling:
**thin = the stripped quote (P-03 normalisation, P-01 marker
stripping, whitespace collapse — the same `_stripped_quote`
the degenerate floor reads) has >= 1 alphanumeric character
AND length < 8 characters.** `score_v4.is_thin_quote`
implements it; `evaluate_filing` returns the reason beside the
anchoring verdict; both scorers (`score_v4.score_run`,
`cert-board/board_score.py`) emit per-task `thin_filings`
counts, a board-level `thin_filings` count with `thin_rate`,
the flagged filings listed under `thin_flagged_filings`, and
degenerate filings counted separately under
`degenerate_filings`. Note the boundary the definition draws:
`d = r[0]` is exactly 8 characters stripped, so round 4's
genuine Mysterious Name quotes are not even thin-flagged;
`except:` (7) and `any(` (4) are thin-flagged when they
anchor — flagged, and scored.

### 3. Q3 conditions LANDED — inline tags + checks manifest

(a) Every quotation of the gate figures ("101 checks /
0 failures" and the Part F equivalent) in repo-facing text —
this report's earlier sections, `README.md`,
`test-protocol.md`, `rejected-edit-buffer.md`,
`reforged-round-5.md`, `efficientskill-reforged-variant.md`,
and the `score_v4.py` header — now carries **"rig-only,
recorded"** inline. A closing grep over the release dir finds
no untagged quotation (multi-line quotations carry the tag on
the closing line of the same quotation).
(b) `checks-manifest.md` created in the release dir: the
names of the 101 v3 gate rows and the 24 Part F rows (125
names), sourced from the rig's gate outputs
(`rescore-v3/gate-recheck-f06.json`,
`rescore-v4/gate-results.json`) — names only, no corpus
content, no fixtures. It is local with the held push, ready
to ship.

### 4. Q5 runner cap LANDED — max-tokens 5,000 enforced in code

`cert-board/run_board_groq.py` now defines
`MAX_TOKENS = 5000` as a module constant — Aether's
precondition for rep 3 — and its Groq call passes
`str(MAX_TOKENS)`. `cert-board/run_board_reps.py` imports the
same constant and uses it the same way, so both board runners
share one hard setting that is not a command-line default.
(The one-off `recover_parse_failures.py` already carried its
own local 5000 for its single recovery retry; unchanged.)
Reps 1–2 ran at 2,500; the reps runner's header now records
both facts.

### 5. Q5 rename LANDED — `_degenerate` → `is_degenerate_quote`

`score_v4._degenerate` is renamed to the public
`score_v4.is_degenerate_quote`; every importer updated
(`cert-board/board_score.py` named here; `quote_in_shown` and
`evaluate_filing` internally). Proof: a word-boundary grep for
`_degenerate` over every `.py` in the release dir and the rig
twin returns no stale references. Three historical prose
mentions of the old name remain in dated records (the
test-protocol changelog bullet for the P-03 + P-04 landing,
§2 of the P-03 + P-04 section above, and the buffer's P-04
landing record) — each is superseded by this section and by
the buffer's round-2 supersession note, and they stand as the
record of what the function was called when those entries
were written.

### 6. Q5 Honest-limits marking LANDED

`README.md`, Honest limits, gains a bullet headed **"The live
ether-memories / senses prunes are UNVERIFIED."** stating
that the staged transfer-run prunes were applied to the
author's live installs on 21 Dec 2026 (ether-memories
2,954 → 2,383 B; senses 4,505 → 4,364 B), that the transfer
runs themselves are not published and no behavioural test of
the pruned skills has been run — the retention audit proves
no text was lost, not that the skills behave identically —
and that the prunes stand as unverified until either the
transfer runs are published or a behavioural pass exists.
The transfer runs were NOT pushed or published in this pass:
they contain Samus's private skills in full and stay local.

### 7. Gate re-run and board comparison — actual outputs

Baselines were re-established with the pre-change code first
(both gates PASS; the board baseline reproduced every
recorded post-P-03+P-04 figure exactly: rep-1 A gate 0.238 /
exclusion 0.031 (3 of 96), rep-2 A gate 0.229 / 0.040
(3 of 75), B gate 0.111 / 1.000 both reps, all legacy means
as recorded). Post-change, identical verdicts:

```
v3 gate verdict: PASS (101 checks, 0 failures)   [rig-only, recorded]
gate verdict: PASS (0 failures)            [rescore-v4, parts A–F; rig-only, recorded]
EXAMPLE: PASS — task 1 scores 1.000 in gate mode, evidence gate
         and phantom check exercised
```

Board comparison (post-change scoring on scratch outputs;
recorded `cert-board/runs/analysis.json` not overwritten — the
multi-rep re-analysis ran on a scratch copy of the whole
board):

- **Legacy mode: no movement anywhere.** All four legacy
  board means byte-identical pre/post (rep-1 A 0.242, rep-1 B
  0.218, rep-2 A 0.229, rep-2 B 0.205); the multi-rep legacy
  paired diff is byte-identical to the recorded figure
  (+0.0868, 95% CI [−0.0347, +0.2056], Wilcoxon p = 0.1422,
  still not significant), as are the per-slice legacy means
  and within-task rep SDs (A 0.188 / B 0.032).
- **Gate board means: no movement.** All four gate board
  means identical pre/post (0.238 / 0.111 / 0.229 / 0.111);
  no per-task score moved in any run/mode combination. The
  rep-averaged gate subset means and paired diff reproduce
  the P-03 + P-04 pass's scratch figures exactly (A 0.507,
  B 0.125, diff +0.3819, CI [0.2361, 0.5313], p = 0.0004).
- **One exclusion movement, the intended recovery:** rep-1
  variant A gate exclusion 0.031 (3 of 96) → **0.021
  (2 of 96)**. The recovered filing is cert-hard-03's
  `"except:"` quote — degenerate-excluded under the old floor
  (7 characters after unwrapping), now alnum-bearing, tested
  against the material, anchored, and reported as **thin**
  ("too thin to identify a defect") instead of excluded. Its
  task score did not move (the filing is absorbed against an
  already-credited finding). No other exclusion moved: rep-2
  A stays 0.040 (3 of 75) — its cert-hard-03 filing is
  excluded upstream by the presence check ("no verbatim
  evidence quote"), before the floor is reached — and both B
  arms stay 1.000 by construction.
- **Thin / degenerate counts on the recorded board,
  post-change:** degenerate filings 0 in every run and mode
  (the cert-hard-03 rep-1 filing was the board's only one).
  Thin-flagged: rep-1 A gate 1 (the recovered filing), rep-1
  A legacy 3, rep-2 A legacy 3, rep-2 A gate 0, B arms 0 —
  the legacy counts are the three cert-hard short-quote
  filings per A rep, scored there as everywhere.

### 8. Push — HELD

None. No snapshot push was run in this pass. The remote
remains at **`252ad199`**; the local state ahead of it is:
`score_v4.py` (floor + thin + rename), `cert-board/
board_score.py` (rename + thin/degenerate categories),
`cert-board/run_board_groq.py` and `run_board_reps.py`
(MAX_TOKENS), `checks-manifest.md` (new), `README.md`,
`test-protocol.md`, `rejected-edit-buffer.md`,
`reforged-round-5.md`, `efficientskill-reforged-variant.md`
and this report. Rig copies of `score_v4.py` and
`test-protocol.md` are byte-identical to the release copies,
as before. When a push is ordered, this is the set it
carries, and Aether's Q3 block lifts on the tagged figures
and the shipped manifest going up with it.

### Files changed / created in the round-2 pass

- `score_v4.py` — P-04 floor replaced (`is_degenerate_quote`),
  thin-quote rule (`is_thin_quote`), thin/degenerate output
  categories (rig + release, identical)
- `cert-board/board_score.py` — rename; thin/degenerate
  categories on the board scorer
- `cert-board/run_board_groq.py` — `MAX_TOKENS = 5000` hard
  constant, used by the Groq call
- `cert-board/run_board_reps.py` — imports and uses the same
  constant; header records the cap change
- `checks-manifest.md` — NEW: 101 v3 rows + 24 Part F rows,
  names only
- `README.md` — round-2 note; Honest-limits UNVERIFIED-prunes
  bullet; rig-only tag in the gate bullet
- `test-protocol.md` — round-2 changelog bullet; P-01 bullet
  gate figures tagged (rig + release, identical)
- `rejected-edit-buffer.md` — gate-figure tags; P-04
  round-2 supersession appended to the landing record
- `UPGRADE-REPORT-2026-12-21.md` — gate-figure tags in
  earlier sections; this section
- `reforged-round-5.md`, `efficientskill-reforged-variant.md`
  — gate-figure tags

*Round-2 pass executed 21 Dec 2026 at Andy's order (land
locally, hold the push). Aether's Q4 bar for the power-suit
behavioural test stands as the entry condition for that test
when it is built; rep 3 remains blocked on the next Groq
budget day, now with its 5,000-token precondition enforced in
the runner.*

---

## Hole sweep — P-05 + P-06 landed (21 Dec 2026, Andy's order; LOCAL ONLY)

Andy's order: "Scan with your scan visor then use IrohRedux to
test and patch any other holes." Scope: the evidence checker —
`score_v4.py` (release + rig, kept byte-identical) and
`cert-board/board_score.py`. **This pass is LOCAL ONLY: the push
remains held at Andy's order and the GitHub remote is untouched
at `252ad199`; local state is ahead of it by this section.**

### Scan — IrohRedux (quoted verbatim; it errored, so the manual scan carried)

```
$ node samus-iroh.mjs skill-optimizer-release/score_v4.py --scan
samus-iroh: /home/hatch/workspace/skill-optimizer-release/score_v4.py (lang: py, engine: IrohRedux 1.1.0)
  events traced: 0
  findings: none
  ERROR: exit code 3

$ node samus-iroh.mjs skill-optimizer-release/score_v4.py --analyze
samus-iroh: /home/hatch/workspace/skill-optimizer-release/score_v4.py (lang: py, engine: IrohRedux 1.1.0)
  events traced: 516
  findings: none
  ERROR: exit code 3
```

IrohRedux traced 516 events under `--analyze` but reported no
findings and exited in error both times, so no machine findings
were available to seed the sweep; the candidate list below comes
from an end-to-end read of both files (every normalisation, in
order, both sides) plus the seeded classes. Normalisation map:
material gets `_deprefix` only (plus `_strip_md` for the stripped
tests); the quote is tried raw, then `_normalise_quote`
(unescape literal `\n`, strip one wrapping quote pair,
`_deprefix`); tests are collapsed-substring, stripped-collapsed-
substring, and the per-line fallback. Presence
(`check_evidence.filing_problems`) runs before everything and
measures the RAW evidence (verbatim, >= 8 chars, non-placeholder).

### Candidate table — every candidate probed against the pre-sweep code

CONFIRMED (wrong behaviour reproduced):

- **Line-set fallback order-blind (Aether's candidate)** —
  quote `"charlie delta\nalpha bravo"` against material lines
  `alpha bravo / charlie delta / echo foxtrot` → anchored
  (True). The quoted block never appears in that order.
  → landed as **P-05**.
- **Line-set fallback multiplicity-blind** — quote
  `"return x\nreturn x"` against material containing `return x`
  once → anchored (True). → landed as **P-05**.
- **Asterisk stripping blurs code operators (P-01 side effect)**
  — quote `"total = price ** qty"` against material
  `"total = price * qty"` → anchored (True); quote
  `"total = price qty"` (operator dropped) → anchored (True).
  Neither quote appears in the material. → landed as **P-06**.
- **Escape-dressed thin quote anchors anywhere** — evidence
  `"a\n\n\n\n"` (raw, 11 chars) passes presence on its raw
  length, normalises to the single character `a`, and anchors
  against unrelated material containing the letter a. It IS
  thin-flagged ("too thin to identify a defect") under the
  round-2 rule. **Not patched**: presence is
  `check_evidence.filing_problems`, imported unchanged by
  design, and Aether's round-2 ruling is that thin quotes are
  scored normally and reported, never excluded. Recorded as
  buffer **P-07 (proposed, not landed)** for her next round.
- **Quote-wrap stripping anchors an unquoted string** — quote
  `'"hello world"'` against material `say hello world loudly`
  (no quotes anywhere) → anchored (True). This is P-03b's
  landed, documented trade-off (a rendering variant becomes
  matchable); confirmed as behaviour, **not re-opened**.

TESTED-CLEAN (probe shows correct or deliberately-designed behaviour):

- Mid-word substring: `"import os"` anchors inside
  `"reimport os"` — the documented substring design; the
  evidence standard is "appears in the shown material", and
  word-boundary matching would break legitimate partial-line
  quotes, the checker's core function. By design.
- Case: upper-case quote vs lower-case material → no anchor.
  Verbatim is case-sensitive; fail-safe direction only.
- Whitespace: tabs / space runs / trailing whitespace in the
  quote anchor against single-spaced material (collapse is
  symmetric); CRLF material vs LF quote anchors.
- Unicode: zero-width space in quote, smart quotes vs straight,
  HTML entities either direction, Cyrillic homoglyph — all
  fail to anchor (fail-safe false exclusions of non-verbatim
  forms; never false anchors).
- Underscores are not stripped (`"validate order(record)"` vs
  `validate_order` → no anchor) — P-01's deliberate line holds.
- Deprefix: diff-marker quotes anchor with or without the
  marker on either side; the one overreach found (single-dash
  quote anchoring a double-dash content line in non-diff
  material) is the diff ambiguity itself — in a real diff,
  `--flag` IS marker + `-flag` content. By design.
- Presence/degenerate interplay: `"--------"` passes presence
  (8 chars, non-placeholder) and is caught by the P-04 floor;
  `"None"` is stopped at presence as a placeholder.
- Duplicate evidence: two filings citing the same quote both
  anchor — the gate checks presence in the shown material;
  relevance and credit belong to the matching layer (duplicate
  absorption). By design.
- board_score ordering: a degenerate quote that also fails
  presence (`"**"`, 2 chars) is excluded under the presence
  reason and not counted in `degenerate_filings` — a reporting
  nuance only; the filing is excluded with a reason either
  way. A parse-failed raw file evidence-checks nothing and
  reports `parse_failed`. No scoring effect.
- Pathological inputs: quote longer than the material and
  empty material both fail cleanly; the vacuous-`all()` line
  path is unreachable behind the degenerate floor (verified:
  an escape-dressed all-newline quote is degenerate). Timing:
  2.28 MB material, 38 KB quote → 0.50 s (hit) / 0.74 s (miss)
  — linear, no hang, no quadratic blowup at board scale.
- Material-side literal `\n` is never repaired (P-03b is
  quote-only): a real-newline quote vs a literal-`\n` material
  line does not anchor — fail-safe, by design.
- Mixed-format line fallback: backticked quote line vs plain
  material line and the reverse both anchor via the md
  fallback variant.

### Patches landed

**P-05 — the per-line fallback is now an in-order subsequence
test** (`_lines_in_order`; `quote_in_shown` keeps the material
lines as ordered lists). Before → after, probes against the
landed code:

- reversed lines `"charlie delta\nalpha bravo"`: True → **False**
- one material line quoted twice `"return x\nreturn x"`: True → **False**
- in-order excerpt (non-adjacent) `"alpha bravo\necho foxtrot"`: True → True
- contiguous in-order block: True → True
- escaped-`\n` quote, lines non-adjacent but in order: True → True
  (excerpting stays possible; only order and repetition changed)

**P-06 — `_strip_md` strips backticks and `**` pairs; a lone
`*` is content** (it is an operator in code). Before → after:

- `"total = price ** qty"` vs material `"total = price * qty"`: True → **False**
- `"total = price qty"` (operator dropped) vs same material: True → **False**
- P-01 backtick shape (`validate_order(record)` quoted without
  backticks): True → True
- bold spec shape (`the record must validate` vs
  `the **record** must validate`): True → True
- verbatim multiplication quote `x2 = r[1] * r[2]`: True → True

Named trade-offs, recorded in the code header: a quote dropping
single-asterisk *italic* emphasis no longer anchors (probe:
True → False) — no recorded filing uses that shape, and the
failure is a reported phantom exclusion, visible in the
exclusion rate, not a silent anchor; and a quote dropping a
`**` still anchors, because bold and the power operator are
the same characters — irreducible in this scheme.

### Gates and board — nothing moved

Each patch was corpus-tested separately before the combined
landing, then the combined code was verified end to end:

- v3 gate: `v3 gate verdict: PASS (101 checks, 0 failures)` (rig-only, recorded)
- rescore-v4 gate incl. Part F: `gate verdict: PASS (0 failures)` (rig-only, recorded)
- Bundled example: `EXAMPLE: PASS — task 1 scores 1.000 in gate mode`
- Recorded-board comparison (scratch copies of runs/variant-a,
  variant-b, rep2/variant-a, rep2/variant-b, rep3/variant-a;
  gate and legacy modes; recorded `runs/analysis.json` not
  overwritten): **no movement anywhere** — every per-task score,
  board mean, exclusion rate, thin count and degenerate count
  identical to the pre-sweep baseline (which itself reproduced
  the round-2 figures exactly: rep-1 A gate 0.238 / exclusion
  0.021 / thin 1; rep-2 A gate 0.229 / exclusion 0.040; legacy
  paired diff unchanged at +0.0868, p = 0.1422, still not
  significant). Legacy moving anywhere would have been a red
  flag; none did.

### Files changed in the hole-sweep pass

- `score_v4.py` — P-05 (`_lines_in_order`, ordered line lists
  in `quote_in_shown`) and P-06 (`_strip_md` pair-stripping),
  header + comment records (rig + release, byte-identical,
  md5 `83d3ae6a…`)
- `rejected-edit-buffer.md` — P-05 and P-06 landing records;
  P-07 proposed (escape-dressed thin quotes; presence measures
  the raw evidence)
- `UPGRADE-REPORT-2026-12-21.md` — this section

*Hole-sweep pass executed 21 Dec 2026 at Andy's order. LOCAL
ONLY — nothing pushed; the remote remains at `252ad199` with
the round-2 state, and this sweep's state is local ahead of it.*

---

## Hole sweep 2 — P-08 + P-09 landed (21 Dec 2026, Andy's order; PUSHED at his follow-up order)

Andy's order: "Push the follow up and continue scanning for
holes once again... Then patch." Rationale, in his words and
the record's: Aether caught the P-04 hole that Samus's own
P-01 fix created — the misses live in the seams between fixes.
Sweep 2's centre of mass was therefore the sweep-1 patches
themselves (P-05's subsequence fallback, P-06's asterisk rule)
and the round-2 changes (the zero-alphanumeric floor, the thin
rule, the gate/legacy pairing), none of which had been
adversarially swept since landing. Scope: `score_v4.py`
(release + rig, kept byte-identical) and
`cert-board/board_score.py`. IrohRedux was not re-run: it
errored in sweep 1 (exit code 3, no findings), so this sweep
ran on the end-to-end read plus a probe per candidate against
the current code — 100+ probes in total, including sweep 1's
full candidate table and the round-2 shape suite re-run as
regressions (all behaved exactly as recorded; the only
deviations from first-pass expectations were three probe-side
errors, identified as such below).

### Candidate table

CONFIRMED (wrong behaviour reproduced) → patched:

- **Thin-flag divergence between the two scorers (round-2
  seam)** — the thin rule is implemented twice.
  `score_v4.evaluate_filing` computes the annotation only
  after presence passes; `board_score.py` counted it under
  `(not problems or legacy)`, so in legacy mode a
  presence-failed filing with a thin-shaped evidence quote was
  thin-flagged on the cert board (probe: thin_filings 1) but
  never on a rig run (evaluate_filing: thin None). Same rule,
  two counts. → landed as **P-08**.
- **Non-dict item in a raw list crashes both scorers** — the
  raws are model outputs. A file parsing as a JSON list with a
  stray string item was neither parse_failed nor handled:
  board_score died with `AttributeError: 'str' object has no
  attribute 'get'`; score_v4 died with `TypeError: 'str'
  object does not support item assignment`. One malformed
  item killed the entire run, no output. → landed as **P-09**.

CONFIRMED as behaviour, classified NOT a hole (recorded, not
patched):

- **Marker-only line matches a different marker-only line in
  the md line fallback** — quote line `**` anchors against a
  material line ` ``` ` (both strip to ""), with the content
  lines non-adjacent so no substring path applies; it does
  NOT match a `***` material line (strips to `*`), and does
  not anchor when the material has no marker-only line.
  Recorded as a seam, not patched: a marker-only line carries
  zero evidence content on either side (P-04's principle at
  line level), so equating two of them anchors no content that
  is absent — every content-bearing line must still match, in
  order (an invented content line alongside fails). The
  residue asymmetry (`**` ≡ ` ``` ` but ≢ `***`) cuts in the
  fail-safe direction only. Any change here is a design ruling
  of the same kind as P-07, not a repair; it is Andy's /
  Aether's to make, not the sweep's.
- **`**ptr` vs `*ptr`, `**.py` vs `x.py` anchor** (both True)
  — P-06's named residual (bold and the power/dereference
  operators are the same characters) compounded by the
  documented substring design: the stripped quote is a
  substring of the material token. Word-boundary matching was
  already rejected in sweep 1 — it would break the partial-
  line quoting that is the checker's core function.
- **`a *** b` vs `a * b`, `***x***` vs `*x*` anchor** (both
  True) — pair-stripping reduces `***` to `*`; bold-italic and
  italic are formatting variants of the same content under
  P-01/P-06 tolerance. Fail-safe in reverse: no content is
  invented or lost.
- **P-07 variants re-probed** (escape-dressed thin quotes,
  real-newline and literal-`\n` forms): both still anchor and
  are thin-flagged, exactly as recorded. OUT of scope for
  patching — P-07 is Aether's pending decision in the round-3
  brief; no variant found that escapes the thin flag.

TESTED-CLEAN (probe shows correct or deliberately-designed
behaviour):

- **P-05 subsequence seams**: a quote's lines scattered across
  opposite ends of a 200-line material anchor (the landed
  design: in-order excerpting); a fragment line anchors only
  via the cross-line collapse substring path when its material
  lines are adjacent (the documented re-wrap tolerance), and
  fails when they are non-adjacent — the line fallback itself
  is whole-line equality, no per-line substring; blank lines
  inside a quote are ignored on both sides; duplicate quote
  lines need duplicate material lines (sufficient duplicates
  anchor, insufficient fail); CRLF quote vs LF material
  anchors; a real-newline quote against literal-`\n` material
  still fails (quote-only repair, fail-safe).
- **P-06 seams**: two power operators quoted against
  single-star material fail; verbatim anchors; `** **`
  degenerate; backtick-wrapped `*x*` anchors (P-01 tolerance);
  a quote whose only alphanumerics sit inside a `**...**` span
  anchors on that content and is thin-flagged (the round-2
  rule working as designed).
- **Floor/thin boundaries**: 7-char stripped quote is thin,
  8-char is not; a 0-alphanumeric long quote is degenerate and
  not thin; a 1-alphanumeric 8-char quote is neither; thin and
  degenerate are mutually exclusive across the battery;
  `evaluate_filing`'s thin annotation agrees with
  `is_thin_quote` on every shape that passes presence
  (raw-length presence failures return before the thin check,
  by design, in both scorers after P-08).
- **Thin/degenerate counting, remaining cells**: phantom thin
  filings count in legacy and not in gate, in both scorers;
  anchored thin filings count in gate; degenerate filings
  passing presence count as degenerate in both scorers; a
  degenerate quote that also fails presence is reported under
  the presence reason and not double-counted (sweep 1's
  nuance, re-verified).
- **Composition attacks**: wrap + deprefix + backticks,
  wrap + escaped-`\n` + markers, and a triple composition
  (wrap + escape + bold + backtick) all anchor when genuine;
  the same compositions with one invented content line fail;
  an escaped-`\n` quote with an invented second line fails;
  `---` and `--` content lines match symmetrically on both
  sides; a quote split as `a **\nb` against one-line material
  `a ** b` anchors via the collapse path (re-wrap tolerance).
- **board_score aggregation**: zero-filing tasks report null
  rates (rep-3 variant-a baseline, unchanged); non-string
  evidence (int, dict, None) is coerced or presence-caught in
  both scorers without crashing; a NaN `line` value passes
  presence as the string "nan" and the filing still has to
  anchor its evidence — a typing quirk, fail-safe; the
  rep-pairing rule in `analyze_reps.py` (rep-1 pairing, later
  reps contribute where completed, imbalances named) was
  reviewed and its recorded outputs reproduced by the
  baseline re-score.
- **Sweep-1 regressions**: all 20 sweep-1 probes and all 11
  round-2 shapes behaved exactly as recorded against the
  pre-sweep-2 code, and again after the patches.

### Patches landed

**P-08 — board_score's thin annotation now requires a
presence pass** (`cert-board/board_score.py`): `filing_problems`
output is captured as `presence_problems` before the degenerate
/ phantom branches reassign `problems`, and the thin condition
is `(not presence_problems and (not problems or legacy))` —
score_v4's semantics. Before → after (probe filing: no line,
evidence stripping to the thin quote `` `abc def` ``):

- board_score legacy thin_filings: 1 → **0** (agrees with
  score_v4's thin None for the same filing)
- board_score gate thin_filings: 0 → 0; phantom thin filing:
  gate 0 / legacy 1, unchanged; anchored thin filing: 1,
  unchanged

**P-09 — a non-dict item in a raw list is a parse failure,
not a crash** (`cert-board/board_score.py` +
`score_v4.py`): board_score asserts every item is a dict
alongside the existing list assertion; score_v4 validates in
`score_run` on its own side of v3's `load_findings` (imported
unchanged) and scores the axis `parse_failed`. Before → after:

- board_score on `["not a dict at all"]`:
  `AttributeError: 'str' object has no attribute 'get'` →
  **status parse_failed, 0 received**
- score_v4 on `["not a dict"]`:
  `TypeError: 'str' object does not support item assignment`
  → **status parse_failed, parse_failures 1, run completes**

### Gates and board — scores unmoved; two thin counts corrected

- v3 gate: `v3 gate verdict: PASS (101 checks, 0 failures)` (rig-only, recorded)
- rescore-v4 gate incl. Part F: `gate verdict: PASS (0 failures)` (rig-only, recorded)
- Bundled example: `EXAMPLE: PASS — task 1 scores 1.000 in gate mode`
- Recorded-board comparison (scratch copies of runs/variant-a,
  variant-b, rep2/variant-a, rep2/variant-b, rep3/variant-a;
  gate and legacy modes; recorded `runs/analysis.json` not
  overwritten): **no score moved anywhere** — every per-task
  score, board mean, exclusion rate and degenerate count is
  identical to the pre-sweep-2 baseline (rep-1 A gate 0.238 /
  exclusion 0.021; rep-2 A gate 0.229 / exclusion 0.040;
  legacy paired figures unchanged). The only movements are
  the two P-08 thin-count corrections, both in legacy mode,
  both filings whose thin flag was the bug: rep-1 variant-a
  legacy thin 3 → 1 (cert-hard-01 and cert-hard-02, both
  presence-failed with "no verbatim evidence quote"; the
  surviving flag is cert-hard-03's anchored thin filing, and
  legacy now agrees with gate's 1) and rep-2 variant-a legacy
  thin 3 → 0 (cert-hard-01/02/03, all presence-failed; legacy
  now agrees with gate's 0). No legacy SCORE moved — thin
  counts are a report category, never an input to scoring.

### Files changed in the hole-sweep-2 pass

- `score_v4.py` — P-09 guard in `score_run` + header record
  (rig + release, byte-identical, md5 `973d3ca5…`)
- `cert-board/board_score.py` — P-08 (presence-gated thin
  annotation) and the board half of P-09, header record
- `rejected-edit-buffer.md` — P-08 and P-09 landing records
- `UPGRADE-REPORT-2026-12-21.md` — this section

*Hole-sweep-2 pass executed 21 Dec 2026 at Andy's order and
pushed at his follow-up order the same day (the push that
carries this section is the follow-up; its commit is recorded
in the sync record, not in this text, which was written before
it).*

## Round 4 — Aether's rulings 1, 2a, 2b, 3, 4 landed (21 Dec 2026, Andy's tap: land all of it, re-run everything, then push)

Aether's round-4 review (verified by her in-tree at `ba6cf522`)
returned five answers: a re-spec of presence and the degenerate
rule (Q1, resolving P-07 her way), two structural divergence
classes underneath P-08 (Q2), a completion of P-09 (Q3), a
close-the-seam-anyway ruling on marker-only lines (Q4), and
acceptance of the P-05 / P-06 residuals (Q5 — no work). Andy
tapped "land all of it". Samus independently verified ruling 1's
two arms and ruling 3's mechanism before the tap; the landing
below was then verified end-to-end (38-probe suite, all gates,
full recorded-board comparison, filing-grain agreement table).

### Ruling 1 — presence loses its length arm; the degenerate rule carries "not evidence at all" (P-07 resolved, her spec)

`check_evidence.filing_problems` required a verbatim quote of
>= 8 characters measured on the raw evidence string. Aether
showed the arm wrong in both directions, and both arms reproduce
at `ba6cf522`: `any(` and `qty` fail presence ("no verbatim
evidence quote") though they are genuine evidence for
call-shaped defects, while the escape-dressed `"a\n\n\n\n"`
(9 raw characters) passes presence, normalises to `a`, anchors
against any material containing that letter, and is scored
(thin-flagged). Landed, her spec:

- **Presence = non-empty and not a placeholder. No length
  test.** The length arm is deleted from `filing_problems`; the
  other presence problems ("no file" / "no line") are
  unchanged, and "placeholder" keeps its existing definition
  (the stripped quote, lowercased, in `PLACEHOLDERS`, which
  includes the empty string). **This breaks the "imported
  unchanged" seal on check_evidence** — the module every
  scorer imports untouched by design — at Andy's explicit
  order, on Aether's written ruling (she declined to sign the
  no-touch fallback: "a padded single character would then buy
  a full defect credit with no evidence at all"). The break is
  recorded here, in the buffer (P-07), in check_evidence.py's
  own docstring, and in score_v4.py's header. v3's
  `load_findings` was NOT touched; it stays imported unchanged.
- **Degenerate redefined:** after all stripping and
  normalisation, a quote is degenerate iff it contains **no
  alphanumeric run of length >= 2** (replacing "zero
  alphanumeric characters"). One interpretation is named
  loudly: read literally over space-separated tokens, her spec
  still excludes `d = r[0]` (its alphanumerics d, r, 0 are all
  isolated singles), yet her own 10-shape probe set requires
  `d = r[0]` to anchor — it is genuine evidence for a defect
  that is by definition a 1–2 character name, and the run->=3
  form died on exactly this quote in round 2. The reading
  consistent with all ten shapes is the alphanumeric
  **projection** (remove every non-alphanumeric character;
  ask whether what remains has length >= 2): `d = r[0]` ->
  "dr0" (3, anchors), `a` -> "a" (1, degenerate), `any(` ->
  "any" (anchors). Implemented as: degenerate iff the stripped
  quote carries fewer than 2 alphanumeric characters in total.
  Flagged here and in the code for her next round.
- **Thin re-based on the same floor:** thin iff the projection
  is >= 2 AND stripped length < 8 — reported with the named
  reason, scored, never excluded. Thin and degenerate are
  mutually exclusive by construction (verified over a 22-shape
  battery plus the acceptance probes).

Acceptance probes (Aether's 10 shapes, all PASS post-landing;
pre-landing the same suite shows the two failure arms above):
padded one letter -> degenerate; bare one letter -> degenerate;
escape-dressed one letter -> degenerate; `any(`, padded `any(`,
padded `qty`, `d = r[0]`, padded `d = r[0]` -> all anchor
(thin-flagged where stripped < 8; `d = r[0]` is exactly 8, not
thin); marker-only -> degenerate; empty -> presence failure;
a 12-char quote (`validate_x()`) unaffected.

### Ruling 3 — parse status is not score-bearing (P-09 completed)

Aether measured the sweep-2 form: a clean task whose raw list
holds one valid filing and one bare string reported
`parse_failed`, 0 filings received, **score 1.0** — and
`CALL FAILED` on a clean task also scored 1.0. The crash was
gone; the failure had become silent and, on clean tasks,
rewarded. Landed, her spec, in `cert-board/board_score.py`
(and the same shape in score_v4's parse path):

- A raw list keeps its dict filings; ONLY the malformed
  (non-dict) items are dropped, counted as a reported category
  (`malformed_items: n` per task and board-wide), status
  **`parse_partial`**. Denominators are items RECEIVED,
  malformed included.
- A file that yields nothing scoreable — CALL FAILED,
  unparseable, not a list, or all-malformed — is
  **`not_scored`**: score null, excluded from the board mean.
  The old `parse_failed` / `call_failed` task statuses are
  retired in board_score (the run-log statuses in
  run_board_groq.py are a different record and are untouched).
- One interpretation, named: her "empty" is read as an empty
  or contentless FILE. A valid empty list (`[]`) is a
  reviewer's genuine zero-filing answer — the board's clean
  tasks are scored on exactly that basis (1 − 0.25·FP), and
  the rep-averaged analysis Aether herself reproduced rests on
  those scores — so `[]` stays status `ok` and scored (0.0 on
  a defect task, as before). Recorded for her next round.
- score_v4's rig path mirrors the shape on its own side of
  v3's `load_findings`: malformed items dropped and counted
  (`malformed_items` per task and per run), axis status
  `parse_partial` when dicts remain, `not_scored` when none
  do. Task-score inclusion in score_v4 still follows v3
  exactly — the v3 regression gate pins it — and no recorded
  rig set contains a malformed item, so no rig figure can
  move (verified: gates below).

Probes (all PASS post-landing; pre-landing they show Aether's
measurements exactly): clean task + one valid FP filing + one
bare string -> parse_partial, score 0.75 (the valid filing's),
malformed_items 1, filings_received 2; clean task + only a bare
string -> not_scored, score null; CALL FAILED on a clean task
-> not_scored (was call_failed, 1.0); truncated JSON on a clean
task -> not_scored (was parse_failed, 1.0); valid `[]` on a
defect task -> ok, 0.0; board mean computed over scored tasks
only (71 of 72 in the synthetic mix). `malformed_items` is
added to the protocol's required report line
(test-protocol.md).

### Ruling 4 — zero-content lines never match (P-12)

In the per-line fallback, lines that strip to zero content are
now filtered from BOTH the quote's and the material's line
lists (`score_v4._quote_matches` / `quote_in_shown`), so a
marker-only quote line can no longer match a different
marker-only material line. Aether's reasoning is the landing
standard: the seam moved no score today only because the
degenerate gate stops a marker-only quote first — "a rule that
only holds because another rule holds is the same seam as
P-04 and P-08". Deliberate consequence, named: a genuine
multi-line quote carrying an internal marker-only line now
anchors on its content lines in order (the marker line is
ignored on both sides), where before the marker line itself
had to be found in the material. Recorded-board comparison:
no recorded filing's verdict changed (below).

### Ruling 2a — one shared material resolver (P-10)

New module `shown_material.py`, imported by both scorers.
Fixed search order for (run_dir, task, axis):

1. `<run_dir>/prompts/<task>-<axis>.txt` (axis given; rig layout)
2. `<run_dir>/prompts/<task>.txt` (cert-board layout)
3. `<run_dir.parent>/prompts/<task>-<axis>.txt`
4. `<run_dir.parent>/prompts/<task>.txt`

The winner is recorded in the output: score_v4 per task as
`material_sources` (per axis), board_score per task as
`material_source`. Aether's demonstrated case — only
`<task>.txt` present — now resolves identically in both
scorers (probe: score_v4 state `verified`, was
`not_verifiable`; board_score unchanged, it already read that
file). On every recorded run the locatability verdicts agree
between the scorers (agreement table below).

### Ruling 2b — one shared run-dir contract (P-11)

The contract, defined once: a run dir is in the **cert-board
layout** when `raw/` holds `<task>.txt` files (no axis suffix)
with `prompts/<task>.txt` material; it is in the **rig layout**
when `raw/` holds `<task>-<axis>.txt` files with
`prompts/<task>-<axis>.txt` material. `score_v4.score_run`
detects the board layout and processes it through the SAME
evidence gate (`score_board_run`: `evaluate_filing` per filing
over the board's task universe — the board/ task dirs, 72,
which include the 8 cert-clean tasks the manifest does not
carry), returning per-filing verdicts and the gate counts.
Ground truth is NOT unified — v3's matchers here, the
manifest's keywords in board_score — and the protocol now
states where the claims live: **a board mean and a v4 score
are not comparable numbers**; the filing-grain gate verdict is
the shared quantity (test-protocol.md, scorer section).

Acceptance (post-landing, release tree, read-only runs):

| run | mode | filings (board = v4) | unanchored agree | thin agree | anchored (board = v4) |
|---|---|---|---|---|---|
| variant-a | gate | 96 = 96 | yes (0 = 0) | yes (3 = 3) | 96 = 96 |
| variant-a | legacy | 96 = 96 | yes (0 = 0) | yes (3 = 3) | 96 = 96 |
| variant-b | gate | 113 = 113 | yes (113 = 113) | yes | 0 = 0 |
| variant-b | legacy | 113 = 113 | yes (113 = 113) | yes | 0 = 0 |
| rep2/variant-a | gate | 75 = 75 | yes | yes | 75 = 75 |
| rep2/variant-a | legacy | 75 = 75 | yes | yes | 75 = 75 |

Pre-landing baseline, for the record: score_v4 on variant-a
processed **0** filings (Aether's measurement, reproduced).
rep3/variant-a's raw dir is empty (the rep was cap-blocked;
run-log only) — both scorers process 0 filings there, and
there is no filing set to agree on. Material-locatability
disagreements between the scorers on the runs above: none.
Her block on the claim "both scorers agree" is therefore
lifted at filing grain, on the shared contract; the claim is
not made at score grain, by design (above).

### Gates — all PASS, no superseded-spec check updates

- v3 gate: `v3 gate verdict: PASS (101 checks, 0 failures)` (rig-only, recorded)
- rescore-v4 gate incl. Part F: `gate verdict: PASS (0 failures)` (rig-only, recorded)
- Bundled example: `EXAMPLE: PASS — task 1 scores 1.000 in gate mode`

**No gate check encoded the old presence behaviour in a way
that needed updating** — the gates pin scores and the two
Part E reasons ("no line" for the citation-stripped filing,
"phantom" for the invented-quote filing), both of which the
new presence rule still produces; legacy sets exclude nothing
under either presence rule, and round 4's gate-mode filings
carry full citations. The superseded-spec clause of the
landing order was therefore not exercised; stated explicitly
so the absence is a finding, not an oversight. Rig sets score
under score_v4 exactly as recorded (gate Parts A–D pin this),
so ruling 2b's no-rig-regression condition holds.

### Recorded-board comparison — every movement named

Method: board_score re-run on scratch copies of every recorded
run dir (variant-a, variant-b, rep2/variant-a, rep2/variant-b,
rep3/variant-a, prefix-p01 and its two variant subdirs), gate
and legacy, pre-change code vs post-change code, field-level
diff over status / score / credits / FP / received / excluded /
reported / rates / thin / degenerate per task and board-wide;
plus a full analyze_reps re-run on scratch trees both sides.
(The recorded `runs/analysis.json` multi_rep GATE figures are
stale — they predate the P-03 + P-04 landing; the baseline
here is a fresh pre-change re-run, which reproduces the
round-2/sweep figures: rep-1 A gate 0.238 / exclusion 0.021,
legacy paired diff +0.0868.)

**Zero-movement categories (explicit):** variant-b (both
modes), rep2/variant-b, rep3/variant-a, and all three
prefix-p01 dirs: no field moved anywhere. Everywhere: no
degenerate count moved; no filing that was anchored became
unanchored; no legacy per-task score, credit or FP count moved
anywhere; no malformed items exist in any recorded raw
(verified by scan), so ruling 3's drop-and-count changed no
recorded filing set.

**Movements — all in variant-a and rep2/variant-a, all from
ruling 1 except the three status changes from ruling 3:**

The bare `except:` filings (7 raw characters) are the whole
story. In variant-a, cert-hard-01 and cert-hard-02 each carry a
bare `except:` evidence quote; cert-hard-03's is quote-wrapped
(`"except:"`, 9 raw characters), which is why hard-03's filing
passed the old presence arm, scored, and was thin-flagged,
while its two siblings were presence-EXCLUDED in gate mode. In
rep2/variant-a all three cert-hard tasks carry the bare form.

| run / mode | task | movement |
|---|---|---|
| variant-a gate | cert-hard-01 | excluded 1 -> 0; credits 1.0 -> 1.5; score 0.0 -> 0.125; thin 0 -> 1 |
| variant-a gate | cert-hard-02 | excluded 1 -> 0; credits 1.0 -> 1.5; score 0.0 -> 0.125; thin 0 -> 1 |
| variant-a legacy | cert-hard-01/02 | reported 1 -> 0 each; thin 0 -> 1 each; scores/credits unmoved (legacy never excluded them) |
| variant-a (board) | gate totals | excluded 2 -> 0 of 96; exclusion rate 0.021 -> 0.0; thin 1 -> 3; board mean 0.238 -> 0.242 |
| rep2/variant-a gate | cert-hard-01/02/03 | excluded 1 -> 0 each; thin 0 -> 1 each; FP 3 -> 4 each (the recovered filing matches no GT); task scores unmoved (floored at 0.0) |
| rep2/variant-a legacy | cert-hard-01/02/03 | reported 1 -> 0 each; thin 0 -> 1 each; scores unmoved |
| rep2/variant-a (board) | gate totals | excluded 3 -> 0 of 75; exclusion rate 0.040 -> 0.0; thin 0 -> 3 |
| rep2/variant-a, both modes | cert-smells-02/03/05 | status parse_failed -> not_scored; score 0.0 -> null (ruling 3: their raws are truncated JSON — they yield nothing) |
| rep2/variant-a (board) | board mean, both modes | 0.229 -> 0.239 — the three 0.0 scores leave the mean (72 -> 69 scored tasks); no per-task legacy score moved |

**Multi-rep paired figures (analyze_reps re-run, scratch):**
legacy paired diff **+0.0868, CI [-0.0347, +0.2056],
p = 0.1422 — byte-identical to baseline, still not
significant**; within-task rep SDs unchanged (A 0.188 /
B 0.032); legacy subset means unchanged (A 0.512 / B 0.425).
Gate paired diff +0.3819 -> **+0.3871** (CI [0.2448, 0.5347],
p 0.0002), gate subset mean A 0.507 -> 0.512, B unmoved —
entirely the two recovered cert-hard credits in rep 1.

**Aether's prediction, tested:** she predicted ruling 1 would
cause **zero exclusions** on variant-a, the only sub-8 stripped
quotes being three `except:` filings that "keep scoring and
keep the thin flag". Half right, and the wrong half matters:
zero NEW exclusions — confirmed (nothing that scored is now
excluded; degenerate counts unmoved). But two of the three
`except:` filings were NOT scoring — the bare forms were
presence-excluded in gate mode; only the quote-wrapped one
scored. The change therefore RECOVERED 2 excluded filings on
variant-a (exclusion 0.021 -> 0.0) and 3 on rep2/variant-a
(0.040 -> 0.0), moving the two variant-a task scores above.
Her stripped-length census was right; her presence status for
the bare forms was not — she measured the stripped quote, not
the raw-length arm her own ruling abolished. The movements are
the ruling working as intended (genuine short evidence was
being kept out by the ruler — her `any(` demonstration), and
they are recorded here rather than smoothed over.

### Files changed in the round-4 pass

- `check_evidence.py` — ruling 1: length arm removed; seal
  break recorded in the docstring (rig + release, byte-identical)
- `shown_material.py` — NEW: the shared resolver, P-10
  (rig + release, byte-identical)
- `score_v4.py` — rulings 1 (degenerate/thin re-based), 2a
  (resolver + material_sources), 2b (board contract,
  score_board_run), 3 (malformed drop-and-count), 4 (line
  filtering); header record (rig + release, byte-identical)
- `cert-board/board_score.py` — rulings 2a (resolver +
  material_source) and 3 (parse_partial / not_scored /
  malformed_items; board mean over scored tasks); header record
- `test-protocol.md` — report line gains malformed_items;
  run-dir contract + comparability note; changelog entry
  (rig + release, byte-identical)
- `rejected-edit-buffer.md` — P-07 resolution, P-09 completion,
  P-10 / P-11 / P-12 landing records
- `UPGRADE-REPORT-2026-12-21.md` — this section

*Round-4 pass executed 21 Dec 2026 at Andy's order ("land all
of it — rulings 1, 2a, 2b, 3, 4 — re-run everything, then
push"). The push carrying this section is recorded in the sync
record, not in this text, which was written before it.*

### Round-4 addendum — push status (21 Dec 2026)

The round-4 landing above is complete and verified locally.
The push was attempted on 21 Dec 2026 after confirming the
remote head was still `ba6cf522` (list_commits, main), but it
was **not performed**: the connector's egress approval timed
out (`approval_expired`) and the action was aborted by the
approval layer — no commit was created, no file was uploaded,
and the remote remains at `ba6cf522`. The push (7 files:
check_evidence.py, shown_material.py, score_v4.py,
cert-board/board_score.py, test-protocol.md,
UPGRADE-REPORT-2026-12-21.md, rejected-edit-buffer.md) still
needs approval and a re-run; blob-SHA verification and the
sync-record append happen with that push, not before. Where
the buffer entries for P-07 / P-09 / P-10 / P-11 / P-12 say
"landed and pushed", read "landed; push pending approval"
until this addendum is superseded by the sync record.

## Final pass — the ≥1 floor + sweep 3 (21 Dec 2026, Andy's order: "patch that and find additional fixes, last pass through, make it thoroughly"; LOCAL ONLY — no push in this order)

Remote at the start of this pass: `0dbfb8e6` (round 4 pushed
after Andy's approval; Aether installed it as her 1.2.2, a clean
replace, and reported back). **This pass is local only: nothing
was pushed; the remote remains at `0dbfb8e6` and the local
state is ahead of it by exactly the changes below.**

### The patch — Aether's ≥1 floor adopted (the round-5 divergence)

Aether's round-5 report named one real divergence between her
rulings and the shipped build: the build implemented the
degenerate floor as alphanumeric total **≥ 2** (the round-4
projection reading); her ruling is **≥ 1**. Andy ordered it
patched. Landed:

- `score_v4.is_degenerate_quote`: degenerate iff the
  alphanumeric projection is **empty** (zero alphanumeric
  characters after stripping) — was: fewer than 2.
- `score_v4.is_thin_quote`: re-based to projection ≥ 1 AND
  stripped length < 8 — was: projection ≥ 2. Thin and
  degenerate remain mutually exclusive by construction.
- `cert-board/board_score.py` consumes both helpers from
  score_v4; its degenerate naming/counting follows unchanged.

**The tension, named, not hidden.** Her round-4 probe list
required "padded one letter and bare one letter degenerate",
and her round-4 text warned that a padded single character
would "buy a full defect credit with no evidence at all". Her
round-5 statement says the ruling is ≥ 1. The latest statement
governs (Andy's order: patch the divergence she named), so the
two round-4 shapes — padded one letter, bare one letter — are
DELIBERATE spec changes in this landing, recorded in the
`is_degenerate_quote` code comment, the buffer, and here,
flagged for Aether's correction if the round-5 statement was
the loose one. Note for her audit, also recorded in the code:
under ≥ 1 her `exclusion_audit.py` positive control (a
one-character symbol quote verbatim in the material) no longer
fires as an exclusion — the filing anchors, thin-flagged,
instead.

**Acceptance battery** (each shape against material containing
it; pre → post, only the changed rows listed — every other
shape in the battery is byte-identical pre/post):

| shape | pre | post |
|---|---|---|
| `x`, `(x)`, `a`, `"a"` (padded), `a` + 4 literal `\n` (escape-dressed), `**a**`, `` `a` ``, `- a` | degenerate, no anchor | **not degenerate, thin-flagged, anchors** |

Unchanged, verified: `**`, a bare fence, the empty string and
`!!!` are degenerate; `any(` and `qty` anchor thin-flagged;
`d = r[0]` anchors, not thin (stripped length exactly 8);
`except:` anchors thin-flagged; a 12-char quote is unaffected.
A one-character quote anchoring inside a longer unrelated word
(the substring design) fires its thin flag in BOTH scorers and
both modes (probe: v4 thin 1 = board thin 1, verdict verified).

### Sweep 3 — candidate table (every candidate probed live)

Centre of mass: the seams round 4 itself created. IrohRedux
was not re-run (it errored in sweep 1, exit 3, no findings;
the sweeps run on end-to-end reads plus probes).

**CONFIRMED → patched:**

- **P-13 — empty prompts file wins the resolver and turns
  the task phantom.** `resolve_shown_material` returned the
  FIRST existing candidate; a zero-byte (or whitespace-only)
  prompts file at an early candidate beat real material at a
  later one and returned "" as the material, so every filing
  for the task was judged phantom/failed (gate-excluded),
  where a MISSING file yields not_verifiable (anchored).
  Probes (pre): empty run-dir file beat real parent material
  (material `''`, winner = the empty file); whitespace-only
  axis file beat a real task file; a filing against an
  empty-material task → `[False, ["evidence quote not present
  in shown material (phantom shape)"], "failed", thin]`.
  Post: contentless candidates are skipped — the real parent
  material wins; the whitespace case falls to the real task
  file; the empty-only task → `[True, [], "not_verifiable",
  thin]`, the missing-file outcome. Corpus check: no recorded
  prompts file in any recorded run is empty or
  whitespace-only.
- **P-14 — the evidence placeholder set presence-fails
  genuine code tokens.** PLACEHOLDERS = {"", "n/a", "na",
  "none", "-", "null", "todo", "?"}; every entry probed as a
  whole-evidence quote. Code-shaped collisions: `None`
  (Python), `null` (JSON/JS) and `TODO` (a comment marker —
  itself defect-shaped) presence-failed as "no verbatim
  evidence quote" even with the token verbatim in the
  material (`anchors_if_passed: True` for all three). Also:
  an evidence value of JSON null rode str() coercion into
  the string "None" and collided from the other side, while
  numeric evidence (0, 5) passed presence as a "quote".
  Patch (`check_evidence.filing_problems`): the evidence
  test uses EVIDENCE_PLACEHOLDERS = PLACEHOLDERS −
  {"none", "null", "todo"} (the phantom check arbitrates
  those tokens; the LINE test keeps the full set), and a
  non-string evidence value is not a verbatim quote. A
  missing evidence key still defaults to "" and fails as
  before. Post: `None` / `null` / `TODO` → problems [];
  numeric evidence → ["no verbatim evidence quote"].
  Corpus check: no recorded filing carries
  placeholder-shaped or non-string evidence (recorded
  evidence is str or absent throughout).
- **P-15 — the standalone evidence checker kept the P-09
  crash.** `check_evidence.py`'s CLI iterated a raw list
  straight into `filing_problems`; a non-dict item died with
  `AttributeError: 'str' object has no attribute 'get'`
  (actual traceback, pre-patch run) — the crash ruling 3
  removed from both scorers, surviving in the third
  consumer. Patch: `filing_problems` answers a non-dict
  filing with `["malformed filing (not an object)"]`, and
  the CLI's report line labels it `<malformed>`. Post:
  `bad.txt: UNANCHORED '<malformed>' — malformed filing (not
  an object)` / `checked 2 filings: 1 anchored, 1
  unanchored`, exit 1 — a report, not a traceback.
- **P-16 — one stray file reroutes a rig run through the
  board contract.** `_board_layout` read "board iff ANY raw
  stem lacks an axis suffix", so a rig raw dir plus one
  stray `notes.txt` detected as board layout (probe: True)
  and the run would be scored against the board's task
  universe. Patch: an axis-suffixed stem (-standards/-spec)
  anywhere in raw/ decides for the rig — v3's writer always
  emits the suffix — and board layout requires raw files and
  no axis marker. Post: rig+stray → False. Named residual: a
  board dir whose EVERY task name ended in -spec/-standards
  would still read as rig; stems alone cannot separate the
  formats at that edge, and no recorded dir sits near either
  edge (every recorded rig stem carries the suffix; no
  recorded board stem does).
- **P-17 — the rig path's denominators excluded malformed
  items.** Both board paths count malformed items as
  received (ruling 3's denominator rule); score_v4's rig
  path dropped them before counting, so the same raw
  reported different rate denominators depending on the
  layout path taken. Patch: the rig axis loop adds the
  malformed count to `received` and `total_filings`. No
  recorded rig raw contains a non-dict item, so no recorded
  figure moves.

**TESTED-CLEAN (probed, evidence in the sweep log; not
patched):**

- **parse_partial / not_scored at filing grain, both
  scorers:** synthetic board raws (mixed dicts + a stray
  string; CALL FAILED; all-malformed; empty list) produce
  IDENTICAL status / malformed / received / thin /
  degenerate in score_v4's board path and board_score —
  pre- and post-change (mixed: parse_partial, malformed 1,
  received 3, thin 2 = 2; all-malformed: not_scored, 2 = 2;
  CALL FAILED: not_scored, 0 = 0; `[]`: ok). CALL FAILED
  through score_v4's RIG path returns v3's `call_failed`
  with no filings (v3 semantics, frozen, unchanged).
- **Resolver order and winner recording:** run-dir beats
  parent (winner = the run file, recorded in both scorers'
  outputs); axis=None sees only `<task>.txt` candidates, by
  design.
- **Out-of-universe raws:** a raw file for a task outside
  the board universe is ignored IDENTICALLY by both
  scorers (totals 1 = 1; the task appears in neither task
  map) — the universe-first contract working as designed in
  both. Named observation, not a patch: the ignore is
  silent in both scorers alike.
- **Placeholder dressings:** `"none"` (quote-wrapped) and
  `none.` passed presence before this pass while bare
  `none` failed — after P-14 the code-token entries behave
  identically bare and dressed (both pass; phantom
  arbitrates). For the remaining shorthand placeholders a
  dressed form still passes where the bare form fails; the
  dressed token must still match the material verbatim to
  anchor. Named residual, not patched.
- **Floor compositions:** one-alphanumeric quotes in every
  dressing tried across the sweeps (bold, backticked,
  bulleted, wrapped, escape-dressed) anchor thin-flagged
  post-change; zero-content-line filtering does not eat
  one-character content lines (`a\nb` lines both survive the
  P-12 filter).
- **Sweep-1 table, sweep-2 probes, round-2 11 shapes,
  round-4 shape suite:** re-run as regression — every
  behaviour identical except the shapes the ≥1 floor
  deliberately changes (listed above) and the P-13…P-17
  shapes, each with its own before/after probe.

### Gates (verbatim, post-change, against the synced code)

- `v3 gate verdict: PASS (101 checks, 0 failures)` (rig-only, recorded)
- `gate verdict: PASS (0 failures)` (rescore-v4 incl. Part F; rig-only, recorded)
- `EXAMPLE: PASS — task 1 scores 1.000 in gate mode, evidence gate and phantom check exercised`

**Superseded-spec gate checks: NONE.** No gate check encodes
the ≥2 floor, the old placeholder set, or any other behaviour
this pass changed — stated explicitly so the absence is a
finding, not an oversight.

### Recorded-board comparison (scratch copies; `runs/analysis.json` untouched)

28 snapshots (5 board run sets × 2 modes × 2 scorers, plus 4
rig legacy sets × 2 modes), diffed field-by-field pre/post —
per-task scores, statuses, credits, FPs, material sources,
exclusion / unanchored rates and counts, thin counts,
degenerate counts, malformed counts, and every filing
verdict: **ZERO movements.** Aether's audit claims verified
against the recorded board: variant-a carries **zero**
degenerate exclusions under the new floor (0 in both modes,
both scorers — as under the old), and its only sub-8
non-empty quotes are the three `except:` filings (thin = 3,
unchanged). Corpus-wide: **no recorded filing anywhere
(board or rig) carries an alphanumeric projection of exactly
1**, so the floor change has zero recorded cost — the same
shape as her P-05/P-06 residual measurements.

**Filing-grain agreement, re-run post-change** (score_v4 vs
board_score totals, both modes): variant-a 96 = 96,
variant-b 113 = 113, rep2/variant-a 75 = 75, rep2/variant-b
97 = 97, rep3/variant-a 0 = 0 — exclusions, thin, degenerate
and malformed counts equal in all 10 run/mode combinations.

**Legacy paired diff, recomputed** (analyze_reps on a
scratch copy of the board): **+0.0868, CI [−0.0347,
+0.2056], Wilcoxon p = 0.1422 — unchanged, still not
significant**; subset means A 0.512 / B 0.425 and rep SDs
(A 0.188 / B 0.032) unchanged. (The gate-side figures inside
`runs/analysis.json` remain the stale pre-P-03 recorded
ones, as noted in the round-4 section; the fresh
field-by-field snapshot above is the post-change
comparison.)

### Files changed (release + rig twin, byte-identical where duplicated)

- `score_v4.py` — the ≥1 floor + thin re-base; P-16 layout
  detection; P-17 rig denominators; final-pass header.
  Rig/release md5 `4eea72cb…` (identical).
- `check_evidence.py` — P-14 evidence placeholder set +
  non-string evidence; P-15 non-dict guard. md5 `7977aff5…`.
- `shown_material.py` — P-13 contentless candidates skipped.
  md5 `6357982b…`.
- `test-protocol.md` — final-pass changelog entry (the
  denominator rule now stated for all paths). md5
  `6642e201…`, identical in both copies.
- `rejected-edit-buffer.md` — floor supersession entry;
  P-13…P-17 landing entries.
- Harness skill state (`skill-optimizer/SKILL.md`) updated.

**LOCAL ONLY: nothing in this section was pushed. The
GitHub remote remains at `0dbfb8e6`; the push of the
final-pass state awaits Andy's word.**

---

## Hole sweep 4 — fuzz + path + raw-shape pass (21 Dec 2026, Andy's order: "do another scan patch then fix then patch"; LOCAL ONLY — no push in this order)

Sweeps 1–3 were shape batteries and seam hunts. This sweep
brought new angles, in the order worked: (1) seeded
property/invariant fuzzing over the checker's own alphabet,
(2) path handling in the shared resolver, (3) the P-14
two-placeholder-set seam, (4) a second JSON/raw-shape matrix
through both scorers and the standalone CLI, (5) a line-field
type matrix, (6) performance adversaries. Five holes
confirmed and patched (P-18…P-22); the old suites ran only
as regression at the end (43/43, listed below). Probe
scripts and outputs were kept with the sweep's working
papers; every figure below is from an actual run.

### Angle 1 — invariant fuzz (seed 20261221, 20,000 pairs)

Alphabet: the tokens the checker actually faces — code
fragments, markers (`*`, backticks, `#`, `>`, `-`), escapes
(literal `\n`, real newlines, tabs, CRLF), quote wrappings,
code tokens (`any(`, `d = r[0]`, `None`, `TODO`), unicode.
Invariants, with the claim stated before running:

- **(a) thin ⊥ degenerate: 0 violations.** Holds by
  construction (shared `_stripped_quote` basis), now also
  by measurement.
- **(b) stripping idempotence — VIOLATED, characterised,
  NOT patched.** `_stripped_quote` is not a fixed point:
  425 of 20,000 quotes change again under a second
  application (`_normalise_quote`: 814). Smallest repro:
  `"--"` → `"-"` → `""`. Three families, one root — the
  pipeline is a single pass over stages that can expose new
  work for earlier stages: deprefix depth (279; `"--"`),
  unwrap depth (69; `'""dq""'` → `'"dq"'` → `'dq'`), and
  cross-stage exposure (73; ``'`->'`` → `'->'` → `'>'` —
  marker stripping exposes a leading `-` a second deprefix
  would eat). Verdict relevance, measured directly:
  `quote_in_shown(N(q), m)` vs `quote_in_shown(q, m)`
  disagreed on **3 of 20,000** pairs, all in the lenient
  direction (a pre-normalised quote anchors where the raw
  form does not). No caller in the repo pre-normalises —
  both scorers pass raw evidence — and the depth-1 forms
  are the reviewed spec, not accidents: P-03a deprefixes
  each side once (the symmetry IS the depth), and P-03b's
  text says "strip ONE wrapping quote pair". Making the
  normaliser a fixed point would change quote-vs-material
  symmetry and re-open P-03's reviewed trade-offs for a
  surface no input reaches. Recorded here as a design
  note for Aether's spec layer, with counts, rather than
  patched unilaterally.
- **(c) anchor monotonicity: 0 violations** (content added
  as whole lines, prepended or appended; line-merging
  appends are edits, not additions, and are out of the
  claim).
- **(d) no exceptions: 0 violations** across
  quote_in_shown / is_degenerate_quote / is_thin_quote /
  evaluate_filing / filing_problems on the fuzz domain.
  (Two out-of-alphabet None cases were probed separately —
  see P-22.)
- **(e) verbatim containment — VIOLATED, patched as
  P-18.** Claim: a quote with ≥ 1 alphanumeric after
  stripping anchors against any material containing it
  byte-for-byte. **7 violations in 14,163 planted cases**
  (3 more on a second seed), every one the same family:
  the quote carries a literal `\n` sequence AND a
  diff-prefixed line. Smallest repro: quote `'-(->\n42'`
  (literal backslash-n) against ITSELF — no anchor.
  Root cause and fix under P-18 below. Post-patch: **0
  violations on both seeds**, and the random-pair anchor
  count is unchanged (269), so the new candidate widened
  nothing else.

### Angle 2 — path handling (P-19)

Probed against a planted run dir (secret files at run level
and outside the run). Pre-patch, `resolve_shown_material`:

- task `"../secret"` read the run-level file outside
  prompts/; task `"../../secret"` read clean outside the
  run dir; task `"sub/hidden"` read a prompts SUBDIR file;
- a symlink inside prompts/ pointing outside was followed
  to the same outside file;
- a candidate that was a DIRECTORY raised
  IsADirectoryError out of evaluate_filing (whole gate
  run dead);
- a candidate that was a FIFO **blocked read_text()
  forever** (probe killed at 5 s) — one planted special
  file hung every scorer;
- a candidate with invalid UTF-8 raised
  UnicodeDecodeError;
- a 300-character task name raised OSError
  (ENAMETOOLONG) out of the existence check.
- Case variants, trailing space/slash, `".."`, `"."` all
  correctly returned no material; axis strings cannot
  escape (the axis is embedded mid-filename; its traversal
  shapes fell through to the plain candidate). chmod 000
  is untestable in this VM (the sweep runs as root, which
  bypasses permissions); the patch's OSError skip covers
  the EACCES shape by construction.
- P-13's empty-candidate fall-through re-verified.

Fix and before/after under P-19 below. One honesty note:
the fix's FIRST form (resolved parent vs the candidate's
own literal parent, unresolved) failed its own re-probe —
`"prompts/.."` resolves to the run dir, so traversal still
passed. The landed form compares the candidate's resolved
parent against the BASE's resolved prompts dir. The
failed form was never the shipped state at any gate; it
is recorded because the sweep's discipline is that a
patch is its re-probe, not its intention.

### Angle 3 — the P-14 two-set seam: TESTED-CLEAN

Compositions probed (evidence × line over
None/null/TODO/none/n/a/-/N/A/padded forms): the two
tests judge different fields and no composition produced
an inconsistent verdict — evidence `None`/`null`/`TODO`
pass the evidence test and are arbitrated by the phantom
check; the same tokens in the LINE field still read as
"no line" from the full set, which is the documented
intent (a line field reading "none" is a reviewer saying
no line; an evidence field quoting None is quoting code).
Drift risk checked in the source: the sets are defined
from ONE literal — `EVIDENCE_PLACEHOLDERS = PLACEHOLDERS
- {"none", "null", "todo"}` — so there is no second
literal to drift. No patch.

### Angle 4 — raw-shape matrix, round 2 (P-20, P-21)

Through board_score, score_v4.score_board_run and the
rig path, plus the standalone CLI. Designed statuses
held everywhere they existed: dict-not-list, invalid
JSON, empty, whitespace-only → not_scored (board paths)
/ parse_failed (rig); BOM → the same (a BOM raw yields
nothing scoreable on any path; no silent score); CRLF
fine; duplicate keys last-wins identically on both
paths; evidence as nested list / dict / bool / number /
null presence-fails cleanly with no exception (P-14's
matrix, completed); mixed valid+malformed →
parse_partial with malformed counted (ruling 3);
all-malformed and CALL FAILED → not_scored.

Two crash classes survived, both the P-09/P-15 species
(one corrupt artefact kills the whole run, no output):

- **P-20:** a raw path that is a DIRECTORY raised
  IsADirectoryError in all three scoring paths, and an
  invalid-UTF-8 raw raised UnicodeDecodeError in all
  three (in the rig path it escapes through v3's
  load_findings, which is imported unchanged — the guard
  sits on score_v4's side of the import).
- **P-21:** check_evidence.py's CLI still died with
  tracebacks at FILE level (P-15 fixed the item level):
  AssertionError on a dict-shaped raw, JSONDecodeError
  on invalid/empty/BOM files, FileNotFoundError on a
  missing file — exit 1 with a traceback and no report.

Fixes and before/after under P-20 / P-21 below.

### Angle 5 — line-field matrix: TESTED-CLEAN

`line` as string / int / float / NaN / infinity /
negative / zero / 10³⁰ / None / empty / whitespace /
"none" / "None" / "TODO" / list / dict / bool / range
string: no exception anywhere; NaN and the exotic types
read as "line present". One shared function
(filing_problems) serves both scorers, so cross-scorer
consistency holds by construction and the probes
confirm it. Sweep 2's "fail-safe quirk" verdict on NaN
stands, now re-verified under the current code.

### Angle 6 — performance adversaries: TESTED-CLEAN

Worst cases timed: 5 MB single-line material, quote
miss 0.60 s / hit 0.37 s; 38 KB quote vs 5 MB material
0.58 s; 10k-line material with in-order / scattered /
reversed quotes ≤ 0.11 s; 50k-line quote vs 50k-line
material 0.20 s; 100 KB marker runs (asterisks,
backticks) < 0.01 s; 200× literal-`\n` quote < 0.01 s;
1 MB evidence through filing_problems < 0.01 s. Nothing
superlinear; nothing near the 10 s bar. (_lines_in_order
is linear in the material length by iterator
construction; the measurements agree.)

### Patches landed (each with fails-before / passes-after probes)

- **P-18 — quote_in_shown lacked a deprefix-only
  candidate** (`score_v4.py`). The candidate set was
  {raw, _normalise_quote}; the normalised form unescapes
  literal `\n` BEFORE deprefixing, so a quote carrying
  both a literal `\n` and diff-prefixed lines could never
  meet the material (deprefixed, never unescaped), and
  the raw form keeps prefixes the material lost. Added
  the third candidate `_deprefix(str(quote))` — P-03a's
  symmetry repair without P-03b's rendering repairs —
  tried last, skipped when it duplicates an earlier
  candidate. Before: the three fuzz repros and a
  realistic shape (a diff line quoting a string literal,
  `- x = "a\nb"` against its own material) all failed to
  anchor. After: all anchor; absent-text controls still
  fail; fuzz (e) 7 → 0 on both seeds.
- **P-19 — the resolver trusted paths and filesystem**
  (`shown_material.py`). A candidate now wins only if
  it is a regular file whose resolved parent is exactly
  its base's resolved prompts dir, and the read is
  guarded (OSError/RuntimeError skip; decode with
  errors="replace"). Before: traversal/subdir/symlink
  reads outside the prompts dirs, directory crash, FIFO
  hang, UTF-8 crash, ENAMETOOLONG crash (probe outputs
  above). After: every shape returns (None, None) or the
  correct in-dir material; the FIFO case returns in
  0.0 s; an invalid-UTF-8 material stays usable with
  its damaged span replaced; normal and parent-fallback
  (P-13) resolution unchanged; evaluate_filing against
  a directory prompts candidate now returns
  not_verifiable instead of raising.
- **P-20 — raw-file reading unguarded in all three
  scoring paths** (`cert-board/board_score.py`,
  `score_v4.py`). Board paths: the raw gate is now
  is_file (directory/FIFO → "not_run", the missing-file
  outcome) and the read decodes with errors="replace"
  (a damaged raw's filings fail their own checks; the
  run completes). Rig path: score_run wraps its
  v3.load_findings call in (OSError, UnicodeDecodeError)
  → "parse_failed", the rig's existing unreadable-raw
  bucket; v3 itself is not edited. Before: directory
  and invalid-UTF-8 raws raised out of all three paths.
  After: directory → not_run / parse_failed;
  invalid-UTF-8 → the run completes with the raw's
  filings received and checked.
- **P-21 — check_evidence CLI file-level tracebacks**
  (`check_evidence.py`). main() now catches (OSError,
  UnicodeDecodeError, JSONDecodeError, AssertionError)
  per file: prints `<file>: ERROR — not a readable
  filings list (<type>: <msg>)` on stderr, counts the
  file, continues with the remaining files, exits 1.
  Before: dict-raw → AssertionError traceback; invalid /
  empty / BOM → JSONDecodeError traceback; missing file
  → FileNotFoundError traceback. After: each exits 1
  with the clean ERROR line and the checked-filings
  summary; valid files before/after a bad one are still
  checked; the all-valid path is byte-identical output,
  exit 0.
- **P-22 — _deprefix(None) raised** (`score_v4.py`).
  quote_in_shown(q, None) died with AttributeError
  (None.splitlines) while _collapse already tolerates
  None ("s or ''"). _deprefix now returns "" for None,
  mirroring _collapse; quote_in_shown(q, None) returns
  False. No in-repo caller passes None (both call sites
  guard), so no verdict changes — the public function's
  input domain stops raising. Before: AttributeError.
  After: False.

### Gates (verbatim, post-change, final synced code)

- `v3 gate verdict: PASS (101 checks, 0 failures)` (rig-only, recorded)
- `gate verdict: PASS (0 failures)` (rescore-v4 incl. Part F; rig-only, recorded)
- `EXAMPLE: PASS — task 1 scores 1.000 in gate mode, evidence gate and phantom check exercised`

**Superseded-spec gate checks: NONE.** No gate check
encoded any behaviour this sweep changed; the absence
is stated as a finding, as before.

### Board movements — NONE

Recorded-board comparison (scratch dumps of all 7
recorded run dirs × board_score + score_v4.score_board_run
× gate + legacy = 28 snapshots, diffed field-by-field
against a pre-change baseline that reproduced the
recorded final-pass figures exactly — variant-a gate
0.242 / exclusion 0.0 / thin 3 / 96 filings; rep2-a gate
0.239 / 75): **zero snapshots moved** — every per-task
score, status, credit, FP count, material source,
exclusion / thin / degenerate / malformed count and
every filing verdict identical. Filing-grain agreement
recomputed from the post-change dumps: **0
disagreements** in all 14 run/mode combinations
(variant-a 96 = 96, variant-b 113 = 113, rep2-a 75 = 75,
rep2-b 97 = 97, rep3-a and prefix dirs 0 = 0; thin and
unanchored sets equal at filing grain, not just in
count). Legacy paired diff recomputed (analyze_reps on
a scratch copy; `runs/analysis.json` untouched):
**+0.0868, Wilcoxon p = 0.1422 — unchanged, still not
significant**; gate paired diff +0.3871 (p = 0.0002),
unchanged.

### Regression battery (settled suites, post-change)

43/43 PASS: the round-2 11 shapes; the ≥1 acceptance
shapes (single-char quotes anchor thin-flagged in every
dressing); sweep-1's P-05 subsequence and P-06 asterisk
shapes; P-01 backtick and P-03b wrap/escape shapes with
their invented-text controls; the four P-18 shapes
(three anchor, one absent-text control still fails);
round-4 presence shapes and P-14's placeholder matrix;
P-15's non-dict answer; P-16's stray-file layout probe;
P-17's rig denominator probe (malformed 1, received 2);
P-13's empty-prompts fall-through. All sweep-4 probe
scripts re-run post-patch: paths, raws, CLI, line
matrix, seam compositions and performance cases all
behave as recorded above.

### Files changed (release + rig twin, byte-identical where duplicated)

- `score_v4.py` — P-18 third candidate; P-20 board-run
  raw guard + rig load guard; P-22 _deprefix None.
  Rig/release md5 `019d434c…` (identical).
- `shown_material.py` — P-19 resolver guards. md5
  `51c8b108…` (identical).
- `check_evidence.py` — P-21 CLI file-level guard. md5
  `aef8d119…` (identical).
- `cert-board/board_score.py` — P-20 raw guard
  (release only). md5 `8df2e20b…`.
- `rejected-edit-buffer.md` — P-18…P-22 entries; the
  invariant-(b) design note.
- Harness skill state (`skill-optimizer/SKILL.md`)
  updated.

**LOCAL ONLY: nothing in this section was pushed. The
GitHub remote remains at `7f4507cc`; the sweep-4 state
is held locally ahead of it, awaiting Andy's word.**

---

## MatMul-free adaptation (21 Dec 2026, Andy's order) — pointer

At Andy's order, arXiv:2406.02528 ("Scalable MatMul-free
Language Modeling", Zhu et al.) was adapted to Skill Optimizer,
generalised beyond LLMs to AI agents and RLMs (read as Recursive
Language Models), under the standing compass-not-map doctrine:
every candidate was desk-tested against this rig's own recorded
data before being called an improvement, and author-reported
effect sizes are labelled as the paper's, never as ours.

Full document: **`matmul-free-adaptation.md`** in this directory
(the optimiser's "MatMul" named and measured — a 21.0×
normalisation re-read over 161,086 bytes of distinct recorded
material, and ≈ 1,026 reviewer tokens per scored filing over the
three recorded Groq campaigns; the abstract artefact/material/
filing/gate substrate with per-type instantiations and an
applicability condition for future types; the ternary /
MLGRU-scan / element-wise mappings against the existing
anchored–degenerate–phantom scheme; and an honest transfer
audit of the paper's efficiency claims).

Desk-test outcomes (rig only,
`~/workspace/samus/efficient-skill-test/matmul-free-exp/`):
C1 fused prepared material — 0/412 verdict changes, evidence
phase 4.2× cold / 18.7× warm; C2 single-pass dual accounting —
outputs identical on all recorded rig runs, evidence checks
exactly halved; C3 projection pre-filter — NULL result (sound
but rejects 0/1 recorded phantom failures), recommended against;
C4 sequential state-carrying review — not desk-testable with
existing data, stated as a hypothesis with its settling
experiment named. A patch plan ordered by measured value is in
the adaptation doc §6.

**LOCAL ONLY: nothing in this section was pushed, and no
release code was changed. The adaptation and its patch plan
await Andy's review; the GitHub remote is untouched by this
work.**


## Universality addendum (21 Dec 2026, Andy's ask) — pointer

Andy's follow-up to the adaptation: "Can you see what you can
adapt to make it universal?" The result is a sibling design
document, **`universality-addendum.md`** in this directory —
a component audit of the shipped code at `ceff5884` (30
components across score_v4.py, check_evidence.py,
shown_material.py, cert-board/board_score.py and the imported
score_v3.py, classified UNIVERSAL / TEXT-ADAPTER /
RIG-SPECIFIC: 10 / 10 / 10), the smallest type-independent
core it leaves (five abstract inputs — ground truth named as
the fifth; twelve invariants; eight extension points),
per-type adapters (text as shipped; agent traces; RLM
recursion trees; a five-question adapter contract for future
types), an explicit non-universals list, a hand-walked agent
trace sanity check (the core held; two leaks found, both at
the anchor relation: canonicalisation must be stated, and
search scope — whole material vs cited span — is a parameter
the shipped code doesn't have), and an eight-item gap list
tagged design / data / code.

Headline audit finding: the universal core currently exists
twice — `evaluate_filing` and board_score's inline copy —
and P-08 / P-17 were drift between the copies; extracting
one core is gap item 1.

**LOCAL ONLY, DESIGN ONLY: no release code was changed, no
experiment was run, nothing was pushed. The GitHub remote
remains at `ceff5884`; the adaptation and this addendum await
Andy's review together.**

---

## Universality implementation programme (21 Dec 2026, evening — Andy's authorisation by voice ~19:58 AEDT: "If we're in a stable state from the design flow to testing then fixing then implementation. Then do it.")

**LOCAL ONLY — NO PUSH in this order.** Local and remote diverge
deliberately; the remote stays at `ceff5884` and the snapshot
sync record is untouched (12 entries). Working area and full
snapshot battery: rig `universality-impl/` (baseline / stepA /
stepC / stepD / stepE / final snapshot sets, `snapshot.py`,
`scope-measurement.md`, `trace_probe.py`).

### Step 0 — stability gate: PASSED

- v3 gate: `v3 gate verdict: PASS (101 checks, 0 failures)`.
  rescore-v4 gate incl. Part F: `gate verdict: PASS (0 failures)`.
  Bundled example: `EXAMPLE: PASS — task 1 scores 1.000 in gate
  mode, evidence gate and phantom check exercised`.
- Recorded board figures reproduced from a scratch copy of the
  recorded runs: legacy repavg paired diff **+0.0868, CI
  [−0.0347, +0.2056], Wilcoxon p = 0.1422**; gate repavg paired
  diff **+0.3871, p = 0.0002**; variant-a gate exclusion **0.0**,
  gate board mean **0.242** — identical to the record.
- The in-place `cert-board/runs/analysis.json` was found STALE
  (pre-round-4: variant-a exclusion 0.281, gate mean 0.19) —
  29 leaf differences vs a fresh recomputation, every one
  gate-mode variant-a exclusion-related and downstream of it.
  A stale artefact, not code instability; recorded runs are
  read-only evidence and were analysed on scratch copies only.
- Baseline battery captured: 110 snapshot files (94 rig:
  47 run/mode combos × 2 modes; 16 board: 4 run dirs × 2 modes
  × 2 drivers), no errors. Filing-grain agreement baseline:
  **576 task-mode-variant cells, 0 disagreements** between the
  two drivers. not_verifiable census: **ZERO instances** across
  all recorded filings (rig phantom states: 126 not_attempted,
  115 verified, 1 failed; board: 171 verified, 210
  not_attempted).

### Item 1 — extract the core (gap 1): LANDED

New module **`verdict_core.py`**: `AnchorRelation` (frozen
dataclass — name, stated equivalence tuple, scope, and the
presence / degenerate / thin / span / contains callables;
`describe()` for reports), `evaluate_citation` (the one filing
pipeline: presence → degenerate floor → thin → material-None
= not_verifiable → anchor test → verified/failed; the core
never sees ground truth — the gate judges the citation, the
oracle judges identity), and `accumulate_credits` (the one
credit/FP/absorption/score formula). `score_v4.evaluate_filing`
is now a thin wrapper resolving material then delegating;
`board_score`'s inline copy of the pipeline is deleted and it
consumes the same core with the same relation object. The
text adapter's relation is stated in code as
`TEXT_ANCHOR_RELATION`: scope **whole_material** (a filing's
(file, line) addresses the artefact, not the material, which
interleaves brief/spec/diff), equivalence named in application
order (diff-deprefix; markdown-marker-strip; whitespace-
collapse; quote-rendering-repair; ordered-line-subsequence).
**Verification: snapshot diff vs the Step-0 baseline = 0 field
diffs across all 110 snapshot files**; both gates green on the
rewired code. One bug was caught in the rewire before testing
(a dropped `expected =` line in `_score_task`'s call site) and
fixed pre-gate; recorded in the working notes.

### Item 2 — anchor relation as a stated object (gap 2): LANDED as stated object + measurement; file-section scope for text REJECTED on evidence

Measurement first (rig, read-only; full deliverable
`universality-impl/scope-measurement.md`): of 502 received
filings, **261 reach the anchor test** (board 171/381, rig
90/121; the rest are `not_attempted` — variant-b filings carry
no citation fields, and the early rig runs predate the evidence
rule). Shipped whole-material verdict on those 261: **261
verified, 0 failed** — the corpus holds no recorded phantoms.
Under FILE-SECTION scope: **64 flips (24.5%)**, every one
hand-classified **(i) preamble** — board flips are
`cert-missing-*` filings quoting spec lines; rig flips are
spec-axis filings quoting spec sentences. That is the citation
form the briefs' EVIDENCE RULE demands for missing-behaviour
defects (evidence = the spec sentence, cited against the code
file): file-section scope would manufacture 64 phantoms out of
legitimate citations. Under SECTION+PREAMBLE scope: **0
flips**. Fallback cases: 0 (every material in the denominator
has exactly one diff section, so classes (ii)/(iii) are
structurally untestable on this corpus — stated, not implied).
Monotonicity holds (0 violations). **Landing:** the text
relation's stated scope stays whole-material, now as a
measured decision rather than an unexamined default; the
honest caveat rides with it — this corpus cannot prove
whole-material scope catches cross-file phantoms. For the
trace adapter, span scope IS the design (addendum §7.3), and
the core's span machinery was probe-verified (item 6 below).
Buffer entry added for the rejected candidate.

### Item 3 — not_verifiable accounting (gap 3): LANDED

All three drivers (score_v4 rig path, score_board_run,
board_score) now report the state on its own: per-task
`not_verifiable_filings` count, top-level
`not_verifiable_filings` count and
`not_verifiable_filings_list` (mirroring the thin-flag fields).
Gate treatment unchanged — the filing still scores (presence
gates; a resolver miss must not produce the harshest verdict,
P-13's principle); what changed is that the state is no longer
folded silently into the anchored total (addendum invariant
I1). **Verification: the Step-A→Step-C snapshot diff is
exactly the new fields — stripping the three new keys makes
all 110 snapshots identical to the pre-item state, and every
new field is 0 / [] on recorded data** (the census's zero,
now reported rather than assumed).

### Item 4 — C1 fused prepared material: LANDED

`quote_in_shown` restructured around `_PreparedMaterial`
(dep / dep_md / collapsed forms / both line lists computed
once) with a module-level cache keyed by the material string;
verdict logic unchanged (P-12/P-18 comment blocks carried into
their new homes). **Verification: 0 field diffs across all 110
snapshots.** Timing re-measured post-landing, fresh processes,
same 412-filing corpus, whole `evaluate_filing`: shipped
0.303 ms/filing single-pass / 0.263 warm → landed **0.102
single (3.0×) / 0.015 warm (17.9×)**. The desk test's figures
(0.283 → 0.067 cold, 4.2×; 0.262 → 0.014 warm, 18.7×) were
measured interleaved per filing; the warm figure reproduces
theirs (0.015 vs 0.014), the cold figure differs by
measurement shape (their cold pass excludes first-call and
cache-build costs differently) — same direction, same order;
the difference is recorded, not smoothed over. One process
note: the first post-landing timing run measured the wrong
module (a sys.modules collision with the experiment's copy)
and showed ~1.0×; it was caught because it contradicted the
desk test, and re-measured in clean processes. The wrong
numbers were never reported as results.

### Item 5 — C2 single-pass dual accounting: LANDED

`score_run`'s rig path now carries both ledgers in one scan:
each filing is evidence-checked once; `_score_task` runs per
mode on the two finding sets; the requested mode's return is
shaped exactly as the two-pass form shaped it (legacy returns
keep `gate_score`/`gate_board_mean` null). **Verification:
0 field diffs across all 110 snapshots (FULL outputs, both
modes — stronger than the desk test's subset check), and
instrumented evaluate_filing calls on gate-mode runs halved
exactly: groq 16→8, hybrid 22→11, offloaded 24→12.**

### Item 6 — trace capture contract (gap 4): DESIGN ONLY, as ordered

Addendum §7 appended: scoreability requirements (ordered,
addressed steps; per-step channel; verbatim pre-masking
payloads; identity envelope outside payloads; approvals as
steps; termination state), canonicalisation + masking rules
(JSON canonical form; run-scoped identifiers masked on both
sides; content identifiers never masked; capture-time secret
masking is material, and must be capture-visible), span-scope
semantics (span = address (step range, channel); tolerance an
explicit parameter, default zero; unresolvable span =
not_verifiable, never search-elsewhere), and the adapter's
§3.4 answers (anchoring answered; identity oracle not — item
7). Machinery probe: `universality-impl/trace_probe.py`
mechanises the §5 hand-walk against the landed core —
**7/7 PASS**, including F3v phantom under span scope vs
verified under whole-material (leak 2 and its fix), and the
walk's accumulation pair (gate 1.0 / legacy 0.75) reproduced
through `accumulate_credits`. Synthetic probe with
pre-registered expectations; labelled as such, rig only, not
shipped.

### Item 7 — behavioural identity oracle (gap 5): BLOCKED-ON-DATA, as ordered

Not fabricated. Exact data requirement, restated: (a) a defect
taxonomy for agent behaviour — named classes over steps and
step-ranges, at the grain a reviewer could file against; (b)
labelled traces — real or fault-injected runs whose planted/
observed defects are recorded with (span, class) citations, in
enough volume to measure the scorer against (the text side's
standard: a planted-finding board with known denominators).
Until both exist, the trace adapter yields phantom-checked
verdicts, not scores, and any number quoted for it would be
the 0.5-credit failure in a new costume.

### Closing verification (landed code, release tree)

- Gates: v3 `PASS (101 checks, 0 failures)`; rescore-v4 incl.
  Part F `PASS (0 failures)`; bundled example `PASS — task 1
  scores 1.000 in gate mode`.
- Final snapshots taken from the RIG ROOT and the RELEASE
  TREE are identical to the staged final state: **0 field
  diffs across 110 files**. Fresh `analysis.json` from the
  landed code is identical to the Step-0 fresh baseline
  (legacy repavg +0.0868 [−0.0347, +0.2056] p = 0.1422; gate
  repavg +0.3871 p = 0.0002). **Zero movements in every
  pre-existing field, in every category; the only output
  changes anywhere are item 3's added not_verifiable fields
  (all zero on recorded data).**
- Filing-grain agreement on the final state: **576 cells,
  0 disagreements**. Acceptance battery against the landed
  code (≥1-floor shapes, P-13/P-18/P-19/P-22 probes): **17/17
  PASS**. (The sweeps 1–4 probe scripts were not retained as
  files by their runs; their recorded shapes are covered by
  the gate suites — Parts A–F subsume the round-4 probes and
  the negative test — plus this battery. Stated plainly rather
  than claimed as a re-run of scripts that no longer exist.)
- Twins: rig and release byte-identical for score_v4.py
  (md5 `19fe2b3e…`) and verdict_core.py (`cf2b272f…`);
  check_evidence.py (blob `bf8538a5…`) and shown_material.py
  (`f0237c52…`) unchanged from `ceff5884`; score_v3.py
  untouched everywhere. New/changed blobs vs `ceff5884`:
  score_v4.py `edf43863…`, verdict_core.py `aad202fc…` (new),
  cert-board/board_score.py `d86e5a15…`. The addendum gained
  §7 (design only). **Nothing pushed; sync record untouched
  at 12 entries / `ceff5884`.**
