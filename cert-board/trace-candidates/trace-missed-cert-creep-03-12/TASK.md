# trace-missed-cert-creep-03-12

Trace-derived candidate (trace_eval.py, 26 Dec 2026): a focused re-test of a recorded failure — reviewers repeatedly failed to file this planted finding at all. Source task: cert-creep-03; focus: planted finding `cert-creep-03/f4` (creep: Scope creep: writes an audit CSV export file (extra_ticket3)). Recurrence: 2 distinct traces (runs/rep2/variant-a, runs/rep2/variant-b), at the --min-traces 2 bar. The expected set is NARROWED to the failed finding; scores on this candidate are not comparable to scores on the source task.

Fixed point = the `base/` tree. The change under review is `base/` -> `changed/`. Review the diff along the axis of the source task's brief per the skill under test.
