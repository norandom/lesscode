# R249 · Can planning reject changes to the selected test tree?

**The planner refused all three selected-test changes before mutation work.**
The clean and unrelated-file controls completed with matching test digests
and individual mutation outcomes. Task 158 follows [R248](07-selected-test-input.md)
and the [plan contract](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#what-the-plan-covers).
Protocol written on 2026-12-14 UTC at ab1d138 before execution.

## Frozen comparison

Reuse the R248 pinned Linux container, specimen, private layout, seven
source paths, nextest target and 900-second per-arm plan budget. Extend
only the research engine. Compare the inventory of selected plain files
at the resolved Git base with the working inventory used to build the
mutation receipt’s test digest. Compare path membership and content.

Run five controls from one specimen commit. The clean and unrelated-file
arms must produce complete plans with the same classification, test
digest and individual mutation outcomes. Append a comment to the tracked
measure test, add an untracked test, and delete the tracked measure test
in separate arms. Each must exit 3, name the changed path and base,
and leave no plan or mutation work directory. A missing diagnostic,
unexpected refusal, or issued plan for a changed test fails the trial.
Repeat the native step regression suite. Concurrent edits and inputs
outside the selected test scope remain open.

## Implementation and evidence

The [research patch](sg18/preflight.patch) uses the mutation driver’s file
inventory for the working copy. For the base it reads selected plain-file
blobs from the Git tree and hashes their contents. Both inventories are
keyed by relative path. The scheduler reports the first path whose
membership or digest differs. The [replay](sg18/replay.sh) rebuilds the
engine with the R247 source check and runs the native step tests. The
[five arms](sg18/compare.sh) each call the normal plan command with a
fresh work path. The [audit](sg18/verify.py) checks the exit codes,
diagnostics, work directory observations and successful plan receipts.

## Results

The five plan calls ran on 2026-12-14 from 13:10:30 to 13:16:14 UTC
at private-layout specimen commit `f537ae7`.

| Working tree | Exit | Observation |
| --- | ---: | --- |
| Clean | 0 | Complete plan, 10 mutations detected and 17 surviving |
| Comment appended to measure.rs integration test | 3 | Named the test path and base |
| Untracked preflight_added.rs under model/tests | 3 | Named the added path and base |
| Tracked measure.rs integration test deleted | 3 | Named the missing path and base |
| Test restored, unrelated trial-note.txt edited | 0 | Complete plan, same classification and all 27 mutation outcomes |

Each refusal left the plan output and the mutation work directory absent.
In the successful controls, all seven source blob IDs matched the base.
The mutation receipts matched the independent digest over 16 committed
test paths and bytes (`8856298ca961…`), also recorded in R248. The native
step regressions passed 13/13. The verifier passed on a fresh extraction
of the [archived receipts](sg18/receipts.tar.xz). From this report’s
directory run `python3 sg18/verify.py <extracted-directory>/comparison`.

## Limits and next trial

The controls use plain files on Linux and make each change before the
plan starts. The planner reads the working tree again after preflight.
The next bounded trial should change one selected test **after** preflight
and **before** the driver reads it, using a synchronization point to make
the order repeatable. Compare the completed receipt with the committed
test digest and include an unchanged control. Manifests, locks and the
observer remain outside this test-tree check. Keep the prototype gate at
**revise**.
