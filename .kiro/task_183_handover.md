# Task 183 · Java replay through the same Rust invoker

[R274](../docs/research/2026-12-14/33-invoker-publication.md) exercised
Rust selection and sealing on the original reply pair. [R275](../docs/research/2026-12-14/34-java-invoker-transfer.md)
used that identical executable with Apache Commons CSV. The JVM matched
121 modeled histories per arm. Replay caught all eight planted differences,
including the faulty submission labeled accepted. The archived audit and
fresh execution passed. Combined Kiro changed passed with zero warnings
or errors. Existing full baseline remains red.

The [loop](specs/solver-guided-reduction/research-loop.md) distinguishes
Rust implementation from seven target languages. The [gate](specs/solver-guided-reduction/prototype-gate.md#java-publication-result--2026-12-14)
remains at revise. Next test plan-driven record and guard on both the
reply and iterator evidence, preserving per-target observers and controls.
The Java fixture has no ordinary step ledger yet. No production changes,
approval, push or hosted run. Review was inline. Unrelated local changes
remain outside both task commits.

SG43 adds 24,808 bytes of evidence. Combined archive growth is 113,864
bytes. Removed 1.2 GiB of task-owned scratch after ownership, mount,
open-file and evidence checks. Retained the existing 403 MiB cache and
1.1 GiB native/target for reuse with 247 GiB free. Clear context before
the next task group.
