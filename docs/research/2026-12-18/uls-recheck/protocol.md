# R340 · Does publication still require active review?

H-ULS-258 · 2026-12-18 · Preregistered follow-up to
[R338](../07-invocation-compatibility.md) and [R339](../08-reviewed-revision.md)
under the [same scope](../../../../.kiro/specs/unified-language-support/remaining-work.md#review-authority).
The [gate](../../../../.kiro/specs/unified-language-support/prototype-gate.md#active-review)
covers C.3 and D.2, particularly 8.2–5.

## Prediction and method

Compare frozen R337 and R339 readers against the same 22 prior
publications and four new ones. Require equal decisions and text
on 200 prior comparisons, including the saved R338 results.
Preserve all controls on bare clones, wrong attempts, matching
records, stale input and, where applicable, absent and changed
counterexamples. Keep all four missing Java results excluded.
Run guard and record with only Git on the command path.

Expect the old reader to reject the new field. For the new reader
on the four reviewed publications hold Git and local state fixed.
After checking the matching fixture, return to that same revision,
first with the growth allowance reduced by one and the policy
digest recomputed, then with no review file. All 16 additional
commands must refuse publication and preserve the ledger. Test
fixtures never authorize transferring state between real checkouts.

## Bounds

Use two independently extracted passes. Per pass expect 512 main
outcomes and 16 policy outcomes with 96 successes, 376 refusals
and 56 parse errors in total. Limit to 540 commands, five seconds
each, 120 seconds for the main matrix and 30 seconds per policy.
One diagnosed controller correction across both passes. Preserve
completed results. Stop the affected claim on a false acceptance,
changed earlier decision, changed ledger or exhausted budget.
One offline container at a time, two CPUs, 2 GiB and at most
512 MiB combined scratch. At most 180 lines of Python and shell.
No builds, project execution, new dependency or production change.
