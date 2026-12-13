# Task 131 · Rust trial accounting and a surviving rounding mutation

2026-12-13 after [130](task_130_handover.md). [R229](../docs/research/2026-12-13/07-shared-trial-counter.md)
replaces two matches with one in a disposable copy. The 1,366 reports match,
35 production tokens disappear and the existing density result is marginal.
Review the new reverse dependency between measure and guard. No source adopted.

[R230](../docs/research/2026-12-13/08-rounding-witness.md) extracted a Rust
stop predicate. The rounding fault passed all 124 tests. Z3's two-event witness
replayed on the real loop. A manual regression test fails on the fault.
The corrected copy passes 125 tests. Review was inline. The overall gate
remains revise. Next test independent extraction of counter updates and name
binding, then installed step integration. No production authorization, hybrid
benchmark or Windows qualification.

Linux x64, no D: mount, 268 GiB workspace free before setup. Retained existing
1.1 GiB native target. Isolated Rust 1.98.1 artifact directory under
/tmp/lc131.qd9Wfw supported all three arms without touching workspace caches.
Removed the container and 1.5 GiB trial tree after checking the hashes.
Retained about 136 KiB of compact evidence and source under the two dated
experiment folders. No live endpoint calls.
