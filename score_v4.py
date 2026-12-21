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
1. Presence (check_evidence.filing_problems, imported unchanged):
   a filing needs a file, a line, and a verbatim evidence quote
   (>= 8 chars, non-placeholder) — the citation the D-01 EVIDENCE
   RULE requires of every filing under the amended briefs.
2. Phantom shape: when the material the reviewer was shown is
   locatable (prompts/<task>-<axis>.txt in the run dir or its parent
   — the round-4 layouts), the filing's evidence quote must actually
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

Regression gate (rescore-v4/gate-results.json): legacy sets and the
30 probe repeats re-score identical to v3; round 4's rep dirs score
in gate mode identical to their recorded v3 figures (38/38 filings
anchored, 0 excluded); a synthetic negative test shows the gate
excluding a citation-stripped filing and a phantom-quote filing that
v3 scores.

Usage: python3 score_v4.py <run-dir> [--legacy] [--out <path>]
Reads <run-dir>/raw/<task>-<axis>.txt; default output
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

ROOT = v3.ROOT


def _collapse(s):
    return re.sub(r"\s+", " ", s or "").strip()


def _deprefix(text):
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


def shown_material(run_dir, task, axis):
    """The text the reviewer of (task, axis) was shown, or None."""
    key = (str(run_dir), task, axis)
    if key in _shown_cache:
        return _shown_cache[key]
    name = f"{task}-{axis}.txt"
    material = None
    for cand in (run_dir / "prompts" / name, run_dir.parent / "prompts" / name):
        if cand.exists():
            material = cand.read_text()
            break
    _shown_cache[key] = material
    return material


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
    return not any(ch.isalnum() for ch in _stripped_quote(quote))


def is_thin_quote(quote):
    # Thin-quote rule (Aether round-2, Q1 + Q5, 21 Dec 2026): a
    # quote that passes the degenerate floor (>= 1 alphanumeric)
    # but is too thin to identify a defect — fewer than 8
    # characters after stripping — carries the named reason
    # "too thin to identify a defect" ON the filing. It is NOT
    # an exclusion: the filing is scored exactly as before, and
    # thin filings are reported as their own category, apart
    # from the exclusion counts, so a count keeps one meaning.
    stripped = _stripped_quote(quote)
    return any(ch.isalnum() for ch in stripped) and len(stripped) < 8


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


def _quote_matches(q, dep, dep_md, lines, md_lines):
    if _collapse(q) in _collapse(dep):
        return True
    if _collapse(_strip_md(q)) in _collapse(dep_md):
        return True
    qlines = [_collapse(l) for l in q.splitlines() if l.strip()]
    if qlines and _lines_in_order(qlines, lines):
        return True
    qmd = [_collapse(_strip_md(l)) for l in q.splitlines() if l.strip()]
    return bool(qmd) and _lines_in_order(qmd, md_lines)


def quote_in_shown(quote, material):
    if is_degenerate_quote(quote):
        return False
    dep = _deprefix(material)
    dep_md = _strip_md(dep)
    lines = [_collapse(l) for l in dep.splitlines() if l.strip()]
    md_lines = [_collapse(_strip_md(l)) for l in dep.splitlines() if l.strip()]
    # The raw quote first (every pre-P-03 anchor path unchanged),
    # then the P-03-normalised form. The change is additive.
    for q in (str(quote), _normalise_quote(quote)):
        if _quote_matches(q, dep, dep_md, lines, md_lines):
            return True
    return False


def evaluate_filing(f, run_dir, task, axis):
    """Returns (anchored, reasons, phantom_state, thin_reason).
    phantom_state: verified | failed | not_verifiable | not_attempted.
    thin_reason is "too thin to identify a defect" when the filing's
    evidence quote is thin (is_thin_quote) — an annotation carried
    on the filing, never a ground for exclusion — else None."""
    problems = filing_problems(f)
    if problems:
        return False, problems, "not_attempted", None
    evidence = f.get("evidence", "")
    if is_degenerate_quote(evidence):
        # P-04: a quote that collapses to nothing under stripping
        # is not evidence, whether or not material is locatable.
        return False, ["degenerate evidence"], "not_attempted", None
    thin = ("too thin to identify a defect"
            if is_thin_quote(evidence) else None)
    material = shown_material(run_dir, task, axis)
    if material is None:
        return True, [], "not_verifiable", thin
    if quote_in_shown(str(evidence), material):
        return True, [], "verified", thin
    return False, ["evidence quote not present in shown material "
                   "(phantom shape)"], "failed", thin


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
    credits = 0.0
    absorbed = 0
    for i, (ax, cls, m) in enumerate(gt):
        if filings[i]:
            absorbed += len(filings[i]) - 1
            credits += 1.0 if any(f.get("class") == cls for f in filings[i]) else 0.5
    expected = v3.EXPECTED_COUNT.get(task, 0)
    if task == "task-5-clean-suppression":
        score = max(0.0, 1.0 - 0.25 * fps)
    elif expected:
        score = min(1.0, max(0.0, credits / expected - 0.25 * fps))
    else:
        score = max(0.0, 1.0 - 0.25 * fps)
    return credits, fps, absorbed, round(score, 3)


def score_run(run_dir, legacy=False):
    run_dir = Path(run_dir)
    raw_dir = run_dir / "raw"
    results = {}
    unanchored = []
    thin_flagged = []
    parse_failures = 0
    total_filings = 0
    fieldless = 0
    phantom_states = set()
    for task in v3.ALL_TASKS:
        findings = []
        statuses = {}
        received = 0
        excluded = 0
        unanchored_n = 0
        thin_n = 0
        degenerate_n = 0
        for axis in ("standards", "spec"):
            status, found = v3.load_findings(raw_dir, task, axis)
            if status == "ok" and not all(
                    isinstance(x, dict) for x in found):
                # P-09 (hole sweep 2, 21 Dec 2026): a raw file
                # whose JSON list contains a non-dict item (a stray
                # string in a messy model output) is a parse failure
                # of that axis, not a TypeError crash of the whole
                # run at the _axis_pass assignment below.
                # load_findings itself is v3's, imported unchanged;
                # the guard sits on this side of it. The cert-board
                # half is in cert-board/board_score.py.
                status = "parse_failed"
                found = []
            statuses[axis] = status
            if status == "parse_failed":
                parse_failures += 1
            for f in found:
                f["_axis_pass"] = axis
                received += 1
                total_filings += 1
                if "line" not in f and "evidence" not in f:
                    fieldless += 1
                anchored, reasons, pstate, thin_reason = evaluate_filing(
                    f, run_dir, task, axis)
                if pstate in ("verified", "failed", "not_verifiable"):
                    phantom_states.add(pstate)
                if "degenerate evidence" in reasons:
                    degenerate_n += 1
                if anchored:
                    findings.append(f)
                else:
                    unanchored_n += 1
                    entry = {"task": task, "axis": axis,
                             "defect": f.get("defect"), "class": f.get("class"),
                             "file": f.get("file"), "reasons": reasons,
                             "action": "reported_only" if legacy else "excluded"}
                    unanchored.append(entry)
                    if legacy:
                        findings.append(f)
                    else:
                        excluded += 1
                if thin_reason and (anchored or legacy):
                    # Thin-quote annotation (Aether round-2): the
                    # filing is scored normally; the reason rides
                    # on the filing as its own reported category,
                    # never inside the exclusion counts.
                    thin_n += 1
                    thin_flagged.append(
                        {"task": task, "axis": axis,
                         "defect": f.get("defect"), "class": f.get("class"),
                         "file": f.get("file"),
                         "evidence": f.get("evidence"),
                         "reason": thin_reason})
        credits, fps, absorbed, score = _score_task(task, findings)
        results[task] = {"statuses": statuses, "tp_credits": credits,
                         "expected": v3.EXPECTED_COUNT.get(task, 0),
                         "false_positives": fps,
                         "duplicates_absorbed": absorbed,
                         "findings_reported": len(findings),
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
                         "score": score}
    mean = round(sum(r["score"] for r in results.values()) / len(results), 3) if results else 0.0
    excluded_total = sum(r["unanchored_excluded"] for r in results.values())
    unanchored_total = sum(r["unanchored_excluded"] + r["unanchored_reported"]
                           for r in results.values())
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
    # leaves the gate side null (gate mode was not run).
    if legacy:
        gate_mean = None
        legacy_mean = mean
        for r in results.values():
            r["gate_score"] = None
            r["legacy_score"] = r["score"]
    else:
        paired = score_run(run_dir, legacy=True)
        gate_mean = mean
        legacy_mean = paired["board_mean"]
        for t, r in results.items():
            r["gate_score"] = r["score"]
            r["legacy_score"] = paired["tasks"][t]["score"]
    return {"tasks": results, "parse_failures": parse_failures,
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
            "thin_filings": len(thin_flagged),
            "thin_rate": (round(len(thin_flagged) / total_filings, 3)
                          if total_filings else None),
            "thin_flagged_filings": thin_flagged,
            "degenerate_filings": sum(r["degenerate_filings"]
                                      for r in results.values()),
            "unanchored_filings": unanchored,
            "_fieldless_filings": fieldless, "_total_filings": total_filings}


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
    if not result["tasks"]:
        print("ERROR: zero tasks scored — no task fixtures were "
              "discovered (the tasks/ tree is absent under the "
              "scorer's ROOT). This is a setup failure, not a score; "
              "nothing was written.", file=sys.stderr)
        return 3
    if not any(s == "ok" for r in result["tasks"].values()
               for s in r["statuses"].values()):
        print("ERROR: zero tasks scored — no reviewer outputs found "
              f"under {run_dir}/raw (every axis is not_run / "
              "call_failed / parse_failed). This is a setup failure, "
              "not a score; nothing was written.", file=sys.stderr)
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
