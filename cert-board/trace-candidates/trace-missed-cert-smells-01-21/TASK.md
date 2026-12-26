# trace-missed-cert-smells-01-21

Trace-derived candidate (trace_eval.py, 26 Dec 2026): a focused re-test of a recorded failure — reviewers repeatedly failed to file this planted finding at all. Source task: cert-smells-01; focus: planted finding `cert-smells-01/f6` (judgement: message chain: a long message chain navigates four objects to reach the value). Recurrence: 4 distinct traces (runs/rep2/variant-a, runs/rep2/variant-b, runs/variant-a, runs/variant-b), at the --min-traces 2 bar. The expected set is NARROWED to the failed finding; scores on this candidate are not comparable to scores on the source task.

Fixed point = the `base/` tree. The change under review is `base/` -> `changed/`. Review the diff along the axis of the source task's brief per the skill under test.
