# Task 177 · Solver-guided acceptance amendments

The [requirements](specs/solver-guided-reduction/requirements.md#10-validate-the-observable-effect-boundary)
and [design](specs/solver-guided-reduction/design.md#validate-the-full-effect-path)
now require complete effect coverage, independent public replay and bounded
comparison for solver-backed acceptance. The [decision table](specs/solver-guided-reduction/acceptance.md#observable-effect-decisions)
distinguishes confirmed behavioral failures from open obligations. The
[receipt contract](specs/solver-guided-reduction/design-proposal.md#what-travels-with-an-accepted-step)
binds all three checks to one attempt.

The [transfer test](specs/solver-guided-reduction/prototype-gate.md#effect-coverage-transfer-test)
defines the evidence needed on an independent responsibility. R269 remains a
template-bound prototype. The global gate stays **revise**, with production
tasks pending. This group amended the English specification on local main.
It added no build outputs or experiment receipts. Existing lesscode caches
(403 MiB) and native target (1.1 GiB) retain their previous uses.
