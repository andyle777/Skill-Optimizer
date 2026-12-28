#!/usr/bin/env python3
"""Canonical deterministic scorer for the EfficientSkill scoreboard rig.

Version 4 — 15 Dec 2026 (buffer item D-03 landed at Andy's tap; the
landing standard's evidence condition was met by Reforged Round 4).
Supersedes score_v3.py (v3), which stays the v3 record (its one
later change is an entry-point guard, buffer F-06 — see the
zero-task note below), as do score.py (v2) and every recorded
scores file.

What v4 adds — the ONLY behavioural change: an evidence gate in front
of v3's matching. Matchers, GT, class logic, duplicate absorption and
the base scheme are v3's, imported unchanged from score_v3.py (so the
two scorers' identities cannot drift apart).

The gate, per filing, before matching:
1. Presence (check_evidence.filing_problems): a filing needs a
   file, a line, and a verbatim evidence quote that is non-empty
   and not a placeholder — the citation the D-01 EVIDENCE RULE
   requires of every filing under the amended briefs. NO length
   test (round-4 ruling 1, 21 Dec 2026): the original >= 8
   raw-character arm excluded genuine short quotes ("any(",
   "qty") while admitting escape-dressed one-letter quotes;
   "not evidence at all" is now the degenerate rule's job alone
   (is_degenerate_quote).
2. Phantom shape: when the material the reviewer was shown is
   locatable (one shared resolver, shown_material.py — the
   round-4 layouts: prompts/<task>-<axis>.txt or
   prompts/<task>.txt, in the run dir or its parent), the
   filing's evidence quote must actually
   appear in it. The shown material is a unified diff, so lines are
   de-prefixed (+/-/space markers stripped) and whitespace collapsed
   before the substring test, with a per-line containment fallback
   for quotes that re-wrap lines. A quote absent from the shown
   material is the recorded hallucination shape (a filing about code
   the reviewer never saw — the task-5 "missing import" class).
   When no shown material is locatable for a pass, the phantom check
   is reported as not_verifiable for that pass and only the presence
   check gates — stated in the output, never silent.

Modes:
- Gate mode (default; canonical for runs under the D-01-amended
  briefs, round 4 onward): a filing failing the gate is EXCLUDED
  before matching — it scores neither as a finding nor as an FP —
  and is listed in the output's "unanchored_filings" section with
  its reasons. Nothing is silently dropped.
- Legacy mode (--legacy; for every run set predating the amended
  briefs — rounds 1-3, groq/hybrid/offloaded/rerun-own, the probes):
  the gate runs and reports, but excludes nothing, so legacy sets
  score exactly as v3 scored them and history stays comparable.
  Rationale: those reviewers were never asked for citations;
  excluding their filings would measure brief format, not reviewer
  quality — the failure D-03's landing standard was written to
  avoid. The mode is chosen by the operator per run and recorded in
  the output; it is never inferred silently. (Gate mode on a set
  whose filings carry no evidence fields at all prints a warning.)

Exclusion rate (21 Dec 2026, Andy's order): every score this scorer
emits now carries the gate's price on its face. Per task and for the
board: "exclusion_rate" = filings excluded by the gate / filings
received (structurally 0 in legacy mode, which excludes nothing),
and "unanchored_rate" = filings that failed the evidence check /
filings received (the same filings, counted in both modes — excluded
in gate mode, reported-only in legacy). Rates are null for a task
that received no filings. Reporting rule (test-protocol.md): a
gate-mode score quoted without its exclusion rate is an incomplete
report — a 1.0 bought by excluding a fifth of the filings must read
differently from a 1.0 that excluded nothing. Scoring maths is
unchanged: the rates are computed from counts the scorer already
tracked. One reporting field is corrected in passing: per-task
"unanchored_reported" in legacy mode previously read the gate-mode
exclusion counter (always 0 in legacy); it now counts the filings
actually reported. No score, credit, FP count or board mean moves —
verified by the v3 101-check gate and the rescore-v4 gate including
its new Part F, which pins the rate arithmetic.

P-01 — backtick-tolerant quote matching (landed 21 Dec 2026,
Andy's tap; proposed in the rejected-edit buffer after the
certification-board run): the phantom check's substring test now
also runs with markdown marker characters (backticks and asterisks)
stripped from BOTH the quote and the shown material. Evidence: on
the grown board, variant A took 32 phantom-shape exclusions, 20 of
them cert-missing filings whose quotes differed from the spec lines
they cited only by stripped backticks (``- `validate_order0(record)`:
...`` quoted as `validate_order0(record): ...`). The rig's
historical corpus never hit this because its quotes are code lines.
Underscores are deliberately not stripped (identifier characters).
The change is additive — every quote that anchored before still
anchors — and the full gate re-run at landing (v3 101/101,
rescore-v4 incl. Part F, bundled example 1.000; rig-only,
recorded) confirms no
recorded score moved; legacy mode is untouched in behaviour
(legacy excludes nothing either way).

P-03 + P-04 — quote normalisation completed, degenerate-evidence
floor (landed 21 Dec 2026, Andy's tap, after Aether's review of the
pushed bundle): P-01's re-score left 25 phantom-shape exclusions on
the board in three further formatting shapes, and Aether's split
review landed them as P-03: (a) the quote now receives the same
diff de-prefixing as the material — _deprefix stripped a leading
'-' from material lines as a diff marker while the quote kept its
'- ' bullet, so byte-identical quotes (cert-missing-04/05) failed
on the check's own normalisation; (b) quote-only rendering repairs
— literal \n escape sequences become real newlines and one pair of
wrapping double quotes is stripped (cert-creep / cert-hard /
cert-missing-03) — applied to the quote only, never the material,
so text absent from the material stays absent. Aether also found
the hole P-01 opened (P-04): a quote of nothing but markdown
markers collapses under marker stripping to the empty string,
which is a substring of everything, so it "anchored" against
unrelated material. The floor as first landed required >= 8
characters and >= 3 alphanumeric characters after stripping;
Aether's round-2 review (21 Dec 2026, later the same day)
refused that formulation — its 8-character arm excludes "any(",
a genuine quote of a call-shaped defect, the same failure shape
as the run form's exclusion of "d = r[0]". Her floor replaced
it, and is the current rule: after all stripping and
normalisation a quote is degenerate iff it contains ZERO
alphanumeric characters (see is_degenerate_quote). A quote that
passes that floor but is too thin to identify a defect (fewer
than 8 characters after stripping, >= 1 alphanumeric) is NOT
excluded: it carries the named reason "too thin to identify a
defect" on the filing, reported as its own category, apart from
exclusions (see is_thin_quote). Both changes are additive for
genuine quotes; the full gate re-run at landing and the board
pre/post comparison are recorded in
UPGRADE-REPORT-2026-12-21.md. Same landing also amends the
reporting protocol (Aether §4): gate-mode output now carries the
legacy score of the same filing set beside the gate score
(per-task "legacy_score" / "gate_score", board-level
"legacy_board_mean" / "gate_board_mean") — the exclusion rate
alone does not say which way the exclusions cut.

P-05 + P-06 — hole sweep (landed 21 Dec 2026, Andy's order;
local only, push held): a full sweep of the evidence checker
(visor scan + IrohRedux trace + a probe per candidate class)
confirmed two further holes. P-05 (Aether's candidate from the
P-03 landing): the per-line containment fallback was a set test
— order-blind and multiplicity-blind — so a quote whose lines
appeared anywhere in the material, in any order, or a single
material line quoted twice, "anchored" though the quoted block
never appears. The fallback now requires the quote's lines to
appear in the material in order (a subsequence; excerpting
non-adjacent lines in order still anchors, reordering and
repetition do not). P-06: P-01's marker stripping removed every
asterisk, so operator-distinct code collapsed together — a
quote of "total = price ** qty", or one dropping the operator
entirely, anchored against material reading "total = price *
qty". _strip_md now strips backticks and "**" pairs (the bold
shape P-01's evidence actually cited) and keeps a lone "*" as
the content it is in code. Named trade-off: a quote that drops
single-asterisk italic emphasis from spec text no longer
anchors (no recorded filing uses that shape; the failure is a
reported phantom exclusion, visible, not a silent anchor), and
a quote dropping a "**" still anchors — bold and the power
operator are the same characters, irreducible in this scheme.
Both patches are corpus-clean: full gate re-run (v3 101/101,
rescore-v4 incl. Part F, bundled example 1.000; rig-only,
recorded) and the recorded-board comparison show no score,
exclusion, thin or degenerate figure moving anywhere. Full
sweep record: UPGRADE-REPORT-2026-12-21.md, hole-sweep section.

P-09 — non-dict filing guard (hole sweep 2, landed 21 Dec 2026,
Andy's order): a raw file that parses as a JSON list containing
a non-dict item (a stray string in a messy model output) crashed
the whole scoring run — here with a TypeError at the _axis_pass
assignment, in cert-board/board_score.py with an AttributeError
inside filing_problems. Such an axis/file is now scored as
parse_failed, the rig's existing recorded status for unusable
raws. The guard sits in score_run, on this side of v3's
load_findings (imported unchanged). No recorded set contains a
non-dict filing (every recorded run completed), and the gate
re-run + board comparison at landing show no figure moving.
Full record: UPGRADE-REPORT-2026-12-21.md, hole-sweep-2 section.

Round 4 — Aether's rulings 1, 2a, 2b, 3, 4 (landed 21 Dec 2026,
Andy's tap; full record in UPGRADE-REPORT-2026-12-21.md,
round-4 section; buffer P-07 resolution, P-09 completion,
P-10 / P-11 / P-12):
- Ruling 1 (P-07 resolved, her spec): presence in
  check_evidence.filing_problems loses its length arm — that
  edit breaks the "imported unchanged" seal on check_evidence,
  at Andy's explicit order on Aether's written ruling (she
  declined to sign the no-touch fallback). The degenerate rule
  now carries "not evidence at all" alone: fewer than 2
  alphanumeric characters after stripping (see
  is_degenerate_quote for the run-vs-projection reading her
  probe set forces).
- Ruling 2a (P-10): shown material resolves through ONE shared
  resolver (shown_material.py) imported by both scorers, with
  a fixed search order; the winning path is recorded in the
  output ("material_sources" here, "material_source" in
  board_score).
- Ruling 2b (P-11): one run-dir contract. A cert-board-layout
  run dir (raw/<task>.txt + prompts/<task>.txt) is accepted by
  score_run and processed through this same evidence gate
  (score_board_run below), so both scorers process the same
  filing set from the same run dir. Ground truth stays where
  it lives — v3's matchers here, the board manifest's keywords
  in board_score — so a board mean and a v4 score are NOT
  comparable numbers (test-protocol.md); the filing-grain gate
  verdicts are the shared quantity.
- Ruling 3 (P-09 completed): malformed (non-dict) items in a
  raw list are dropped and counted ("malformed_items"), the
  dict filings still score, and an axis left holding some
  dicts is "parse_partial" (an axis left with none is
  "not_scored"). In board_score a file that yields nothing
  scoreable is "not_scored" and contributes NO score — the
  sweep-2 parse_failed status was score-bearing (a clean task
  scored 1.0 for a failed parse), which Aether measured and
  blocked.
- Ruling 4 (P-12): the per-line fallback never sees a
  zero-content line: lines that strip to nothing are filtered
  from both the quote's and the material's line lists, so a
  marker-only line can no longer match a different marker-only
  line (it previously could, behind the degenerate gate — a
  rule that held only because another rule held, the P-04 /
  P-08 seam shape).

Final pass (21 Dec 2026, Andy's order; LOCAL ONLY — push held
for Andy's word; full record in UPGRADE-REPORT-2026-12-21.md,
final-pass section):
- The degenerate floor adopts Aether's round-5 ruling: >= 1
  alphanumeric in the projection (degenerate iff the
  projection is empty). This supersedes the round-4
  projection->=2 reading on the single-character shapes (her
  round-4 probe list required padded/bare one-letter quotes
  degenerate; her round-5 statement names >= 1 as her ruling
  — the tension is recorded in is_degenerate_quote, not
  smoothed over). Thin re-bases to projection >= 1. Zero
  recorded filings carry a projection of exactly 1, so no
  recorded figure moves.
- P-13 (in shown_material.py): an empty or whitespace-only
  prompts file no longer wins the resolver and turns every
  filing for the task phantom; empty candidates are skipped,
  and material is locatable only if some candidate has
  content.
- P-14 (in check_evidence.py): the evidence placeholder test
  no longer presence-fails genuine code tokens — "none",
  "null" and "todo" are verbatim code (Python None, JSON
  null, TODO markers) and the phantom check arbitrates them;
  a non-string evidence value is not a verbatim quote.
- P-15 (in check_evidence.py): filing_problems survives a
  non-dict filing (the standalone checker's P-09 crash).
- P-16: run-dir layout detection — an axis-suffixed raw stem
  decides for the rig layout (see _board_layout); one stray
  file can no longer reroute a rig run through the board
  contract.
- P-17: the rig path's rate denominators count malformed
  items as received, as both board paths already did (see
  score_run).

Regression gate (rescore-v4/gate-results.json): legacy sets and the
30 probe repeats re-score identical to v3; round 4's rep dirs score
in gate mode identical to their recorded v3 figures (38/38 filings
anchored, 0 excluded); a synthetic negative test shows the gate
excluding a citation-stripped filing and a phantom-quote filing that
v3 scores.

Usage: python3 score_v4.py <run-dir> [--legacy] [--out <path>]
Reads <run-dir>/raw/<task>-<axis>.txt (rig layout) or, when the
run dir is in the cert-board layout, <run-dir>/raw/<task>.txt
(P-11, score_board_run); default output
<run-dir>/scores-rescore-v4.json (recorded scores.json and
scores-rescore-v3.json files are never overwritten).

Zero-task hard error (Grim Jr fix, 15 Dec 2026): on a fresh checkout
with no task fixtures discoverable, the scorer scored zero tasks and
exited 0 — a silent success that reads as a (terrible) result instead
of the setup failure it is. main() now exits 3 with a clear error
when no tasks are discovered, and likewise when no task has any
reviewer output to score. score_run() itself is unchanged, so the
regression gate's recorded figures cannot move. (score_v3.py
originally shared the flaw; F-02 left it there under the v3
freeze, and F-06 — Aether's catch on the published bundle, same
day — added the identical guard to v3's entry point only, its
scoring semantics untouched and its full legacy rescoring gate
re-verified.)
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import score_v3 as v3  # noqa: E402  (canonical v3; imported, not edited here)
from check_evidence import filing_problems  # noqa: E402
from shown_material import (explain_resolution,  # noqa: E402  (B1, 29 Dec 2026)
                            resolve_shown_material)  # noqa: E402  (P-10)
from verdict_core import (AnchorRelation, accumulate_credits,  # noqa: E402
                          evaluate_citation)

ROOT = v3.ROOT


def _collapse(s):
    return re.sub(r"\s+", " ", s or "").strip()


def _deprefix(text):
    if text is None:
        # P-22 (hole sweep 4, 21 Dec 2026): tolerate None the
        # way _collapse does ("s or ''"), so quote_in_shown(q,
        # None) returns False instead of raising AttributeError
        # on None.splitlines(). No in-repo caller passes None
        # (evaluate_filing and board_score both guard), so no
        # verdict changes; the public function's input domain
        # stops raising.
        return ""
    out = []
    for line in text.splitlines():
        if line.startswith(("+", "-")) and not line.startswith(("+++", "---")):
            out.append(line[1:])
        elif line.startswith(" "):
            out.append(line[1:])
        else:
            out.append(line)
    return "\n".join(out)


_shown_cache = {}


def _resolve_cached(run_dir, task, axis):
    key = (str(run_dir), task, axis)
    if key not in _shown_cache:
        _shown_cache[key] = resolve_shown_material(run_dir, task, axis)
    return _shown_cache[key]


def shown_material(run_dir, task, axis):
    """The text the reviewer of (task, axis) was shown, or None.
    Resolution is shared with cert-board/board_score.py through
    shown_material.py (P-10, round-4 ruling 2a): one fixed
    search order covering both layouts — the previous private
    rule here (<task>-<axis>.txt in the run dir or its parent)
    is candidates 1 and 3 of the shared order."""
    return _resolve_cached(run_dir, task, axis)[0]


def shown_material_source(run_dir, task, axis):
    """The path the shown material was read from, or None when
    no candidate exists. Recorded in score_run's output so a
    verdict names the material it was judged against."""
    return _resolve_cached(run_dir, task, axis)[1]


_explain_cache = {}


def material_search(run_dir, task, axis):
    """Why the resolver found no material for (task, axis):
    shown_material.explain_resolution's per-candidate feedback
    log (29 Dec 2026, B1 — sufficient-context pattern: a
    not_verifiable verdict names the specific missing piece,
    not just the bare state). Cached per (run_dir, task, axis)
    like the resolution itself; attached to not_verifiable
    filing entries only, so no recorded score or count moves
    (zero recorded filings sit in that state)."""
    key = (str(run_dir), task, axis)
    if key not in _explain_cache:
        _explain_cache[key] = explain_resolution(run_dir, task, axis)
    return _explain_cache[key]


def _strip_md(s):
    # P-01 (landed 21 Dec 2026, Andy's tap): markdown-marker
    # tolerance. A reviewer quoting a spec line often drops its
    # inline-code backticks (and bold/italic asterisks) while the
    # shown material keeps them, so a faithful quote in stripped
    # formatting read as absent — 32 phantom-shape exclusions on
    # the 21 Dec certification-board run, 20 of them cert-missing
    # filings whose only delta from the material was backticks.
    # Strip those marker characters from BOTH sides before the
    # substring test. Underscores are NOT stripped: they are
    # identifier characters in code (snake_case), and removing
    # them would blur distinct names into false anchors.
    # P-06 refinement (hole sweep, 21 Dec 2026): only "**" pairs
    # are stripped, not every asterisk. A lone "*" in code is an
    # operator (multiplication, unpacking), and stripping it let
    # operator-distinct quotes anchor — "total = price ** qty",
    # or the operator dropped entirely, against material reading
    # "total = price * qty". "**" stays stripped because bold is
    # the emphasis shape the P-01 evidence cited; that a quote
    # dropping a "**" still anchors (bold and the power operator
    # are the same characters) is the named residual.
    return s.replace("`", "").replace("**", "")


def _normalise_quote(quote):
    # P-03 (landed 21 Dec 2026, Andy's tap; Aether's split review).
    # Quote-side normalisation, two parts; the material side is
    # never given part (b).
    # (a) Symmetry: the quote receives the same diff de-prefixing
    # as the material. _deprefix strips a leading '-'/'+'/' ' from
    # material lines as diff markers, but the quote kept its '- '
    # bullet, so cert-missing-04/05 quotes byte-identical to the
    # material lines failed on the check's own normalisation.
    # (b) Rendering repairs, quote only: reviewers paste multi-line
    # code quotes wrapped in one pair of double quotes with
    # newlines escaped as literal \n sequences (cert-creep /
    # cert-hard / cert-missing-03). Unescape the \n sequences and
    # strip one wrapping quote pair, so a rendering variant of the
    # same text is matchable. Text absent from the material stays
    # absent: the material is not repaired, only the quote is.
    q = str(quote)
    if "\\n" in q:
        q = q.replace("\\n", "\n")
    q = q.strip()
    if len(q) >= 2 and q.startswith('"') and q.endswith('"'):
        q = q[1:-1]
    return _deprefix(q)


def _stripped_quote(quote):
    """The quote after every stripping and normalisation the
    evidence check applies: P-03 quote normalisation, P-01
    markdown-marker stripping, whitespace collapse."""
    return _collapse(_strip_md(_normalise_quote(quote)))


def _alnum_count(stripped):
    return sum(1 for ch in stripped if ch.isalnum())


def is_degenerate_quote(quote):
    # P-04 (landed with P-03, 21 Dec 2026; Aether's catch;
    # formulation replaced at her round-2 ruling, same day):
    # after every stripping and normalisation, a quote containing
    # ZERO alphanumeric characters is not evidence at all. P-01's
    # marker stripping collapses a quote of nothing but markdown
    # markers (e.g. "**` **` **") to whitespace, and the empty
    # string is a substring of everything — such a quote
    # "anchored" against unrelated material. Degenerate quotes
    # are unanchored, reason "degenerate evidence" (see
    # evaluate_filing).
    # Formulation history, kept because two earlier forms each
    # excluded genuine evidence: Aether's first spec (one
    # alphanumeric RUN of >= 3) failed the regression gate on
    # round 4's task-2 Mysterious Name quotes "d = r[0]" and
    # "x2 = r[1] * r[2]" (longest run 2); the landed total-count
    # form (>= 8 chars AND >= 3 alphanumerics) excluded "any(",
    # a genuine quote of a call-shaped defect, on its length arm.
    # The zero-alphanumeric form is the whole hole and nothing
    # else: a quote with no letters or digits at all cannot
    # identify anything, and every genuine quote — however
    # short — carries at least one.
    #
    # Round-4 formulation (Aether ruling 1, 21 Dec 2026; P-07
    # resolved): with presence's length arm removed (see
    # check_evidence), the degenerate rule carries "not evidence
    # at all" alone, and her spec for it is: after stripping,
    # the quote contains no alphanumeric run of length >= 2.
    # Read literally over space-separated tokens that spec
    # still excludes "d = r[0]" — its alphanumerics (d, r, 0)
    # are all isolated singles — yet her own 10-shape probe set
    # requires "d = r[0]" to anchor (it is genuine evidence for
    # a defect that is by definition a 1-2 character name; the
    # run->=3 form died on exactly this quote). The reading
    # consistent with all ten shapes is the alphanumeric
    # PROJECTION: remove every non-alphanumeric character and
    # ask whether what remains has length >= 2 ("d = r[0]" ->
    # "dr0", length 3, anchors; "a" -> "a", length 1,
    # degenerate; "any(" -> "any", anchors). That is what is
    # implemented: degenerate iff the stripped quote carries
    # fewer than 2 alphanumeric characters in total. The
    # divergence from the literal wording is named here and in
    # the round-4 report section for Aether's next round.
    #
    # FINAL PASS — round-5 supersession (21 Dec 2026, Andy's
    # order; Aether's round-5 review of the pushed round-4
    # build): her round-5 statement names the remaining
    # divergence herself — "their build implements alnum total
    # >= 2; my ruling said >= 1" — and the >= 1 ruling governs:
    # degenerate iff the alphanumeric projection is EMPTY (zero
    # alphanumeric characters after stripping). A single-
    # character quote ("x", "(x)", a padded or escape-dressed
    # "a") is therefore evidence-shaped: it anchors when present
    # in the material and lands thin-flagged (see
    # is_thin_quote). This DELIBERATELY supersedes two shapes
    # in her round-4 probe list — "padded one letter and bare
    # one letter degenerate" — and sits against her round-4
    # warning that a padded single character must not buy
    # defect credit; the tension is recorded here, in the
    # buffer and in the final-pass report section, flagged for
    # Aether's correction if the round-5 statement was the
    # loose one. Note for her audit: under >= 1 her
    # exclusion_audit's positive control (a one-character
    # symbol quote verbatim in the material) no longer fires
    # as an exclusion — the filing anchors, thin-flagged,
    # instead. Corpus cost measured at landing: zero recorded
    # filings anywhere (board or rig) carry an alphanumeric
    # projection of exactly 1, so no recorded figure moves.
    return _alnum_count(_stripped_quote(quote)) == 0


def is_thin_quote(quote):
    # Thin-quote rule (Aether round-2, Q1 + Q5, 21 Dec 2026): a
    # quote that passes the degenerate floor (>= 1 alphanumeric)
    # but is too thin to identify a defect — fewer than 8
    # characters after stripping — carries the named reason
    # "too thin to identify a defect" ON the filing. It is NOT
    # an exclusion: the filing is scored exactly as before, and
    # thin filings are reported as their own category, apart
    # from the exclusion counts, so a count keeps one meaning.
    # Round-4 basis (ruling 1): "passes the floor" meant
    # the round-4 degenerate floor — an alphanumeric projection
    # of length >= 2 (see is_degenerate_quote) — so thin and
    # degenerate stay mutually exclusive by construction: thin
    # iff projection >= 2 AND stripped length < 8.
    # Final-pass basis (round-5 supersession, 21 Dec 2026):
    # the floor is now projection >= 1 (degenerate iff the
    # projection is empty), so thin re-bases to match: thin
    # iff projection >= 1 AND stripped length < 8. Mutual
    # exclusivity with degenerate holds by construction, and
    # single-character quotes — the round-5 divergence shape —
    # land here: anchored, scored, thin-flagged, never
    # excluded.
    stripped = _stripped_quote(quote)
    return _alnum_count(stripped) >= 1 and len(stripped) < 8


def _lines_in_order(qlines, mat_lines):
    # P-05 (hole sweep, 21 Dec 2026; Aether's candidate from the
    # P-03 landing): the per-line fallback was a set-membership
    # test — order-blind and multiplicity-blind — so a quote
    # whose lines appeared anywhere in the material in any
    # order, or one material line quoted twice, anchored though
    # the quoted block never appears as quoted. The fallback now
    # requires the quote's lines to appear among the material
    # lines in the same order: a subsequence, not necessarily
    # contiguous, so excerpting lines in order still anchors.
    it = iter(mat_lines)
    for q in qlines:
        for m in it:
            if m == q:
                break
        else:
            return False
    return True


class _PreparedMaterial:
    """C1 — fused prepared material (matmul-free adaptation §5,
    landed 21 Dec 2026 on Andy's authorisation): one material's
    normal forms, computed ONCE and cached by the material
    string. The pre-C1 code re-derived them inside
    quote_in_shown for every filing and every candidate form of
    its quote — measured on the recorded corpus, one baseline
    scoring pass pushed 3,390,777 bytes through the normalisers
    over 161,086 distinct material bytes (a 21.0x re-read,
    8,230 B per filing). The desk test (rig, matmul-free-exp)
    showed 0 of 412 recorded filings changing verdict; the
    landing re-verified that on the full snapshot battery. The
    cache is keyed by the material itself and is unbounded,
    like _shown_cache: distinct materials in a scoring process
    are few and small."""
    __slots__ = ("dep", "dep_md", "dep_c", "dep_md_c",
                 "lines", "md_lines")

    def __init__(self, material):
        self.dep = _deprefix(material)
        self.dep_md = _strip_md(self.dep)
        self.dep_c = _collapse(self.dep)
        self.dep_md_c = _collapse(self.dep_md)
        # P-12 (round-4 ruling 4, 21 Dec 2026): a line whose
        # content is zero after markdown stripping (a
        # marker-only line — "**", a bare fence) is filtered
        # out of the material's line lists, plain and stripped
        # alike. Before this, such a line entered md_lines as
        # "" and a marker-only quote line could match a
        # DIFFERENT marker-only material line through the
        # per-line fallback; the whole-quote degenerate gate
        # made that unreachable for a quote of only markers,
        # but a rule that holds only because another rule
        # holds is the P-04 / P-08 seam shape. The quote side
        # is filtered identically in _quote_matches.
        self.lines = [_collapse(l) for l in self.dep.splitlines()
                      if _collapse(_strip_md(l))]
        self.md_lines = [_collapse(_strip_md(l))
                         for l in self.dep.splitlines()
                         if _collapse(_strip_md(l))]


_prepared_cache = {}


def _prepared(material):
    prep = _prepared_cache.get(material)
    if prep is None:
        prep = _prepared_cache[material] = _PreparedMaterial(material)
    return prep


def _quote_matches(q, prep):
    if _collapse(q) in prep.dep_c:
        return True
    if _collapse(_strip_md(q)) in prep.dep_md_c:
        return True
    # P-12 (round-4 ruling 4): zero-content lines are filtered
    # from BOTH line lists (see _PreparedMaterial), so a line
    # that strips to nothing can never be the line that matches.
    qlines = [_collapse(l) for l in q.splitlines()
              if _collapse(_strip_md(l))]
    if qlines and _lines_in_order(qlines, prep.lines):
        return True
    qmd = [_collapse(_strip_md(l)) for l in q.splitlines()
           if _collapse(_strip_md(l))]
    return bool(qmd) and _lines_in_order(qmd, prep.md_lines)


def quote_in_shown(quote, material):
    if is_degenerate_quote(quote):
        return False
    prep = _prepared(material)
    # The raw quote first (every pre-P-03 anchor path unchanged),
    # then the P-03-normalised form. The change is additive.
    # P-18 (hole sweep 4, 21 Dec 2026): a third candidate — the
    # quote deprefixed but NOT unescaped. _normalise_quote
    # unescapes literal \n sequences BEFORE deprefixing, so for
    # a quote that carries BOTH a literal \n and diff-prefixed
    # lines, the unescape re-splits the text and the deprefixed
    # form can never meet the material: the material is
    # deprefixed but never unescaped (P-03b repairs the quote
    # only), and the raw quote keeps its prefixes while the
    # material loses its own. Such a quote failed to anchor
    # against material containing it BYTE-FOR-BYTE verbatim
    # (seeded fuzz, invariant "verbatim containment": 7 of
    # 14,163 planted cases on seed 20261221, 3 more on a second
    # seed — every one this family; smallest repro: quote
    # '-(->\\n42' against itself). The deprefix-only candidate
    # is P-03a's symmetry repair without P-03b's rendering
    # repairs — the same transformation the material receives,
    # applied to the quote — so text absent from the material
    # stays absent. It is tried last and skipped when it
    # duplicates an earlier candidate.
    candidates = [str(quote), _normalise_quote(quote)]
    dep_only = _deprefix(str(quote))
    if dep_only not in candidates:
        candidates.append(dep_only)
    for q in candidates:
        if _quote_matches(q, prep):
            return True
    return False


TEXT_ANCHOR_RELATION = AnchorRelation(
    name="text",
    # E1 stated (gap item 2): the equivalence under which a
    # quote counts as present in the shown material — the
    # normalisation stack, named in application order. Each
    # rule is a scar from a named P-number (see quote_in_shown
    # and _normalise_quote); the relation STATES them so an
    # adapter's equivalence is a declared object, not a repair
    # stack nobody listed (addendum §5, leak 1).
    equivalence=("diff-deprefix (P-03a symmetry; P-18 deprefix-only "
                 "candidate)",
                 "markdown-marker-strip: backticks and ** pairs "
                 "(P-01, refined P-06)",
                 "whitespace-collapse",
                 "quote-rendering-repair, quote side only: "
                 "literal \\n unescape + one wrapping quote pair "
                 "(P-03b)",
                 "ordered-line-subsequence fallback over "
                 "zero-content-filtered lines (P-05, P-12)"),
    # Scope, stated (addendum §5, leak 2): the text adapter
    # searches the WHOLE material. A filing's (file, line)
    # citation addresses the artefact under review, not the
    # material — the material interleaves brief, spec and diff,
    # and the evidence legitimately lives outside the cited
    # file's diff section (the rig measurement is recorded in
    # universality-impl/scope-measurement.md). Whole-material
    # is therefore this adapter's declared choice, not an
    # accident of the implementation; adapters whose citations
    # ARE addresses into their material (traces: step ranges)
    # declare scope="span" instead.
    scope="whole_material",
    presence_problems=filing_problems,
    is_degenerate=is_degenerate_quote,
    thin_reason=lambda evidence: (
        "too thin to identify a defect"
        if is_thin_quote(evidence) else None),
    span_of=lambda filing: None,
    contains=lambda evidence, material, span: quote_in_shown(
        evidence, material),
)


def evaluate_filing(f, run_dir, task, axis):
    """Returns (anchored, reasons, phantom_state, thin_reason).
    phantom_state: verified | failed | not_verifiable | not_attempted.
    thin_reason is "too thin to identify a defect" when the filing's
    evidence quote is thin (is_thin_quote) — an annotation carried
    on the filing, never a ground for exclusion — else None.

    The pipeline itself is verdict_core.evaluate_citation (gap
    item 1: ONE core, parameterised by TEXT_ANCHOR_RELATION);
    this wrapper supplies the material (E7: the shared resolver,
    memoised) and unpacks the core's verdict dict into the
    long-standing 4-tuple this scorer's drivers consume."""
    material = shown_material(run_dir, task, axis)
    verdict = evaluate_citation(f, material, TEXT_ANCHOR_RELATION)
    return (verdict["anchored"], verdict["reasons"],
            verdict["phantom_state"], verdict["thin_reason"])


def _score_task(task, findings):
    """v3's matching loop, verbatim logic, over a prepared findings list."""
    gt = [(ax, cls, m) for (t, ax, cls, m) in v3.GT if t == task]
    filings = [[] for _ in gt]
    fps = 0
    for f in findings:
        t = v3.text_of(f)
        hit = None
        for i, (ax, cls, m) in enumerate(gt):
            if f["_axis_pass"] == ax and m(t):
                hit = i
                break
        if hit is None:
            fps += 1
        else:
            filings[hit].append(f)
    expected = v3.EXPECTED_COUNT.get(task, 0)
    credits, absorbed, _per_bucket, score = accumulate_credits(
        filings, [cls for (_ax, cls, _m) in gt], fps, expected,
        lambda f: f.get("class"),
        clean_task=(task == "task-5-clean-suppression"))
    return credits, fps, absorbed, score


def _board_layout(run_dir):
    """P-11 (round-4 ruling 2b): the cert-board run-dir layout —
    raw/<task>.txt files whose stems carry no axis suffix —
    as opposed to the rig layout's raw/<task>-<axis>.txt.

    P-16 (final pass, 21 Dec 2026): the axis suffix is the rig
    format's own marker — v3's writer always emits it — so an
    axis-suffixed stem anywhere in raw/ decides for the rig,
    however many other files sit beside it. The first form of
    this test (board iff ANY stem lacks the suffix) let one
    stray file (a notes.txt, an editor artefact) in a rig raw
    dir silently reroute the whole run through the board
    contract, scoring the board's task universe against a rig
    dir. Named residual: a board dir whose EVERY task name
    ended in -spec/-standards would still read as rig — the
    two formats cannot be separated by stems alone at that
    edge, and no recorded dir sits near either edge (every
    recorded rig stem carries the suffix; no recorded board
    stem does)."""
    raw = Path(run_dir) / "raw"
    if not raw.is_dir():
        return False
    stems = [p.stem for p in raw.glob("*.txt")]
    if any(stem.endswith(("-standards", "-spec")) for stem in stems):
        return False
    return bool(stems)


def _board_tasks(run_dir):
    """The cert-board task universe, in the board's own terms —
    board_score's definition first: the board/ task dirs (72:
    the manifest's 64 defect tasks plus the 8 cert-clean tasks,
    which carry no planted findings and so no manifest entries);
    else the shipped manifest beside this scorer; else the run
    dir's raw stems."""
    board = Path(__file__).parent / "cert-board" / "board"
    if board.is_dir():
        tasks = sorted(d.name for d in board.iterdir() if d.is_dir())
        if tasks:
            return tasks
    manifest = board / "manifest.json"
    if manifest.exists():
        try:
            return sorted({m["task"] for m in
                           json.loads(manifest.read_text())})
        except Exception:
            pass
    raw = Path(run_dir) / "raw"
    return sorted(p.stem for p in raw.glob("*.txt")) if raw.is_dir() else []


def score_run(run_dir, legacy=False):
    run_dir = Path(run_dir)
    if _board_layout(run_dir):
        # P-11 (round-4 ruling 2b): one run-dir contract — a
        # cert-board-layout run dir is processed through this
        # same evidence gate (score_board_run), so both scorers
        # process the same filing set from the same run dir.
        return score_board_run(run_dir, legacy=legacy)
    raw_dir = run_dir / "raw"
    # C2 — single-pass dual accounting (matmul-free adaptation
    # §5, landed 21 Dec 2026 on Andy's authorisation): the
    # gate/legacy pair was scored as TWO full passes — gate
    # mode recursively re-ran the whole legacy pass, so every
    # filing's evidence check ran twice to produce the paired
    # figures the protocol requires. The evidence verdict is
    # mode-independent (the modes differ only in what they DO
    # with an unanchored filing — exclude vs report), so one
    # scan now carries both ledgers: each filing is
    # evidence-checked ONCE, and _score_task runs per mode on
    # the two finding sets (matching is cheap; the evidence
    # check was the dense operation). Desk test (rig,
    # matmul-free-exp): outputs identical on the recorded rig
    # runs, evaluate_filing calls exactly halved (22→11,
    # 24→12, 16→8); the landing re-verified identity on the
    # full snapshot battery, field by field, both modes.
    ledgers = {False: {"results": {}, "unanchored": [],
                       "thin_flagged": []},
               True: {"results": {}, "unanchored": [],
                      "thin_flagged": []}}
    not_verifiable = []
    parse_failures = 0
    total_filings = 0
    fieldless = 0
    phantom_states = set()
    for task in v3.ALL_TASKS:
        findings = {False: [], True: []}
        statuses = {}
        material_sources = {}
        stats = {False: {"received": 0, "excluded": 0,
                         "unanchored_n": 0, "thin_n": 0,
                         "degenerate_n": 0, "nv_n": 0,
                         "malformed_n": 0},
                 True: {"received": 0, "excluded": 0,
                        "unanchored_n": 0, "thin_n": 0,
                        "degenerate_n": 0, "nv_n": 0,
                        "malformed_n": 0}}
        for axis in ("standards", "spec"):
            try:
                status, found = v3.load_findings(raw_dir, task, axis)
            except (OSError, UnicodeDecodeError):
                # P-20 (hole sweep 4, 21 Dec 2026): v3's loader
                # (imported unchanged) reads the raw file
                # unguarded — a raw path that is a directory or
                # holds invalid UTF-8 raised out of it and
                # killed the whole score run. On this side of
                # the import the axis is "parse_failed", the
                # rig's existing bucket for a raw that cannot
                # be read as filings. v3 itself is not edited.
                status, found = "parse_failed", []
            if status == "ok":
                # P-09 completed (round-4 ruling 3, 21 Dec 2026):
                # a raw list holding malformed (non-dict) items
                # keeps its dict filings — drop ONLY the malformed
                # items and count them (malformed_items); the axis
                # is "parse_partial" when dicts remain and
                # "not_scored" when none do. The hole-sweep-2 form
                # (whole axis parse_failed, nothing scored) is
                # superseded: Aether measured that status
                # score-bearing in board_score (a clean task
                # scored 1.0 for a failed parse) and blocked it.
                # load_findings itself is v3's, imported
                # unchanged; the handling sits on this side of it,
                # as the sweep-2 guard did.
                dicts = [x for x in found if isinstance(x, dict)]
                malformed_axis = len(found) - len(dicts)
                if malformed_axis:
                    for mode_legacy in (False, True):
                        stats[mode_legacy]["malformed_n"] += malformed_axis
                        # P-17 (final pass, 21 Dec 2026): malformed
                        # items count toward the denominators — the
                        # rates below are over items RECEIVED, as in
                        # both board paths (ruling 3's denominator
                        # rule). No recorded rig raw contains a
                        # non-dict item, so no recorded figure moves.
                        stats[mode_legacy]["received"] += malformed_axis
                    total_filings += malformed_axis
                    found = dicts
                    status = "parse_partial" if dicts else "not_scored"
            statuses[axis] = status
            material_sources[axis] = shown_material_source(
                run_dir, task, axis)
            if status == "parse_failed":
                parse_failures += 1
            for f in found:
                f["_axis_pass"] = axis
                total_filings += 1
                if "line" not in f and "evidence" not in f:
                    fieldless += 1
                anchored, reasons, pstate, thin_reason = evaluate_filing(
                    f, run_dir, task, axis)
                if pstate in ("verified", "failed", "not_verifiable"):
                    phantom_states.add(pstate)
                if pstate == "not_verifiable":
                    # Gap item 3 (universality programme, 21 Dec
                    # 2026; addendum invariant I1): material not
                    # locatable is a NAMED state, reported on its
                    # own — never silently inside the anchored
                    # total. The filing still scores in both modes
                    # (presence gates; a resolver miss must not
                    # produce the harshest verdict, P-13's
                    # principle), but it is counted and listed as
                    # not_verifiable, here and in both board
                    # paths. Zero recorded filings sit in this
                    # state (census, 21 Dec 2026), so no recorded
                    # figure moves. The state is mode-independent
                    # (the filing is anchored in both ledgers), so
                    # the list is shared and both outputs carry it
                    # identically.
                    for mode_legacy in (False, True):
                        stats[mode_legacy]["nv_n"] += 1
                    not_verifiable.append(
                        {"task": task, "axis": axis,
                         "defect": f.get("defect"),
                         "class": f.get("class"),
                         "file": f.get("file"),
                         "material_search": material_search(
                             run_dir, task, axis)})
                for mode_legacy in (False, True):
                    st = stats[mode_legacy]
                    st["received"] += 1
                    if "degenerate evidence" in reasons:
                        st["degenerate_n"] += 1
                    if anchored:
                        findings[mode_legacy].append(f)
                    else:
                        st["unanchored_n"] += 1
                        ledgers[mode_legacy]["unanchored"].append(
                            {"task": task, "axis": axis,
                             "defect": f.get("defect"),
                             "class": f.get("class"),
                             "file": f.get("file"), "reasons": reasons,
                             "action": "reported_only" if mode_legacy
                             else "excluded"})
                        if mode_legacy:
                            findings[mode_legacy].append(f)
                        else:
                            st["excluded"] += 1
                    if thin_reason and (anchored or mode_legacy):
                        # Thin-quote annotation (Aether round-2):
                        # the filing is scored normally; the
                        # reason rides on the filing as its own
                        # reported category, never inside the
                        # exclusion counts.
                        st["thin_n"] += 1
                        ledgers[mode_legacy]["thin_flagged"].append(
                            {"task": task, "axis": axis,
                             "defect": f.get("defect"),
                             "class": f.get("class"),
                             "file": f.get("file"),
                             "evidence": f.get("evidence"),
                             "reason": thin_reason})
        for mode_legacy in (False, True):
            st = stats[mode_legacy]
            credits, fps, absorbed, score = _score_task(
                task, findings[mode_legacy])
            ledgers[mode_legacy]["results"][task] = {
                "statuses": dict(statuses),
                "material_sources": dict(material_sources),
                "malformed_items": st["malformed_n"],
                "tp_credits": credits,
                "expected": v3.EXPECTED_COUNT.get(task, 0),
                "false_positives": fps,
                "duplicates_absorbed": absorbed,
                "findings_reported": len(findings[mode_legacy]),
                "filings_received": st["received"],
                "unanchored_excluded": 0 if mode_legacy
                else st["excluded"],
                "unanchored_reported": st["unanchored_n"]
                if mode_legacy else 0,
                "exclusion_rate": (round(st["excluded"] / st["received"], 3)
                                   if st["received"] and not mode_legacy
                                   else (0.0 if st["received"] else None)),
                "unanchored_rate": (round(st["unanchored_n"] / st["received"], 3)
                                    if st["received"] else None),
                "thin_filings": st["thin_n"],
                "degenerate_filings": st["degenerate_n"],
                "not_verifiable_filings": st["nv_n"],
                "score": score}
    shaped = {}
    for mode_legacy in (False, True):
        res = ledgers[mode_legacy]["results"]
        shaped[mode_legacy] = {
            "results": res,
            "mean": (round(sum(r["score"] for r in res.values())
                           / len(res), 3) if res else 0.0),
            "excluded_total": sum(r["unanchored_excluded"]
                                  for r in res.values()),
            "unanchored_total": sum(
                r["unanchored_excluded"] + r["unanchored_reported"]
                for r in res.values())}
    results = shaped[legacy]["results"]
    mean = shaped[legacy]["mean"]
    excluded_total = shaped[legacy]["excluded_total"]
    unanchored_total = shaped[legacy]["unanchored_total"]
    # Score pairing (21 Dec 2026, protocol amendment on Aether's §4
    # review): every gate-mode output carries the legacy score of
    # the SAME filing set beside the gate score — per task
    # ("gate_score" / "legacy_score") and board-wide
    # ("gate_board_mean" / "legacy_board_mean") — because the
    # exclusion rate alone does not say which way the exclusions
    # cut: excluded filings that were real defects hide lost
    # credit; excluded filings that were invented hide noise.
    # "score" / "board_mean" keep their mode semantics unchanged.
    # A legacy-mode run names its own score as the legacy side and
    # leaves the gate side null (gate mode was not run) — under
    # C2 both ledgers are always computed in the one scan, and
    # the shaping below keeps the legacy return's gate side null
    # exactly as the two-pass form did.
    if legacy:
        gate_mean = None
        legacy_mean = mean
        for r in results.values():
            r["gate_score"] = None
            r["legacy_score"] = r["score"]
    else:
        gate_mean = mean
        legacy_mean = shaped[True]["mean"]
        for t, r in results.items():
            r["gate_score"] = r["score"]
            r["legacy_score"] = shaped[True]["results"][t]["score"]
    return {"tasks": results, "parse_failures": parse_failures,
            "malformed_items": sum(r["malformed_items"]
                                   for r in results.values()),
            "board_mean": mean,
            "gate_board_mean": gate_mean,
            "legacy_board_mean": legacy_mean,
            "evidence_mode": "legacy" if legacy else "gate",
            "total_filings": total_filings,
            "excluded_filings": excluded_total,
            "exclusion_rate": (round(excluded_total / total_filings, 3)
                               if total_filings else None),
            "unanchored_rate": (round(unanchored_total / total_filings, 3)
                                if total_filings else None),
            "phantom_check": (sorted(phantom_states) if phantom_states
                              else ["not_attempted"]),
            "thin_filings": len(ledgers[legacy]["thin_flagged"]),
            "thin_rate": (round(len(ledgers[legacy]["thin_flagged"])
                                / total_filings, 3)
                          if total_filings else None),
            "thin_flagged_filings": ledgers[legacy]["thin_flagged"],
            "degenerate_filings": sum(r["degenerate_filings"]
                                      for r in results.values()),
            "not_verifiable_filings": len(not_verifiable),
            "not_verifiable_filings_list": not_verifiable,
            "unanchored_filings": ledgers[legacy]["unanchored"],
            "_fieldless_filings": fieldless, "_total_filings": total_filings}


def score_board_run(run_dir, legacy=False):
    """P-11 (round-4 ruling 2b, 21 Dec 2026): the cert-board
    run-dir contract, processed by THIS scorer. A run dir in the
    shipped board layout (prompts/<task>.txt + raw/<task>.txt)
    is evaluated filing-by-filing through the same evidence gate
    as the rig layout (evaluate_filing, axis=None), over the
    board's task universe (_board_tasks) — the same filing set
    cert-board/board_score.py processes from the same dir.

    What this pass deliberately does NOT do: match filings
    against ground truth. The board's ground truth is the
    manifest's keyword scheme and lives in board_score; the rig's
    is v3's matchers. A board mean and a v4 score are therefore
    not comparable numbers (test-protocol.md) — the shared,
    comparable quantity is the filing-grain gate verdict, which
    is why every filing's verdict is returned in
    "filing_verdicts". Task "score" is null here; the gate
    counts (received / excluded / thin / degenerate / malformed)
    are the output.

    Parse handling is ruling 3's, mirroring board_score: a raw
    that is a CALL FAILED, unparseable, not a list, or all
    malformed yields nothing scoreable -> status "not_scored";
    a list with some malformed (non-dict) items keeps its dict
    filings, counts the dropped items ("malformed_items"), and
    is "parse_partial". Denominators are items RECEIVED,
    malformed included."""
    run_dir = Path(run_dir)
    results = {}
    unanchored = []
    thin_flagged = []
    not_verifiable = []
    verdicts = []
    total_received = 0
    total_malformed = 0
    for task in _board_tasks(run_dir):
        raw_path = run_dir / "raw" / f"{task}.txt"
        _material, source = _resolve_cached(run_dir, task, None)
        received = malformed_n = 0
        excluded = unanchored_n = thin_n = degenerate_n = 0
        nv_n = 0
        status = "ok"
        data = []
        if not raw_path.is_file():
            # P-20 (hole sweep 4, 21 Dec 2026): is_file, not
            # exists — a raw path that is a directory or a FIFO
            # exists() but read_text() then raised
            # IsADirectoryError (or blocked forever on the
            # FIFO), killing the whole run. Not a regular file
            # is "not_run", the missing-file outcome. The read
            # decodes with errors="replace": one invalid-UTF-8
            # raw previously raised UnicodeDecodeError out of
            # the run; replacement characters fail the affected
            # filings' checks, the fail-safe direction. The
            # twin guard is in cert-board/board_score.py, and
            # the rig path is guarded at its load_findings call
            # in score_run.
            status = "not_run"
        else:
            raw = raw_path.read_text(encoding="utf-8", errors="replace")
            if raw.startswith("CALL FAILED"):
                status = "not_scored"
            else:
                try:
                    data = json.loads(raw)
                    assert isinstance(data, list)
                except (json.JSONDecodeError, AssertionError):
                    status = "not_scored"
                    data = []
                if status == "ok":
                    received = len(data)
                    dicts = [x for x in data if isinstance(x, dict)]
                    malformed_n = len(data) - len(dicts)
                    if malformed_n:
                        status = "parse_partial" if dicts else "not_scored"
                    data = dicts
        total_malformed += malformed_n
        total_received += received
        for f in data:
            anchored, reasons, pstate, thin_reason = evaluate_filing(
                f, run_dir, task, None)
            if "degenerate evidence" in reasons:
                degenerate_n += 1
            if pstate == "not_verifiable":
                # Gap item 3: the named middle state, counted
                # and listed (see score_run); the per-filing
                # verdict below already carries the state.
                nv_n += 1
                not_verifiable.append(
                    {"task": task, "axis": None,
                     "defect": f.get("defect"),
                     "class": f.get("class"),
                     "file": f.get("file"),
                     "material_search": material_search(
                         run_dir, task, None)})
            verdicts.append({"task": task, "defect": f.get("defect"),
                             "anchored": anchored, "reasons": reasons,
                             "phantom_state": pstate,
                             "thin": thin_reason})
            if anchored:
                pass
            else:
                unanchored_n += 1
                unanchored.append(
                    {"task": task, "axis": None,
                     "defect": f.get("defect"), "class": f.get("class"),
                     "file": f.get("file"), "reasons": reasons,
                     "action": "reported_only" if legacy else "excluded"})
                if not legacy:
                    excluded += 1
            if thin_reason and (anchored or legacy):
                thin_n += 1
                thin_flagged.append(
                    {"task": task, "axis": None,
                     "defect": f.get("defect"), "class": f.get("class"),
                     "file": f.get("file"),
                     "evidence": f.get("evidence"),
                     "reason": thin_reason})
        results[task] = {"status": status,
                         "material_source": source,
                         "malformed_items": malformed_n,
                         "filings_received": received,
                         "unanchored_excluded": 0 if legacy else excluded,
                         "unanchored_reported": unanchored_n if legacy else 0,
                         "exclusion_rate": (round(excluded / received, 3)
                                            if received and not legacy
                                            else (0.0 if received else None)),
                         "unanchored_rate": (round(unanchored_n / received, 3)
                                             if received else None),
                         "thin_filings": thin_n,
                         "degenerate_filings": degenerate_n,
                         "not_verifiable_filings": nv_n,
                         "score": None}
    excluded_total = sum(r["unanchored_excluded"] for r in results.values())
    unanchored_total = sum(r["unanchored_excluded"] + r["unanchored_reported"]
                           for r in results.values())
    return {"layout": "cert-board", "tasks": results,
            "board_mean": None, "gate_board_mean": None,
            "legacy_board_mean": None,
            "evidence_mode": "legacy" if legacy else "gate",
            "total_filings": total_received,
            "malformed_items": total_malformed,
            "excluded_filings": excluded_total,
            "exclusion_rate": (round(excluded_total / total_received, 3)
                               if total_received else None),
            "unanchored_rate": (round(unanchored_total / total_received, 3)
                                if total_received else None),
            "thin_filings": len(thin_flagged),
            "thin_rate": (round(len(thin_flagged) / total_received, 3)
                          if total_received else None),
            "thin_flagged_filings": thin_flagged,
            "degenerate_filings": sum(r["degenerate_filings"]
                                      for r in results.values()),
            "not_verifiable_filings": len(not_verifiable),
            "not_verifiable_filings_list": not_verifiable,
            "unanchored_filings": unanchored,
            "filing_verdicts": verdicts,
            "note": "Evidence-gate pass over the cert-board layout "
                    "(P-11). No ground-truth score: the board's GT "
                    "is the manifest scheme in board_score.py, the "
                    "rig's is v3's matchers — a board mean and a "
                    "v4 score are not comparable numbers. The "
                    "filing-grain verdicts are the shared quantity."}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print("usage: score_v4.py <run-dir> [--legacy] [--out <path>]",
              file=sys.stderr)
        return 2
    legacy = "--legacy" in sys.argv
    run_dir = ROOT / args[0] if not Path(args[0]).is_absolute() else Path(args[0])
    if not run_dir.exists():
        run_dir = Path(args[0])
    out = run_dir / "scores-rescore-v4.json"
    if "--out" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out") + 1])
    result = score_run(run_dir, legacy=legacy)
    # Zero-task hard error (Grim Jr, 15 Dec 2026): scoring nothing is
    # a setup failure, never a result. Two shapes: no tasks were
    # discovered at all (fresh checkout — the task fixtures are not
    # under the scorer's ROOT), or tasks exist but not one axis of
    # any task has reviewer output behind it (empty run dir).
    if result.get("layout") == "cert-board":
        # P-11 board contract: the same hard error, in board
        # terms — no board tasks discovered, or no task with a
        # scoreable pass (ok / parse_partial) behind it.
        if not result["tasks"]:
            print("ERROR: zero tasks scored — no board tasks were "
                  "discovered (no cert-board manifest, board dirs "
                  "or raw files found). This is a setup failure, "
                  "not a score; nothing was written.", file=sys.stderr)
            return 3
        if not any(t["status"] in ("ok", "parse_partial")
                   for t in result["tasks"].values()):
            print("ERROR: zero tasks scored — no scoreable reviewer "
                  f"outputs under {run_dir}/raw (every task is "
                  "not_run / not_scored). This is a setup failure, "
                  "not a score; nothing was written.", file=sys.stderr)
            return 3
        payload = {"scorer": "score_v4.py v4 (15 Dec 2026)",
                   "run": args[0], **result}
        print(json.dumps(payload, indent=2))
        out.write_text(json.dumps(payload, indent=2))
        return 0
    if not result["tasks"]:
        print("ERROR: zero tasks scored — no task fixtures were "
              "discovered (the tasks/ tree is absent under the "
              "scorer's ROOT). This is a setup failure, not a score; "
              "nothing was written.", file=sys.stderr)
        return 3
    if not any(s in ("ok", "parse_partial")
               for r in result["tasks"].values()
               for s in r["statuses"].values()):
        print("ERROR: zero tasks scored — no reviewer outputs found "
              f"under {run_dir}/raw (every axis is not_run / "
              "call_failed / parse_failed / not_scored). This is a "
              "setup failure, not a score; nothing was written.",
              file=sys.stderr)
        return 3
    total = result.pop("_total_filings")
    fieldless = result.pop("_fieldless_filings")
    if not legacy and total and fieldless == total:
        print("WARNING: every filing in this set lacks the line/evidence "
              "fields entirely — the set appears to predate the D-01 "
              "amended briefs. Gate mode will exclude all of it; "
              "--legacy is almost certainly the intended mode.",
              file=sys.stderr)
    result = {"scorer": "score_v4.py v4 (15 Dec 2026)", "run": args[0], **result}
    print(json.dumps(result, indent=2))
    out.write_text(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
