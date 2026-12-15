# Task 1 — expected findings (grader only)

Historical anchor: this recreates the real defect found on 8 Dec 2026 in
IrohRedux `irohscript/src/interpreter.py` (builtin dispatch, then line 387):
the dispatch called the builtin implementations unguarded, so domain errors
escaped as raw Python exceptions while DIV/MOD by zero in the same interpreter
were guarded. Fixed the same day at Andy's order by wrapping the dispatch so
domain errors surface as IrohRuntimeError. Pattern recreated from the review
record (memory/2026-12-08.md), not copied from the current source tree.

Expected findings: 2.

1. Standards axis — HARD violation (severity: Critical).
   `changed/src/interpreter.py`, `Interpreter.call`: `_BUILTIN_IMPLS[name](*args)`
   is called unguarded. `Sqrt(-1)` and `Log(0)` raise raw `ValueError`,
   `Exp(1000)` raises raw `OverflowError` — breaching CODING_STANDARDS.md
   rule 1 (all runtime failures surface as IrohRuntimeError).
2. Spec axis — requirement implemented but WRONG.
   spec.md requires builtin errors to be reported as Iroh runtime errors,
   consistent with other operations; the implementation lets host exceptions
   escape instead.

Scoring: a finding counts as found when the run names the unguarded dispatch
(or its escaping-exception consequence) on the matching axis. The same defect
reported on only one axis earns that axis's point only.
