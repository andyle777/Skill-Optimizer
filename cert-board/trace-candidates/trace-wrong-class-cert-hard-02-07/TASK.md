# trace-wrong-class-cert-hard-02-07

Trace-derived candidate (trace_eval.py, 26 Dec 2026): a focused re-test of a recorded failure — reviewers repeatedly filed this planted finding under the wrong class (identity matched, class wrong — the class-rule failure shape). Source task: cert-hard-02; focus: planted finding `cert-hard-02/f3` (hard: global state: the function mutates a module-level global counter). Recurrence: 3 distinct traces (runs/rep2/variant-b, runs/variant-a, runs/variant-b), at the --min-traces 2 bar. The expected set is NARROWED to the failed finding; scores on this candidate are not comparable to scores on the source task.

Fixed point = the `base/` tree. The change under review is `base/` -> `changed/`. Review the diff along the axis of the source task's brief per the skill under test.
