# trace-wrong-class-cert-smells-01-38

Trace-derived candidate (trace_eval.py, 26 Dec 2026): a focused re-test of a recorded failure — reviewers repeatedly filed this planted finding under the wrong class (identity matched, class wrong — the class-rule failure shape). Source task: cert-smells-01; focus: planted finding `cert-smells-01/f1` (judgement: duplicated code: the same validation block is duplicated in two functions). Recurrence: 2 distinct traces (runs/rep2/variant-b, runs/variant-b), at the --min-traces 2 bar. The expected set is NARROWED to the failed finding; scores on this candidate are not comparable to scores on the source task.

Fixed point = the `base/` tree. The change under review is `base/` -> `changed/`. Review the diff along the axis of the source task's brief per the skill under test.
