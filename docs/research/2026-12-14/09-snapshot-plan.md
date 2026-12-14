# R250 · Plan from the same Git tree that supplied the classification

**All six controls passed with Cargo’s default targets.** The planner
continued to use the classified commit after the working integration test
changed. The live test failed to compile and the snapshot reproduced the
clean classification and every mutation outcome.

Task 159 protocol, written 2026-12-14 UTC before execution at 91c89c8.
[R249](08-selected-test-preflight.md) established which changes the
preflight refuses at entry. The [plan contract](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#what-the-plan-covers)
also requires consistency while the plan runs.

## Frozen decision criteria

Run the frozen private-layout specimen with the R249 checks and one
additional research change. After classification, copy plain files from
that exact commit into a fresh trial directory. Use the copy for the
mutation driver and for the planner’s function rows. Keep the original
source directory for initial preflight. Use the same parsed configuration
for the driver and plan. Refuse an incomplete copy.

Run the clean and unrelated controls, the pre-existing edit, addition
and deletion controls, and a final control that changes the original
checkout just after the separate Git snapshot exists. In the last arm,
append a Rust compile-error marker to the original integration test.
Require that test to fail to build from the original directory with the
specific marker. Require the plan to complete from the snapshot with the
committed test digest, the clean classification, and all 27 site outcomes.
Compare the snapshot independently against Git. A divergent digest or
outcome, an unreproduced marker, or a changed result in the entry controls
fails the trial. Use 900 seconds per plan call and the prior nextest suite.
This tests the proposed repair in an isolated specimen. A result here
does not measure compression or qualify a production release.

## Results with Cargo defaults

The final launcher exited zero. The six plan calls ran on 2026-12-14 from
14:19:23 to 14:28:20 UTC at private-layout specimen commit `2602e00`.
Cargo selected `/trial/engine/native/target` for the engine. All 13 native
step regressions passed.

| State of the original checkout | Plan exit | Observed result |
| --- | ---: | --- |
| Clean | 0 | Committed test digest, 10 mutations detected and 17 surviving |
| Selected test edited before planning | 3 | Named the test and base before creating mutation work |
| Selected test added before planning | 3 | Named the untracked test and base before creating mutation work |
| Selected test deleted before planning | 3 | Named the missing test and base before creating mutation work |
| Unrelated tracked file edited | 0 | Matched the clean plan and individual mutation outcomes |
| Selected test changed after capture | 0 | Matched the clean result while the live test failed to compile (exit 101) |

The independent inventory matched all 331 paths and blob IDs for each
of the three successful snapshots. Their test digests matched the 16
committed test inputs. The verifier passed on a fresh extraction of the
[final receipts](sg19/receipts.tar.xz). From this report’s directory run
`python3 sg19/verify.py <extracted-directory>/comparison`.

## What the preceding trials establish

- [R245](04-accounting-recognition.md) recognized the original, renamed
  and private accounting layouts. It also exposed an omitted solver
  finding after a separate mutation refusal, which the prototype corrected.
- [R246](05-dirty-planning-input.md) showed that a complete plan could
  classify a committed helper and measure its edited working copy.
  [R247](06-selected-source-preflight.md) rejected that source edit before
  mutation work. [R248](07-selected-test-input.md) found the corresponding
  test-input gap and [R249](08-selected-test-preflight.md) closed it for
  edits already present when the planner starts.

On 2026-12-14 the clean receipts from R247, R248 and R249 were compared
directly. The function rows, seven classified blob IDs, three mutation
source digests, test-tree digest and 27 individual mutation site/operator/
hash/outcome tuples matched across all three. R248 accepted an edited
selected test. R249 refused a pre-existing edit, addition or deletion to
the selected tests. The clean controls detected 10 faults and left 17
surviving. These repeated controls establish comparability across the
prototype revisions for this specimen.

The accounting result remains the one measured in
[R243](02-private-accounting.md): two decision increments and 12 syntax
tokens saved across seven files, flat physical line count, and matching
observations on 1,365 bounded histories. Input-consistency experiments
add assurance for the research planner. They contribute no further
measured code reduction.

## Replay and evidence

The [snapshot patch](sg19/snapshot.patch) uses the base already recorded
by the scheduler. A separate [fixture patch](sg19/fixture.patch) applies
only to the isolated protected engine. The [replay](sg19/replay.sh)
includes the five R249 arms and the [late-change control](sg19/compare-snapshot.sh).
The [inventory check](sg19/capture.py) compares every captured file’s
Git blob ID with the specimen revision. The [verifier](sg19/verify.py)
also checks that the original test fails for the intended marker.

### Cargo layout amendment

The first run started with the preceding trial’s target directory setting.
During execution the owner requested Cargo’s normal target selection.
The replay now clears the inherited SG12 override for compilation and
obtains the engine binary location from `cargo metadata`. The disposable
Git specimen, snapshots and mutation copies still isolate the trial.
The six controls and acceptance criteria apply to both layouts.

The first layout ran the six plan calls from 14:09:24 to 14:17:36 UTC
on 2026-12-14 at specimen commit `b525afe`. All 13 native step regressions
passed. The working test failed its independent compile check (exit 101).
The three captured trees matched all 331 plain-file blobs at the base.
After the launcher wrote the receipts it exited with a trailing shell
error (`build.sh: No such file or directory`) while its on-disk script
was being revised. The verifier passed on a fresh extraction of the
[first-layout archive](sg19/initial-layout.tar.xz). The revised launcher
is evaluated separately.

## Scope of the decision

The trial covers the ordinary plan command on a Linux plain-file specimen,
with a fresh work directory for each call. The late change occurs at one
specified point and affects only the original integration test. The captured
tree and toolchain stay under the experiment’s control. Retry behavior with
an existing snapshot, changes to external build inputs and the later check,
record and guard commands require separate evidence. Production design and
task approval remain pending. The research patch is planning apparatus;
the seven-file accounting reduction is the product-level measurement.
