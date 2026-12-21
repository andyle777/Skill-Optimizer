#!/usr/bin/env python3
"""Evidence-anchor check for reviewer pass outputs (D-01, audit fix 1).

Companion to the EVIDENCE RULE added to the brief templates in
groq-run/run_groq.py (15 Dec 2026): every filing must carry its
evidence — file, line, and the exact code quoted verbatim. This
script audits saved raw outputs and reports every filing that lacks
a usable citation. It changes no scores.

A filing counts as ANCHORED only if all three hold:
- "file" names a file (non-empty);
- "line" is present and non-empty (a line number or range);
- "evidence" is a verbatim quote that is not a placeholder
  ("n/a", "-", ...). Presence is non-empty + not a
  placeholder — there is NO length test (round-4 ruling 1,
  21 Dec 2026; see the amendment notes below). The evidence
  placeholder set is narrower than the line set (final pass,
  P-14): "none", "null" and "todo" are ordinary verbatim code
  tokens and no longer presence-fail a quote.

Exit status: 0 if every filing in every given file is anchored,
1 otherwise — so the check can gate a run before scoring.

Standing limit: every saved output in this rig predates the evidence
fields, so the check flags ALL historical filings. That is the check
working, not failing — and it is why wiring this gate into canonical
scoring (score_v3.py) is a separate proposal (buffer item D-03) that
needs fresh runs under the amended briefs, not a silent landing here.

Round-4 amendment (21 Dec 2026, Andy's order, on Aether's round-4
ruling 1): until this edit, this module was imported UNCHANGED by
score_v4.py and cert-board/board_score.py — that seal is broken
here, at Andy's explicit order, on Aether's written ruling (she
declined to sign the no-touch fallback). Presence previously
also required the quote to be at least 8 characters, measured on
the raw evidence string. That length arm was wrong in both
directions: it excluded genuine short quotes ("any(", "qty" —
real evidence for call-shaped defects) as "no verbatim evidence
quote", while admitting escape-dressed one-letter quotes
("a\n\n\n\n", 9+ raw characters) that normalise to a single
character and anchor anywhere (buffer P-07). The length test is
removed: presence is non-empty and not a placeholder, where
"placeholder" keeps its existing definition — the stripped
quote, lowercased, is in PLACEHOLDERS (which includes the empty
string). "Not evidence at all" now lives entirely in
score_v4.is_degenerate_quote (no alphanumeric characters at
all after stripping — the round-5 floor, >= 1 to anchor), and
"too thin to identify a defect" is score_v4's reported,
never-excluded category. The other presence problems
("no file" / "no line") are unchanged.

Final-pass amendment (21 Dec 2026, Andy's order; buffer P-14,
P-15):
- P-14 — the placeholder test was the last presence arm still
  judging the quote's WORDS instead of its existence, and it
  collided with genuine code: a filing whose whole evidence
  was "None" (Python), "null" (JSON/JS) or "TODO" (a comment
  marker — itself defect-shaped evidence) presence-failed as
  "no verbatim evidence quote" even when the token sat
  verbatim in the shown material. Those three leave the
  EVIDENCE placeholder set (EVIDENCE_PLACEHOLDERS below); the
  phantom check arbitrates them — present in the material,
  they anchor; absent, they are phantom. The LINE test keeps
  the full set (a line field reading "none" still means no
  line). The remaining evidence placeholders ("", "n/a",
  "na", "-", "?") are reviewer shorthand that identifies
  nothing. Same amendment: an evidence value that is not a
  string at all (a JSON null, a number, a list) is not a
  verbatim quote — before this, str() coercion let a JSON
  null ride through as the string "None" and collide with
  the placeholder set from the other side. A MISSING evidence
  key still defaults to "" and fails as before. No recorded
  filing carries placeholder-shaped or non-string evidence,
  so no recorded figure moves.
- P-15 — filing_problems now answers a non-dict filing with
  ["malformed filing (not an object)"] instead of dying with
  AttributeError. Both scorers pre-filter non-dicts (ruling
  3), but this module's own CLI iterated raw lists straight
  into filing_problems — the P-09 crash, surviving in the
  third consumer.

Sweep-4 amendment (21 Dec 2026, Andy's order; buffer P-21):
- P-21 — the CLI's file-level reads were still unguarded
  after P-15: a missing file (FileNotFoundError), invalid
  JSON, an empty file or a BOM (JSONDecodeError), and a
  valid-JSON non-list (the assert) all ended the run in a
  traceback. main() now reports each such file as an ERROR
  on stderr, counts it, continues with the remaining files,
  and exits 1. The per-filing verdicts are unchanged.

Usage: python3 check_evidence.py <raw.txt> [raw2.txt ...]
"""
import json
import sys
from pathlib import Path

PLACEHOLDERS = {"", "n/a", "na", "none", "-", "null", "todo", "?"}
# P-14 (final pass, 21 Dec 2026): the EVIDENCE placeholder set
# drops the entries that are ordinary verbatim code tokens —
# "none" (Python None), "null" (JSON/JS null), "todo" (TODO
# markers). The line test below keeps the full PLACEHOLDERS:
# a line field reading "none" is a reviewer saying "no line",
# while an evidence field quoting None is a reviewer quoting
# code, and the phantom check decides which it was.
EVIDENCE_PLACEHOLDERS = PLACEHOLDERS - {"none", "null", "todo"}


def filing_problems(f):
    problems = []
    if not isinstance(f, dict):
        # P-15 (final pass, 21 Dec 2026): a non-dict item in a
        # raw list is a malformed filing, not a crash — the
        # scorers count this shape as malformed_items (ruling
        # 3); this module's CLI reports it as unanchored.
        return ["malformed filing (not an object)"]
    if not str(f.get("file", "")).strip():
        problems.append("no file")
    line = f.get("line")
    if line is None or str(line).strip().lower() in PLACEHOLDERS:
        problems.append("no line")
    ev_raw = f.get("evidence", "")
    # Round-4 ruling 1 (21 Dec 2026): NO length test. Presence is
    # non-empty + not a placeholder; the old ">= 8 raw
    # characters" arm is removed — see the amendment note in the
    # module docstring. Final pass (P-14): the test set is
    # EVIDENCE_PLACEHOLDERS, and a non-string evidence value is
    # not a verbatim quote at all.
    if not isinstance(ev_raw, str) \
            or ev_raw.strip().lower() in EVIDENCE_PLACEHOLDERS:
        problems.append("no verbatim evidence quote")
    return problems


def main():
    files = sys.argv[1:]
    if not files:
        print("usage: check_evidence.py <raw.txt> [...]", file=sys.stderr)
        return 2
    total = bad = bad_files = 0
    for p in files:
        try:
            data = json.loads(Path(p).read_text())
            assert isinstance(data, list), p
        except (OSError, UnicodeDecodeError, json.JSONDecodeError,
                AssertionError) as e:
            # P-21 (hole sweep 4, 21 Dec 2026): a file that is
            # missing, unreadable, invalid JSON (including a
            # BOM or an empty file), or valid JSON that is not
            # a filings list previously killed the CLI with a
            # traceback — the P-15 crash species at file level.
            # A checker reports; it does not die. The file is
            # an error, the run continues with the next file,
            # and the exit status is non-zero.
            bad_files += 1
            print(f"{Path(p).name}: ERROR — not a readable "
                  f"filings list ({type(e).__name__}: {e})",
                  file=sys.stderr)
            continue
        for f in data:
            total += 1
            problems = filing_problems(f)
            if problems:
                bad += 1
                defect = f.get('defect', '?') if isinstance(f, dict) \
                    else '<malformed>'
                print(f"{Path(p).name}: UNANCHORED "
                      f"{defect!r} — {', '.join(problems)}")
    print(f"checked {total} filings: {total - bad} anchored, {bad} unanchored")
    if bad_files:
        print(f"{bad_files} file(s) unreadable or not filings lists",
              file=sys.stderr)
    return 1 if (bad or bad_files) else 0


if __name__ == "__main__":
    sys.exit(main())
