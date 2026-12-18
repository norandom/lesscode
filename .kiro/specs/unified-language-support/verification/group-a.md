# Group A · Reviewed scope verification

The [plan](../tasks.md) covers 13 criteria in A. The owner approved the
pinned MIT JavaScript grammar following the [six hosted jobs](../../../../docs/research/2026-12-18/81-hosted-locks.md)
on the isolated candidate. These results concern local production source
through 4f8f4934. Hosted qualification belongs to the tested revision.

## Combined checks

| Scope | Evidence | Limits |
| --- | --- | --- |
| 1.1 at 117a5d34 | [Budget receipt](1.1-budgets.json.xz), 274 focused tests, earlier missing and oversized input refusals, nested manifests, entry points, generated copies, test and source roles, ancestor conflict and unavailable checks | Inventory records candidates and boundaries under the chosen review root. |
| 1.2 at cf73c534 | [Budget receipt](1.2-budgets.json.xz), 320 focused tests plus launcher checks, JS and TS separation, dialect refusals, grammar and pack admission, three locks, [four unchanged packs](legacy-packs.sha256) | The independent grammar is structural. A successful parse cannot remove a module conflict. |
| 1.3 at 9f35eaba plus 2d235f89, acdc445b and 4f8f4934 | [Final receipt](1.3-budgets.json.xz), 327 focused tests, all five driver paths, same snapshot and exact source list on reviewed measurement and plan, explicit empty focus, stale test and site refusal, unexecuted changes | The name graph preserves competing declarations. A truncated search withholds its scope digest. A test lead is no execution claim. |

Inline review covered the ordinary commands in [the driver guide](../../../../docs/driver.md)
and the [public controls](../../../../native/tests/language_alignment.rs).
Use Rust 1.98.1, locked builds, cargo-nextest and separate doctests.
The focused run covered the library, budgets, language_alignment,
discovery, driver_admission, driver_parity, cli_deconvolute,
driver_run, driver_functions and driver_contract. All-target Clippy
passed with warnings denied. The native doctest target had no examples.
The final budget result covered 157 registered files, 150 within budget
and seven existing dispositions. None missing, unlisted or exceeded.
Check physical lines, logical units and longest function for every changed
production source separately. Across native sources and packs the change
from 12750743 added 1,578 lines and removed 74. These figures exclude
the workflow, research, tests, budgets and other release costs.

## Original projects and preserved behavior

[Selected results](originals.json) cover original more-itertools 10.5.0,
yocto-queue 1.1.1 and the UUID 11.0.5 build. Use the [pinned distributions](../../../../docs/research/2026-12-18/uls-inventory/dist/SHA256SUMS)
and the base arm in [the UUID archive](../../../../docs/research/2026-12-16/uls-d/results.tar.xz).
Run reviewed discovery on more_itertools/more.py with relative_seek and
index.js with enqueue. The original reports were byte-identical before
and after the wide-list correction. All five selected Python calls and
three enqueue calls are present. Python exceeds the 4,096 references
per file limit. The queue's root test stays separate from the product
and AVA remains unresolved in the uninstalled snapshot. The UUID
launcher retained a missing dependency under src and the resolved
dist/esm copy. Reviewed analysis of dist/esm/version.js produced three
mutants. Generated work does not imply any test ran.

[Legacy comparison](legacy-comparison.json) records command key, actual
status and equality of status, stdout and stderr with the archived
R320 first run. All 16 matched. [Python v1](python-v1.json.xz) stayed
byte-identical and retained its 100-file bound. R413 and R414 provide
separate worker evidence. [R415](../../../../docs/research/2026-12-18/84-production-readers.md)
distinguishes unchanged production rejection from prototype support.

## Corrections during review

The first container lacked a passwd entry for its user. Both SSH tests
passed with that entry restored. An inventory test exposed incorrect
TOML target extraction. The first discovery implementation exceeded
the function budget and now separates measurement. The first historical
comparison matched 13 of 16. Restoring legacy diagnostics corrected the
three non-Python discovery refusals.

Original projects exposed the root test and late-call issues. The index
now retains later calls before speculative identifier reads without
raising the cap. A single 4,100-element expression timed out at 300
seconds while the same count in smaller lists passed. The driver
previously collected every named sibling for every node. Stopping at
the second named child preserved the predicate and the original single
expression passed in 4.177 seconds. No timeout or budget was raised.

## Linux qualification

[Four Linux exports](linux.json) retain the exit codes and revision
identities. The first two exports overlapped later builds on the same
Dagger Cargo target. At 9f35eaba and acdc445b both publication_matrix
and cost_audit rejected the installed CLI after the build changed. The
exports finished and their stale follow-up enforcement commands were
cancelled. The failed jobs grant no verification credit.

Dagger export and check passed on 4f8f4934. After every earlier job
exited, the full workflow ran again with exclusive use of the target
on 66784313. Both installed binaries have the same SHA-256. All 25
checks and the aggregate exit passed. The native suite ran 754 tests
with 31 skipped under its configuration. The model suite passed 124.
The installed SG56 lane separately verified 39 file hashes, two
committed guards, 12 record refusals and eight guard refusals.
Both optimizer dry runs passed. No Linux result substitutes for
hosted qualification of a release revision.
