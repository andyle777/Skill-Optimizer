#!/usr/bin/env python3
"""Majority-vote aggregation for repeated reviewer passes.

Implements D-01 / fix-method-audit fix 2 (framework Principle 5:
aggregate before you trust a label). Takes N raw outputs of the SAME
pass (same task, same axis) — e.g. the diversified repeats of one
Groq-routed pass — groups every filing by defect identity, keeps the
identities a strict majority of reps filed, and routes the rest to an
abstain list for a full-model look instead of letting them score as
noise. It makes no API calls; it aggregates saved outputs only.

Identity resolution (in order):
1. Ground-truth match: a filing matching one of score_v3's GT matchers
   for this task+axis takes that GT entry as its identity (the same
   matchers the scorer uses, so vote identities and scorer identities
   cannot drift apart).
2. Free identity: filings matching no GT entry group by normalised
   defect name. A filing whose name is a smell-baseline entry is
   NAME-LOCKED (the taxonomy is closed — audit fix 2): it never merges
   with a different name. Remaining filings merge when they share a
   file basename AND either a distinctive identifier token (snake_case
   / CamelCase, e.g. "handle_report") in defect+detail, or a
   defect+detail token Jaccard >= 0.4. The merge is a documented
   heuristic: it exists because the recorded FP class it must catch
   (task-5 "missing import") was filed under three different defect
   names across reps — while the first backtest showed the unguarded
   merge gluing distinct smells that merely cite the same code
   together, which is what the name-lock prevents.

Class of a kept identity: the modal class across its filings; ties
break to the earliest rep's class. A rep filing one identity twice
counts once toward the vote (the extra is a within-rep duplicate).

Known limit, by design and by the audit's own caveat: voting cuts
random error only. A systematic FP filed by a majority of reps is
KEPT — that is what the abstain list and Principle 4's evidence
anchoring are for. The backtest in d01-implementation.md shows both
halves of that sentence on real data.

P-23 amendment (22 Dec 2026, Andy's order; scan rows 14/15):
main()'s raw-file reads were the last unguarded intake in the
bundle — a missing file, a directory named *.txt, a FIFO,
invalid UTF-8, malformed JSON, or a valid-JSON non-list each
ended the CLI in a traceback (or, on the FIFO, a hang). The
loader now follows the P-21 shape (check_evidence.py): a
non-regular file is refused before it is read, and every
file-level failure is a clean ERROR line on stderr with exit
1. Voting needs every rep, so a bad file aborts the run
instead of being skipped. Valid inputs are untouched.

Usage:
  python3 vote.py --task <task> --axis <standards|spec> <raw1> [raw2 ...]
                  [--out <path>]
Prints a JSON summary: per-rep axis scores (TP credits / FPs, scored
with score_v3's matchers), the kept set with vote counts, the abstain
list, and the aggregated pass's axis score.

Distribution reporting (29 Dec 2026, Google-150 programme B1;
GOOGLE-BENCHMARK-RATERS-TRADEOFF-2026 — "disagreement is data
about the item, not noise about the rater"; a majority-vote
label presents a divided judgment as a single truth): every
aggregated entry now also carries `vote_share` (votes / reps)
and `contested` — True when the reps disagreed about the
identity's presence (votes < reps) or about its class (two or
more distinct classes filed). main()'s summary lists the
contested identities under `contested_identities`. Reporting
only: the kept/abstain rule (strict majority), the class rule
(modal, ties to earliest rep) and every representative are
exactly as before, so no recorded figure can move — the v3
gate's Part C compares kept identities+votes, abstain counts
and the aggregated score, none of which this touches.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import score_v3  # noqa: E402  (canonical scorer; imported, never edited)


def norm_name(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def tokens_of(f):
    t = norm_name((f.get("defect") or "") + " " + (f.get("detail") or ""))
    return set(t.split())


def ident_tokens(f):
    raw = (f.get("defect") or "") + " " + (f.get("detail") or "")
    return {w for w in re.findall(r"[A-Za-z][A-Za-z0-9_]*", raw)
            if "_" in w or re.search(r"[a-z][A-Z]", w)}


BASELINE = (Path.home() / "workspace/custom-skills/code-review/"
            "references/smell-baseline.md")
TAXONOMY = set()
if BASELINE.exists():
    for m in re.finditer(r"^- \*\*(.+?)\*\*:", BASELINE.read_text(), re.M):
        TAXONOMY.add(re.sub(r"[^a-z0-9]+", " ", m.group(1).lower()).strip())


def gt_entries(task, axis):
    return [(i, cls) for i, (t, ax, cls, _m) in enumerate(score_v3.GT)
            if t == task and ax == axis]


def match_gt(f, task, axis):
    t = score_v3.text_of(f)
    for i, (tt, ax, _cls, m) in enumerate(score_v3.GT):
        if tt == task and ax == axis and m(t):
            return i
    return None


def score_axis(filings, task, axis):
    """Single-axis TP credits / FP count, score_v3's matching rules."""
    entries = gt_entries(task, axis)
    by_entry = defaultdict(list)
    fps = 0
    for f in filings:
        gi = match_gt(f, task, axis)
        if gi is None:
            fps += 1
        else:
            by_entry[gi].append(f)
    credits = 0.0
    for gi, fs in by_entry.items():
        gt_cls = score_v3.GT[gi][2]
        credits += 1.0 if any(f.get("class") == gt_cls for f in fs) else 0.5
    expected = len(entries)
    if expected:
        score = min(1.0, max(0.0, credits / expected - 0.25 * fps))
    else:
        score = max(0.0, 1.0 - 0.25 * fps)
    return {"tp_credits": credits, "expected": expected,
            "false_positives": fps, "score": round(score, 3)}


def aggregate(reps, task, axis):
    """reps: list of filing-lists, one per repeat run of the same pass."""
    n = len(reps)
    # identity -> {"reps": set, "filings": [(rep_idx, filing)], "kind": ...}
    groups = {}
    free = []  # (rep_idx, filing) with no GT identity
    for r, filings in enumerate(reps):
        for f in filings:
            gi = match_gt(f, task, axis)
            if gi is not None:
                g = groups.setdefault(("gt", gi), {"reps": set(), "filings": []})
                g["reps"].add(r)
                g["filings"].append((r, f))
            else:
                free.append((r, f))
    # Free filings: name-locked taxonomy filings group by name alone.
    # The rest merge by shared file basename + identifier token / token
    # overlap (union-find).
    unlocked = []
    for r, f in free:
        if norm_name(f.get("defect", "")) in TAXONOMY:
            g = groups.setdefault(("free", norm_name(f.get("defect", ""))),
                                  {"reps": set(), "filings": []})
            g["reps"].add(r)
            g["filings"].append((r, f))
        else:
            unlocked.append((r, f))
    free = unlocked
    parent = list(range(len(free)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for i in range(len(free)):
        for j in range(i + 1, len(free)):
            fi, fj = free[i][1], free[j][1]
            if Path(fi.get("file") or "").name != Path(fj.get("file") or "").name:
                continue
            if ident_tokens(fi) & ident_tokens(fj):
                union(i, j)
                continue
            ti, tj = tokens_of(fi), tokens_of(fj)
            if ti and tj and len(ti & tj) / len(ti | tj) >= 0.4:
                union(i, j)
    merged = defaultdict(list)
    for idx, item in enumerate(free):
        merged[find(idx)].append(item)
    for root, items in merged.items():
        names = Counter(norm_name(f.get("defect", "")) for _r, f in items)
        label = names.most_common(1)[0][0] or "unnamed"
        g = groups.setdefault(("free", label), {"reps": set(), "filings": []})
        for r, f in items:
            g["reps"].add(r)
            g["filings"].append((r, f))

    kept, abstain = [], []
    for (kind, key), g in sorted(groups.items(), key=lambda kv: str(kv[0])):
        votes = len(g["reps"])
        classes = Counter(f.get("class") for _r, f in g["filings"])
        modal_cls, _ = classes.most_common(1)[0]
        tied = [c for c, v in classes.items() if v == classes[modal_cls]]
        if len(tied) > 1:
            earliest = min(g["filings"], key=lambda rf: rf[0])[1]
            modal_cls = earliest.get("class")
        rep_filing = min(g["filings"], key=lambda rf: rf[0])[1]
        entry = {"identity": f"{kind}:{key}", "votes": votes, "of_reps": n,
                 "vote_share": round(votes / n, 3) if n else 0.0,
                 # Contested (29 Dec 2026, B1): the reps split on
                 # this item — on its presence (not every rep
                 # filed it) or on its class (two or more
                 # distinct classes). The majority verdict above
                 # stands; the split is reported, not erased.
                 "contested": votes < n or len(classes) > 1,
                 "class_votes": dict(classes),
                 # D-03 (15 Dec 2026): the representative also carries the
                 # rep filing's line/evidence citation — before this, the
                 # aggregate dropped both fields, so a voted run's filings
                 # reached scorer v4's evidence gate fieldless even though
                 # every underlying rep filing was anchored.
                 # Grim Jr fix (15 Dec 2026): only keys PRESENT in the rep
                 # filing are carried. Writing an absent field as None
                 # crashed score_v3.text_of (its .get defaults never fire
                 # on a present-but-None key) whenever a majority filing
                 # omitted a field — e.g. detail — and would have hidden
                 # the absence from the evidence gate besides. Absent
                 # stays absent; the gate judges it as unanchored.
                 "representative": {k: rep_filing[k] for k in
                                    ("defect", "axis", "class", "file",
                                     "line", "evidence", "detail")
                                    if k in rep_filing}}
        entry["representative"]["class"] = modal_cls
        (kept if votes > n / 2 else abstain).append(entry)
    return kept, abstain


def main():
    args = sys.argv[1:]
    # Missing required flags are a clean usage ERROR on stderr
    # and exit 2, never a traceback — the same P-23 contract the
    # file-level guards below honour (bare invocation previously
    # raised an uncaught ValueError from args.index).
    if ("--task" not in args or "--axis" not in args
            or args.index("--task") + 1 >= len(args)
            or args.index("--axis") + 1 >= len(args)):
        print("usage: vote.py --task <task> --axis <axis> "
              "[--out <file>] <filings.txt> [...]", file=sys.stderr)
        return 2
    task = args[args.index("--task") + 1]
    axis = args[args.index("--axis") + 1]
    out = None
    if "--out" in args:
        out = Path(args[args.index("--out") + 1])
    files = [a for a in args if a.endswith(".txt")]
    reps = []
    for p in files:
        path = Path(p)
        # P-23 (22 Dec 2026): the P-21 guard, vote.py edition.
        # A non-regular file (missing, directory, FIFO) is
        # refused BEFORE any read — read_text() on a FIFO
        # blocks forever and on a directory raises. Every
        # file-level failure after that (unreadable, invalid
        # UTF-8, malformed JSON, valid JSON that is not a
        # filings list, a list holding non-object items) is
        # a clean ERROR on stderr and exit 1, never a
        # traceback. Voting aggregates every rep, so a bad
        # file aborts the run rather than being skipped.
        if not path.is_file():
            print(f"{path.name}: ERROR — not a readable filings "
                  f"list (not a regular file: {p})", file=sys.stderr)
            return 1
        try:
            data = json.loads(path.read_text())
            assert isinstance(data, list), p
            assert all(isinstance(f, dict) for f in data), p
        except (OSError, UnicodeDecodeError, json.JSONDecodeError,
                AssertionError) as e:
            print(f"{path.name}: ERROR — not a readable filings "
                  f"list ({type(e).__name__}: {e})", file=sys.stderr)
            return 1
        reps.append(data)
    per_rep = [score_axis(fs, task, axis) for fs in reps]
    kept, abstain = aggregate(reps, task, axis)
    agg_filings = [e["representative"] for e in kept]
    result = {
        "task": task, "axis": axis, "reps": len(reps),
        "per_rep": per_rep,
        "kept": kept, "abstain": abstain,
        # The divided items, named (29 Dec 2026, B1): a reader
        # of the summary can see which identities the reps
        # split on without diffing the kept/abstain lists.
        "contested_identities": sorted(
            e["identity"] for e in kept + abstain if e["contested"]),
        "aggregated": score_axis(agg_filings, task, axis),
    }
    print(json.dumps(result, indent=2))
    if out:
        out.write_text(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
