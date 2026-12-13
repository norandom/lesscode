# Task 135 · Surface import protection and owner review

2026-12-13 after [134](task_134_handover.md). This tests-only branch
`protect/surface-import-protection` starts at `b98b99f`. The owner chose
all six functions with missed faults. None were reported separately or excluded.
The plan planted no fault in `omap_get`.

## Review the eight tests

All tests are in [native/tests/surface.rs](../native/tests/surface.rs#L384).
[Tasks and receipts](specs/surface-import-protection/tasks.md) map each number
to its fault ID. The table lists the pins admitted for each test.

| Behavior to review | Fault numbers |
| --- | --- |
| [A nested import records the module and reads through its alias](../native/tests/surface.rs#L394) | 14, 15, 16, 18, 20, 21, 22 |
| [An unused import still records the module](../native/tests/surface.rs#L411) | 26 |
| [A renamed symbol retains its original name](../native/tests/surface.rs#L423) | 11 |
| [Nondefault directories stay in dotted module names](../native/tests/surface.rs#L432) | 3, 5 |
| [The last alias binding owns subsequent reads](../native/tests/surface.rs#L437) | 6 |
| [A future import allows collection to continue](../native/tests/surface.rs#L459) | 8 |
| [Qualified setattr records a scoped dotted patch](../native/tests/surface.rs#L470) | 36, 43, 45, 46, 47 |
| [Scanning continues after a short setattr call](../native/tests/surface.rs#L482) | 40 |

No write-offs or signatures are needed. Faults 17, 28, 29 and 48 timed out in
both runs. The tests do not establish termination on those traversal changes.
The [R218](../docs/research/2026-12-12/01-responsibility-discovery.md)
relative-import discrepancy remains open. Scanning the parent of the package
missed the importer that scanning the package found. No test freezes that behavior.

[Check](specs/surface-import-protection/verdict.json) accepted at d6eb825.
[Result](specs/surface-import-protection/protection.json) exited 0 at 7830f29.
See the [exact output](specs/surface-import-protection/tasks.md#result).
Tests caught 44 of 48 faults, up from 25. Inline review only. The test author
judged reachability. The owner should review the intended behavior and test
quality before deciding whether to merge. This advisory result cannot establish
equivalence of a future reduction. No merge, push or reduction was performed.

## Validation and storage

Rust 1.98.1 in a network-isolated Linux container, nextest 0.9.152,
lesscode-core 2.5.1. The declared command requires the named container with
the working directory mounted at its host path and the nextest executable.
Build the scripted_model example before scoped tests. The initial plan lacked
this setup and was void. The full suite initially failed two SSH tests because
the container UID lacked a username. After adding a disposable container account
the full rerun passed 680 tests. One ignored run-page test requires an external
record. Both selected suites passed all 86 tests. No doctests were present.
No hosted or cross-platform CI was run. Formatting and diff checks passed.
Kiro 1.1.0 measured 627 of 631 baseline files with 580 errors. The changed
file passed with three existing warnings. Its function count increased from
31 to 40. Two duplicate blocks remain. Only tests grew by 109 Rust lines.

Linux had no D: mount. Home free space measured 264 GiB before and 259 GiB
after cleanup. The original 1.1 GiB native target was untouched. Removed
the container, temporary builds and worker copies. Retained
`~/.cache/lesscode/surface-b98b99f/` with 3.4 MiB of local evidence and
runner files including plan.json, check.html, stage outcomes and logs.
Its 175 MiB base clone holds the clean branch for review until owner merge.
Main's existing evidence files were left untouched. After owner merge,
reassess import handling on the merged base before any separate reduction.
