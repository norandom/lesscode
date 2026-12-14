# Bounded research loop for solver-guided reduction

Use [the gate](prototype-gate.md#effect-coverage-transfer-test) and
[§§5, 6, 8 and 10](requirements.md) for Task 180 and follow-ups.
The loop is a research protocol. It grants no phase approvals.

1. Freeze one unresolved claim, real pair, cost boundary, independent
   oracle, controls and time limit before each run. Keep counterexamples.
2. Run the existing tests and fault checks when checking the edit. Validate
   effects on each side before solving. Replay both programs and preserve
   confirmed differences even if coverage fails. A withheld or inconclusive
   query leaves the obligation open.
3. Challenge the lifecycle separately. Require one clean append, unchanged
   repeat, committed guard acceptance and every applicable refusal without
   a write. Starting a retry invalidates any earlier success.
4. Save the outcome, failures, costs and next decision in the dated index,
   gate and handover. Commit each completed task separately.

| Condition, in priority order | Action |
| --- | --- |
| Missing prerequisite prevents execution | Record not-run for that check. Resolve the prerequisite within budget or stop. |
| False acceptance or confirmed disagreement | Stop expansion. Preserve the smallest reproducer. Revise only with a changed, falsifiable hypothesis on the same boundary. |
| Incomplete evidence or rejected clean control | Revise only if the missing observation can be tested within budget. |
| Repeated unexplained failure, exhausted budget or no worthwhile next claim | End this batch and identify the remaining obligation or exhausted headroom. |
| SG40 passes all controls | Test Rust record and committed guard on the same evidence, including the failed retry. |
| Rust decisions match across the matrix | Review the remaining gap to ordinary native execution and the full transfer gate. Do not count repeat runs as new specimens. |
| All applicable prototype conditions met | Record proceed for the demonstrated scope and seek required human review before production task generation or execution. |

This batch permits two experiments, each at most two hours and two harness
repairs. Reassess at the second result. Keep the approved design, prototype
status, production task approval and release decision separate. A local
Linux result cannot establish an installed cross-platform workflow.

## Second batch review · 2026-12-14

[R274](../../../docs/research/2026-12-14/33-invoker-publication.md)
tested interrupted and superseded attempts on the original pair.
[R275](../../../docs/research/2026-12-14/34-java-invoker-transfer.md)
then exercised the same binary on the existing Java target. Both
iterations met their narrow conditions. Keep [the gate](prototype-gate.md#java-publication-result--2026-12-14)
at revise.

For each shared mechanism, track the implementation language and the
target language separately. Freeze one known regression on the original
target. When it passes, exercise a second target with its own concrete
oracle before claiming transfer. When it fails, retain the failed case
and repair on that boundary first. Use the [target inventory](targets.md)
to choose the next unresolved behavior. Never infer support for a third
language, mixed execution or an installed workflow from those two results.
