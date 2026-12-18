# R338 · Can the new reader preserve both earlier receipt formats?

H-ULS-256 · 2026-12-18 · Preregistered successor to
[R336](../05-receipt-compatibility.md) and [R337](../06-ordinary-invocations.md).
The [gate](../../../../.kiro/specs/unified-language-support/prototype-gate.md#invocation-compatibility)
covers C.3 and D.2, particularly 6.2 and 8.2–5.

## Prediction and method

Compare frozen R335 and R337 readers on 18 older publications from
R331–333 and R335. Require identical exit and text on 144 paired
comparisons. For each reader use a fresh clone, a different selected
attempt, the matching fixture, then stale input. Run guard and
record at every step with only Git on the command path.

For the four R337 publications include the same controls plus the
fault alone, selection alone and a modified counterexample with
correct selection. The old reader must refuse the unknown field.
Only the new reader with both correct records and unchanged inputs
may succeed. Verify one unchanged ledger entry after each command.
No copying state as an upgrade procedure. Keep all three missing
Java publications excluded for their recorded reasons.

## Limits and rejection

Use [the controller](matrix.py) twice from empty scratch in one
offline container at a time, two CPUs, 2 GiB and 512 MiB total
scratch. Expect 400 command outcomes per pass with 80 successes,
264 refusals and 56 parse errors. Compare both complete matrices.
Limit each pass to 420 commands and 120 seconds, five seconds per
command, one diagnosed controller correction across both passes.
Retain completed outcomes. Stop the affected claim on a false
acceptance, changed legacy outcome, changed ledger, missing input
or limit. No builds, target executions, dependencies or changes
to production. At most 140 lines of Python and shell.
