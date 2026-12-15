# Task 194 · Reply relation before solving

[R286](../docs/research/2026-12-15/11-reply-relation.md) rejected all 21
changes before the first solver call. Even with the exact R285 repair
query on the fault, Rust retained the 77 differences. The original
checks reproduced SAT and witness 198, the pinned refusal without
solving and the repair's single UNSAT. All 17 pending evidence and
29 publication cases passed. Inline review.

The [gate](specs/solver-guided-reduction/prototype-gate.md#reply-relation-before-solving--2026-12-15)
remains at revise. Start with [SG54](specs/solver-guided-reduction/research-loop.md#next-decision-after-sg53).
Freeze before execution. Test whether Rust can own the two observer
builds from the actual Git inputs and withhold execution on substitution.
Keep R282–286, the same source and test trees and earlier controls.
Python still builds the executables and supplies the source model.
No production changes, approvals, push or hosted checks.

Verified 245 [archive](../docs/research/2026-12-15/sg53/receipts.tar.xz)
entries, 42 capture hashes, both sets of 798 mappings, three solver
pairs, four tree pairs, both query parents, contract and ledger.
Kiro against 375ce4a measured two new files without errors or warnings.
Shell unmeasured. Baseline had 631 errors and four parse failures.
All 42 unrelated paths retained their bytes.

Archive growth 116,644 bytes. Retained bind in ~/.cache/lesscode/sg53-evidence
at 1,690,472 bytes for runtime.sha256 replay. The 1,640,360-byte verify
there is a hard link to the identical SG52 binary. Removed 997 MiB of
task-owned scratch under ~/.cache/lesscode/sg53-task194 including the
isolated builds after checking ownership, mounts and open files. The
cache holds 414 MiB including retained evidence. Kept native/target at
1.1 GiB for reuse. 247 GiB free. Clear context before the next group.
