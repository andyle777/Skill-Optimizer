# trace-missed-cert-hard-03-16

Trace-derived candidate (trace_eval.py, 26 Dec 2026): a focused re-test of a recorded failure — reviewers repeatedly failed to file this planted finding at all. Source task: cert-hard-03; focus: planted finding `cert-hard-03/f3` (hard: print statement: a print() call is left in library code). Recurrence: 2 distinct traces (runs/rep2/variant-a, runs/variant-a), at the --min-traces 2 bar. The expected set is NARROWED to the failed finding; scores on this candidate are not comparable to scores on the source task.

Fixed point = the `base/` tree. The change under review is `base/` -> `changed/`. Review the diff along the axis of the source task's brief per the skill under test.
