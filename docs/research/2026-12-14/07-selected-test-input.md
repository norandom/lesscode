# R248 · Does the plan bind the selected test to its Git base?

**The planner accepted an edited integration test.** Its mutation receipt
identified the working test bytes while the plan classified the committed
source. The seven selected source files matched the same Git base.

Task 157, planned on 2026-12-14 UTC at 6e0a5e3. This is a bounded
follow-up to [R247](06-selected-source-preflight.md) and the
[plan contract](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#what-the-plan-covers).

## Frozen comparison

Reuse the R247 patched research engine, pinned specimen, private layout,
seven selected Rust sources, test command and 900-second per-arm plan
budget. The three working trees share one commit. Run a clean control,
append one comment to the selected integration test model/tests/measure.rs,
then restore it and edit only trial-note.txt. Derive test-tree digests from
Git blobs and working bytes independently of the planner. Compare them to
the mutation receipt reached through each plan. Retain the native step
regressions and compare function rows, classification and mutation outcomes.

A complete plan with a test digest matching only the edited working tree
falsifies base binding. A refusal must identify the changed input to count
as enforcement. Failed controls or unexplained digests leave the result
inconclusive. Concurrent edits and other dependency classes are outside
this trial.

## Preparation evidence

The independent digest over the 16 committed test files at specimen revision
69d8764 matches the archived R247 clean receipt
(`8856298ca961a298e74bb866ce03261bd8dca52b1dcf7502cad5f86d15999c1f`).
The [replay](sg17/replay.sh) rebuilds the R247 engine, runs the native
step regressions and invokes the [three arms](sg17/compare.sh). The
[input inventory](sg17/identities.py) records committed blob IDs and
SHA-256 digests of committed and working bytes. For this frozen specimen,
the test digest covers 16 sorted paths and their content under
`model/tests/`. The nextest command selects the `measure` integration
target. The edited file belongs to that target.

## Results

The three plan calls ran on 2026-12-14 from 12:16:56 to 12:26:46 UTC
at private-layout specimen commit `737856e`. All three exited zero with
complete plans.

| Working tree | Test digest in mutation receipt (first 12 hex digits) | Matches Git base | Mutations detected / surviving |
| --- | --- | --- | --- |
| Clean | `8856298ca961` | Yes | 10 / 17 |
| Comment appended to selected test | `ae0684eacc6b` | No | 10 / 17 |
| Test restored, unrelated tracked file edited | `8856298ca961` | Yes | 10 / 17 |

All three receipts matched their respective working test trees. The plan
classifications and function rows agreed, as did the three measured source
digests and the individual mutation sites, operators, hashes and outcomes.
All 13 native step regressions passed. The [archive](sg17/receipts.tar.xz)
contains the inventories, diffs, plans, execution times and receipts. The
[audit](sg17/verify.py) passed against a fresh extraction. From this report’s
directory, run `python3 sg17/verify.py <extracted-directory>/comparison`.

## Interpretation and next gate

A selected test can change before planning and still produce a complete
plan labeled with the original base. The receipt contains enough evidence
to detect this particular mismatch when checked against the Git tree.
The comment leaves the test behavior intact, isolating byte identity as
the variable. This experiment assesses plan inputs only.

Keep the prototype gate at **revise**. The next bounded trial should check
the selected test inventory against the resolved Git base before mutation
work. Exercise an edit, an addition and a deletion under the test prefix
alongside the clean and unrelated controls. Concurrent changes during
planning and other inputs such as manifests and locks remain open.
