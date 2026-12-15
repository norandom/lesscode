# R279 · A named function reproduced the plan and the missed fault

**Remove the handwritten run configuration for this specimen.** A
[Rust prototype](sg46/discover.rs) took a clean root and a function
name. The ordinary planner reproduced all seven rows, including the
one unnoticed fault in with_repairs. The existing external criterion
found the bug and the existing regression caught it. The repair passed.
The [gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#ordinary-reply-edit--2026-12-15)
stays at **revise**. Scheduling that criterion still depends on a person.

Written 2026-12-15 at 08:11 CET. Execution 08:06:42–08:10:22 CET on
03ce048. Completed exploratory SG46 after [R278](03-isolated-calendar.md),
for [§1](../../../.kiro/specs/solver-guided-reduction/requirements.md#1-plan-the-check-automatically)
and §5. [Protocol](sg46/protocol.md) frozen before the build. One
additional [clean continuation](sg46/continuation.md) was specified
after the checks and before record. All controls were known.

## Hypothesis and falsification

A unique function in a conventional single-package Cargo repository
should suffice to recover the source set, function filter, integration
test and existing runner defaults. A wrong scope, silent guess, missed
regression, wrong refusal stage or rejected repair would invalidate the
corresponding claim. Budget was 20 minutes, one harness repair, one
worker and the original SG38 limits. The lifecycle extension allowed
30 seconds per call.

## Frozen inputs and method

[Run](sg46/run.sh) from the root using the SG44 trial before cleanup.
The original [SG38 specimen](../2026-12-14/sg38/setup.sh) isolates
lesscode-model from e9ae411 with a supplied observer, pinned libraries,
tests and the original branch history. See the [original campaign](../2026-12-14/sg38/campaign.py)
for the handwritten declaration. No changes were made to product
sources. The Linux container used locked offline Cargo, nextest,
the pinned core and Z3, and the original Python lowering and criterion.
The pinned source did not use unrelated working changes.

From main at 5447a31 the prototype reads tracked paths and Cargo targets,
then measures all five source files together. The separate six-file
graph includes the integration test. Both observe and the test runner
call with_repairs, which calls repair_request. The guard determines
whether the next call receives a revised request. Requests, checked
replies, attempts and termination cross the observer boundary. The
test fails if an unrecognized stop changes the next request.

[Planning](sg46/plan.sh) used generated JSON. [Checking](sg46/check.py)
compared the scope, tests and run settings with the original declaration
before invoking step check. The declaration still selects the external
criterion. The historical regression and repair commits were replayed.
No new protection was generated. There was no live model endpoint.

## Evidence and results

[Receipts](sg46/receipts.tar.xz) SHA-256
`48a9a16985fa7f5fef949f04b174743d67d4923c377a7185c3e6fe0302a119c5`.
Extract and run `sha256sum -c SUMS` inside results. The two bundles
retain the historical edits and fresh evidence commit. Logs use UTC.
See the generated and reference configurations, plan-run.json, source
graphs, checks.log, verdicts, proof inputs, queries and actual records.

| Claim and revision | Observation | Result |
| --- | --- | --- |
| Discovery on 5447a31 | Matched configuration modulo file order. Followed a renamed test. Refused missing and ambiguous seeds, a dirty tree and two integration targets. | Passed on this layout |
| Ordinary plan | Same rows modulo order. The suite noticed 10 planted faults in with_repairs and missed one. | Passed |
| Unprotected fault db09747 | Suite and fault checks passed. SAT, 77 differences in 399 histories. Minimal input [6, 0] means an unrecognized stop followed by a complete reply. | Correctly refused by criterion |
| Protected fault f043691 | The pinned nextest failed, 12 others passed. The criterion did not run. | Correctly refused by tests |
| Protected repair 0b4af29 | Tests and fault checks passed. No differences across 399 histories, bounded UNSAT. | Accepted |
| Ordinary record and guard 0749062 | One line, identical repeat, accepted evidence commit. | Passed for existing native outputs |

Both executed comparisons had zero prediction errors on either side.
The plan and check used separate native receipts. There is no common
attempt ID. The [continuation](sg46/continue.sh) committed evidence,
verdict and ledger. The criterion command and exit status are recorded.
The plan, query, solver output and selection are absent from this commit.
This run cannot establish SG44 enforcement in the released commands.

Kiro flagged excessive complexity in the first scoring routine. The
archive preserves original-check.py and the initial diagnostic. The
scoring logic was extracted and replayed over the saved results. The
original run verified the actual exit statuses. No second application
run is claimed. The final SG46 changed check had no errors or warnings.

## Cost, limits and next decision

The source edit saved 6 of 2,001 tokens (0.30%) and 3 of 1,591 nodes
(0.19%). The six-file graph went from 22 to 23 calls with six edges
on both sides. No caller or helper moved. The test added 15 lines,
the existing step declaration 53. Discovery adds 126 Rust lines plus
separate experimental orchestration. Shell has no measurement pack.
This is verification evidence. It does not show useful net reduction.

The prototype assumes a conventional Cargo layout, one integration
target and an explicit name seed. It cannot resolve overloads or
unmeasured dependencies, classify effects or schedule SMT. It is
outside the installed CLI. Java, the five other targets, mixed execution,
search strategy and release platforms gained no coverage here.

The next decision is whether a committed baseline can identify the
required observation and schedule its comparison before inspecting
solver availability. Keep the same fault and repair. Test a missing
solver, a changed test or build input and an unsupported effect. An
unavailable solver must leave the required check visible and blocked.
