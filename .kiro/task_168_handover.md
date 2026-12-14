# Task 168 · Windows ABI replay and local research handoff

[R261](../docs/research/2026-12-14/20-win64-byte-order.md) extended R259
to 32-bit unsigned long with active Windows-target ASTs and Win64 PE
executables. The two equivalence checks returned UNSAT. The narrowing
witness 0x10000 produced IDs 256, 256 and 0 under Wine. Upstream example
and C++ stream checks passed on both clean builds. Native Windows and
macOS execution remain unverified. Hosted execution would publish an
isolated verification branch and requires the pending publication decision.

The [research brief](specs/solver-guided-reduction/brief.md) records all
three named streams. Keep the guided hybrid as control. R260 accepted
the separate Rust reduction on Linux using a declared solver criterion.
Automatic installed derivation and the production release gate remain
open. No production tasks were generated or product changes adopted.

Removed the task-owned ~/.cache/lesscode/sg29-task168 (about 1.1 GiB)
after verifying package hashes, artifact hashes, archive and active mounts.
The package installation used a disposable container layer. Retained
research evidence includes the query, answer, executable and source hashes
and public outputs. Existing ~/.cache/lesscode (403 MiB) and native/target
(1.1 GiB) retain their previous uses. Research is on local main. Hosted
Native core correctness has not run on these commits.
