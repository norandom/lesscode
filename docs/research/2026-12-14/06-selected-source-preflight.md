# R247 · Check selected source bytes before planning

**The prototype refused a dirty selected helper before issuing a plan.
An unrelated tracked edit still allowed the same accounting plan and fault
results as the clean checkout.** All three controls passed.

Written and executed on 2026-12-14 UTC at repository revision 31edd0e.
The plan calls ran from 10:32:28 to 10:37:27 in the same container.
This is a research-only follow-up to R246.

## Hypothesis and method

[R246](05-dirty-planning-input.md) showed that a complete native plan
could classify committed source and measure a dirty helper. This trial
tests the selected-source portion of the [plan contract](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#what-the-plan-covers).
The control fails if a dirty selected helper produces a plan or mutation
work directory, or if changing an unrelated tracked file prevents an
otherwise identical plan.

The [research patch](sg16/source.patch) changes the disposable Rust
scheduler. After resolving HEAD once, it compares the working bytes of
each configured source file with that revision's Git blob. A mismatch
returns the file and base before classification, solver preflight and
mutation testing. The normal native plan entry point still performs the
classification and mutation run after this check.

The [replay](sg16/replay.sh) rebuilds the R245 private-layout prototype
in the pinned Linux x86-64 Docker environment. Its specimen comes from
revision 69d8764 and its engine patches, dependency locks and pinned
inputs follow the R245 recipe. The [three arms](sg16/compare.sh) use the
same private-layout commit, seven configured Rust files, mutation pack,
nextest command and 900-second plan budget per arm. Each uses a fresh
work path. The second arm adds the R246 comment to measure.rs. Before
the third, the harness restores that helper and edits a tracked text
file outside the selection. Git supplies the seven reference blob IDs
and the committed bytes used to compute reference SHA-256 digests.

## Results and replay evidence

| Working tree at specimen commit 912b03a | Exit | Observation |
| --- | ---: | --- |
| Clean | 0 | Complete plan, 10 faults detected and 17 surviving |
| Selected measure.rs changed | 3 | Diagnostic named the helper and base. No plan or mutation work directory appeared. |
| Only trial-note.txt changed | 0 | Complete plan with matching function rows, classification, individual mutation sites and outcomes |

The [archived receipts](sg16/receipts.tar.xz) include the seven Git-derived
source identities, per-arm diffs, exits and logs, both successful plans and
their mutation receipts. Both classifications matched all seven blob
entries from the same commit. All three source hashes reported by
each mutation run matched their committed contents. The native step
regression run passed 13/13. The [verifier](sg16/verify.py) passed on the
unpacked archive. From this report's directory, run
`python3 sg16/verify.py <extracted-directory>/comparison`.

## Scope and next gate

The trial covers source paths in the configured Rust accounting plan. Its
reference digest checks cover the seven classification paths and the three
sources reported by mutation testing. The checker reads the working tree
before the planner later reads it again. Concurrent changes during planning
therefore remain an open input-consistency question. This trial also leaves
test inputs, manifests, locks, build settings and observer identity outside
the byte comparison. Solver checking, record and guard were outside these
plan-only arms.

The next bounded trial should change a selected test input while keeping
the source bytes fixed, then check whether the resulting plan binds the
test bytes to the same base. Retain the unrelated-file control. Keep the
production prototype gate at **revise** pending wider input coverage and
the separately specified behavioral and adoption evidence.
