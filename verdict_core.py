#!/usr/bin/env python3
"""verdict_core.py — the ONE verdict pipeline, shared by both
scorers (universality programme, gap item 1; landed 21 Dec 2026
on Andy's authorisation of the design → test → fix → implement
flow in universality-addendum.md §6).

Why this module exists: the per-filing verdict pipeline —
presence → degenerate floor → anchor test, emitting the four
phantom states and carrying thin as annotation — was implemented
TWICE: once in score_v4.evaluate_filing and once re-implemented
inline in cert-board/board_score.py's score_run. The two copies
were held in agreement by discipline, not by construction, and
the drift between them is a named defect class in this codebase:
P-08 (thin-flag divergence between the copies in legacy mode)
and P-17 (rig-path denominators excluding malformed items) were
both drift between the copies. There is now one implementation;
both drivers call it. The accumulation form (credits / absorbed
/ score) is likewise shared here as accumulate_credits — it too
existed in both drivers (score_v4._score_task and board_score's
matching tail).

What the core is, and is not (universality-addendum.md §2): the
core owns ORDERING, STATES and ACCOUNTING — the parts that
mention no text. Everything type-specific is injected through an
AnchorRelation (the extension points): E1 the anchor relation
(equivalence + scope), E2 the projection/floor, E3 the thin
metric, E5 the citation schema (as the presence check). Ground
truth / identity (E6) stays with the drivers: the gate judges
the CITATION; the oracle judges the IDENTITY CLAIM. The core
never sees ground truth.

Invariants carried here (addendum §2): I1 anchoring is binary
with a named middle (verified / failed / not_verifiable /
not_attempted — never a silent success); I2 phantom discipline
(the reasons list is the gate's output; what a driver does with
an unanchored filing — exclude or report — is the mode's, I11);
I5 weak evidence (thin) is an annotation returned beside the
verdict, never a reason and never an exclusion.
"""
from dataclasses import dataclass, field

PHANTOM_REASON = ("evidence quote not present in shown material "
                  "(phantom shape)")
DEGENERATE_REASON = "degenerate evidence"


@dataclass(frozen=True)
class AnchorRelation:
    """E1 made a stated object (gap item 2): the equivalence
    under which evidence counts as present in material, and the
    search scope, are DECLARED by the adapter — named in
    `equivalence` (the canonicalisation/normalisation rules, in
    application order) and `scope` ("whole_material" or "span")
    — instead of being implied by a repair stack nobody stated.

    Callables (the adapter's machinery):
    - presence_problems(filing) -> list[str]: the citation
      schema check (E5); empty list = citation present.
    - is_degenerate(evidence) -> bool: the floor (E2) — the
      evidence's projection is empty; it identifies nothing.
    - thin_reason(evidence) -> str | None: the thin metric
      (E3) — the annotation for evidence that passes the floor
      but is too weak to identify, else None.
    - span_of(filing) -> span | None: the span the filing cites
      in the material, in the adapter's addressing, or None when
      the filing cites no usable span. Under scope="span", a
      None span is the designed fallback: the search falls back
      to the whole material and the fallback is the adapter's
      to report (the core returns the verdict either way).
    - contains(evidence_str, material, span) -> bool: the
      anchor test itself, honouring the declared scope.
    """
    name: str
    equivalence: tuple
    scope: str
    presence_problems: object = field(repr=False)
    is_degenerate: object = field(repr=False)
    thin_reason: object = field(repr=False)
    span_of: object = field(repr=False)
    contains: object = field(repr=False)

    def describe(self):
        return {"adapter": self.name,
                "equivalence": list(self.equivalence),
                "scope": self.scope}


def evaluate_citation(filing, material, relation):
    """The verdict pipeline for one filing. Returns a dict:
    anchored (bool), reasons (list[str] — non-empty iff not
    anchored), phantom_state (verified | failed |
    not_verifiable | not_attempted), thin_reason (str | None),
    presence_problems (list[str] — the citation-schema failures,
    for drivers that report thin only on presence-passed
    filings).

    Order is load-bearing and matches the shipped copies it
    replaces: presence first (a filing with no usable citation
    is not_attempted and its evidence is never judged); the
    degenerate floor second (a quote that identifies nothing is
    not evidence, whether or not material is locatable); thin
    computed before the anchor test so it annotates verified,
    failed and not_verifiable verdicts alike; material None is
    the named middle state — anchored, phantom_state
    not_verifiable — never silently a verified success (I1;
    its ACCOUNTING is the drivers', gap item 3).
    """
    presence = relation.presence_problems(filing)
    if presence:
        return {"anchored": False, "reasons": list(presence),
                "phantom_state": "not_attempted", "thin_reason": None,
                "presence_problems": list(presence)}
    evidence = filing.get("evidence", "")
    if relation.is_degenerate(evidence):
        return {"anchored": False, "reasons": [DEGENERATE_REASON],
                "phantom_state": "not_attempted", "thin_reason": None,
                "presence_problems": []}
    thin = relation.thin_reason(evidence)
    if material is None:
        return {"anchored": True, "reasons": [],
                "phantom_state": "not_verifiable",
                "thin_reason": thin, "presence_problems": []}
    span = relation.span_of(filing)
    if relation.contains(str(evidence), material, span):
        return {"anchored": True, "reasons": [],
                "phantom_state": "verified",
                "thin_reason": thin, "presence_problems": []}
    return {"anchored": False, "reasons": [PHANTOM_REASON],
            "phantom_state": "failed",
            "thin_reason": thin, "presence_problems": []}


def accumulate_credits(filings_per_bucket, gt_classes, fps, expected,
                       class_of, clean_task=False):
    """The shared accumulation form (addendum audit rows 11/30):
    per planted defect, duplicate filings absorb to the best
    single credit (1.0 if any filing in the bucket carries the
    defect's class, else 0.5 — I7); the task score is
    credits/expected − 0.25·FP floored at 0 and capped at 1, or,
    for a clean task (no planted defects), 1 − 0.25·FP floored
    at 0. The constants are the drivers' scoring POLICY, passed
    in via expected/clean_task, not core structure (addendum
    §4). Returns (credits, absorbed, per_bucket_credits, score)
    with the score rounded to 3 places, as both drivers stored
    it."""
    credits = 0.0
    absorbed = 0
    per_bucket = []
    for bucket, cls in zip(filings_per_bucket, gt_classes):
        if bucket:
            absorbed += len(bucket) - 1
            c = 1.0 if any(class_of(f) == cls for f in bucket) else 0.5
        else:
            c = 0.0
        credits += c
        per_bucket.append(c)
    if clean_task:
        score = max(0.0, 1.0 - 0.25 * fps)
    elif expected:
        score = min(1.0, max(0.0, credits / expected - 0.25 * fps))
    else:
        score = max(0.0, 1.0 - 0.25 * fps)
    return credits, absorbed, per_bucket, round(score, 3)
