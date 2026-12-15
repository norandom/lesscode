# Task 191 · The archived reply query at record and guard

[R283](../docs/research/2026-12-15/08-reply-evidence.md) reproduced the
clean ledger and refused the R282 query on its bytes at both operations.
All 14 adverse cases passed, including ed517e1 and the same tree directly
on 3dc8a5c. An existing row did not mask changed evidence. The verifier
uses SG41 and adapted SG44 code in a research container. The native gap
remains. No production changes, task approval, push or hosted checks.
Inline review. The [gate](specs/solver-guided-reduction/prototype-gate.md#archived-reply-evidence--2026-12-15)
remains at revise.

Start with [SG51](specs/solver-guided-reduction/research-loop.md#next-decision-after-sg50).
Freeze before execution. Preserve each call on the ordinary reply edit,
including the first SAT query and answer that SG38 overwrites to request
the witness. Replace the external selection with an attempt identified
before check and challenge an incomplete successor on the same plan.
Keep R282 history.bundle and the [SG50 cases](../docs/research/2026-12-15/sg50/receipts.tar.xz).

Verified archive checksums, cases, ledger, source reconstruction and
links. Kiro against 9cc5f63 measured three files, zero errors and three
path warnings. Shell and patch unmeasured by Kiro. Full baseline had
631 errors and four parse failures. Preserved 42 unrelated paths.

Archive growth 75,104 bytes. Retained the executed verifier at
~/.cache/lesscode/sg50-evidence/verify (1,633,392 bytes) for exact
binary replay against runtime.sha256. Removed 160 MiB of task-owned
scratch including the isolated Cargo build in ~/.cache/lesscode/sg50-task191
after checking ownership, mounts and open files. The cache holds 407 MiB
including earlier evidence. Retained native/target at 1.1 GiB for reuse
with 247 GiB free. Clear context before the next task group.
