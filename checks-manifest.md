# Checks manifest — certification regression gates

Names only: the 101 rows of the v3 regression gate and the 24 rows
of Part F of the rescore-v4 gate, as run on the rig. The gates
themselves are rig-only and are not shipped in this repo (see
README, Honest limits); this manifest ships so an installer can
see exactly which checks the recorded gate figures rest on.
No corpus content, no fixtures — check names only.

## v3 regression gate — 101 checks (rig-only, recorded)

- Part A: groq-run:board
- Part A: groq-run:task-1-builtin-dispatch
- Part A: groq-run:task-2-baseline-smells
- Part A: groq-run:task-3-spec-missing-creep
- Part A: groq-run:task-4-spec-wrong
- Part A: groq-run:task-5-clean-suppression
- Part A: groq-run:task-6-tooling-skip
- Part A: hybrid-run:board
- Part A: hybrid-run:task-1-builtin-dispatch
- Part A: hybrid-run:task-2-baseline-smells
- Part A: hybrid-run:task-3-spec-missing-creep
- Part A: hybrid-run:task-4-spec-wrong
- Part A: hybrid-run:task-5-clean-suppression
- Part A: hybrid-run:task-6-tooling-skip
- Part A: offloaded-run:board
- Part A: offloaded-run:task-1-builtin-dispatch
- Part A: offloaded-run:task-2-baseline-smells
- Part A: offloaded-run:task-3-spec-missing-creep
- Part A: offloaded-run:task-4-spec-wrong
- Part A: offloaded-run:task-5-clean-suppression
- Part A: offloaded-run:task-6-tooling-skip
- Part A: rerun-own:board
- Part A: rerun-own:task-1-builtin-dispatch
- Part A: rerun-own:task-2-baseline-smells
- Part A: rerun-own:task-3-spec-missing-creep
- Part A: rerun-own:task-4-spec-wrong
- Part A: rerun-own:task-5-clean-suppression
- Part A: rerun-own:task-6-tooling-skip
- Part A: reforged-round-1:board
- Part A: reforged-round-1:task-1-builtin-dispatch
- Part A: reforged-round-1:task-2-baseline-smells
- Part A: reforged-round-1:task-3-spec-missing-creep
- Part A: reforged-round-1:task-4-spec-wrong
- Part A: reforged-round-1:task-5-clean-suppression
- Part A: reforged-round-1:task-6-tooling-skip
- Part A: reforged-round-2:board
- Part A: reforged-round-2:task-1-builtin-dispatch
- Part A: reforged-round-2:task-2-baseline-smells
- Part A: reforged-round-2:task-3-spec-missing-creep
- Part A: reforged-round-2:task-4-spec-wrong
- Part A: reforged-round-2:task-5-clean-suppression
- Part A: reforged-round-2:task-6-tooling-skip
- Part A: reforged-round-3:board
- Part A: reforged-round-3:task-1-builtin-dispatch
- Part A: reforged-round-3:task-2-baseline-smells
- Part A: reforged-round-3:task-3-spec-missing-creep
- Part A: reforged-round-3:task-4-spec-wrong
- Part A: reforged-round-3:task-5-clean-suppression
- Part A: reforged-round-3:task-6-tooling-skip
- Part B: groq-dropped-task3-standards-rep1
- Part B: groq-dropped-task3-standards-rep2
- Part B: groq-dropped-task5-spec-rep1
- Part B: groq-dropped-task5-spec-rep2
- Part B: groq-dropped-task5-spec-rep3
- Part B: groq-dropped-task5-spec-rep4
- Part B: groq-dropped-task5-spec-rep5
- Part B: groq-patched-task4-spec-rep1
- Part B: groq-patched-task4-spec-rep2
- Part B: groq-patched-task4-spec-rep3
- Part B: groq-patched-task4-spec-rep4
- Part B: groq-patched-task4-spec-rep5
- Part B: own-patched-task4-spec-rep1
- Part B: own-patched-task4-spec-rep2
- Part B: own-patched-task4-spec-rep3
- Part B: own-task3-standards-rep1
- Part B: own-task3-standards-rep2
- Part B: own-task3-standards-rep3
- Part B: own-task3-standards-rep4
- Part B: own-task3-standards-rep5
- Part B: own-task4-spec-rep1
- Part B: own-task4-spec-rep2
- Part B: own-task4-spec-rep3
- Part B: own-task4-spec-rep4
- Part B: own-task4-spec-rep5
- Part B: own-task5-spec-rep1
- Part B: own-task5-spec-rep2
- Part B: own-task5-spec-rep3
- Part B: own-task5-spec-rep4
- Part B: own-task5-spec-rep5
- Part C: t5-spec-groq:per-rep
- Part C: t5-spec-groq:kept
- Part C: t5-spec-groq:abstain
- Part C: t5-spec-groq:aggregated
- Part C: t3-standards-own:per-rep
- Part C: t3-standards-own:kept
- Part C: t3-standards-own:abstain
- Part C: t3-standards-own:aggregated
- Part C: t4-spec-own:per-rep
- Part C: t4-spec-own:kept
- Part C: t4-spec-own:abstain
- Part C: t4-spec-own:aggregated
- Part C: t4-spec-patched-groq:per-rep
- Part C: t4-spec-patched-groq:kept
- Part C: t4-spec-patched-groq:abstain
- Part C: t4-spec-patched-groq:aggregated
- Part C: t4-spec-patched-own:per-rep
- Part C: t4-spec-patched-own:kept
- Part C: t4-spec-patched-own:abstain
- Part C: t4-spec-patched-own:aggregated
- Part D: reforged-round-1:task-4-spec-wrong
- Part D: reforged-round-3:task-1-builtin-dispatch

## rescore-v4 gate, Part F — 24 checks (rig-only, recorded)

- Part F: neg-gate:totals
- Part F: neg-gate:task-1-builtin-dispatch
- Part F: neg-gate:task-2-baseline-smells
- Part F: neg-gate:task-3-spec-missing-creep
- Part F: neg-gate:task-4-spec-wrong
- Part F: neg-gate:task-5-clean-suppression
- Part F: neg-gate:task-6-tooling-skip
- Part F: neg-gate:task5-rate
- Part F: neg-legacy:totals
- Part F: neg-legacy:task-1-builtin-dispatch
- Part F: neg-legacy:task-2-baseline-smells
- Part F: neg-legacy:task-3-spec-missing-creep
- Part F: neg-legacy:task-4-spec-wrong
- Part F: neg-legacy:task-5-clean-suppression
- Part F: neg-legacy:task-6-tooling-skip
- Part F: neg-legacy:excludes-nothing
- Part F: r4rep1-gate:totals
- Part F: r4rep1-gate:task-1-builtin-dispatch
- Part F: r4rep1-gate:task-2-baseline-smells
- Part F: r4rep1-gate:task-3-spec-missing-creep
- Part F: r4rep1-gate:task-4-spec-wrong
- Part F: r4rep1-gate:task-5-clean-suppression
- Part F: r4rep1-gate:task-6-tooling-skip
- Part F: r4rep1-gate:zero-exclusions
