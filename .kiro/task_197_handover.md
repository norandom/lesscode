# Task 197 · Trial threshold transfer

2026-12-15 · Local research on main from 5140161.

The solver-guided-reduction prototype gate moved from revise to
[proceed for SG56](specs/solver-guided-reduction/prototype-gate.md#sg56-decision--2026-12-15).
This covers Rust trial thresholds on Linux x64, the frozen 4,109
inputs, a supplied observer and a trusted serial publication store.
The [experiment and replay instructions](../docs/research/2026-12-15/14-threshold-transfer.md)
record the first run, amendment, reviewed repeat and adverse controls.

## Evidence

The second wrong verdict passed all 18 original measurement tests and
the native fault check. The solver found a distinguishing input. The
new regression rejected both faults before solving. The repaired
version passed 19 of 19 full-crate measurement tests and 11 of 11
fixture tests. Both comparisons of the repair returned UNSAT over the
finite domain. Twenty publication challenges were refused.

Sharing one integer comparison saved 22 tokens and 17 nodes across all
20 model source files including callers. The separate density command
still reported marginal. The target-relative criterion passed. All
product edits and regression tests ran in disposable copies.

The owner authorized independent review only. The read-only reviewer
used the inherited Codex model at xhigh effort. After the first review
we refreshed the protected plan and included stderr in replay. The
same reviewer verified the repeat, including 20,545 archived results,
and returned proceed. Implementation stayed in the foreground.

The [archive](../docs/research/2026-12-15/sg56/receipts.tar.xz) adds
382,884 bytes. Its SHA-256 is
`3b08cb90ae47b483a99a898c3280cca19296523b2219b21ec9721f0f75532cdd`.
All 926 checksums, source digests and both run audits passed after
extraction. The replay stages ran individually. The standalone
wrapper received a syntax check. Kiro checked 11 of 11 selected files
with zero errors or warnings. Shell is outside that check.

## Storage and delivery

Removed the inactive 4,843 MiB experiment at
`~/.cache/lesscode/sg56-task197` after verifying the archive and
comparing the five retained binaries. The executed discovery, adapter
and observer binaries remain in `~/.cache/lesscode/sg56-evidence`
for reproducibility, adding 12,276,544 bytes. The cache went from
418 to 429 MiB. The shared `native/target` stayed at 1.1 GiB.
The filesystem had 247 GiB free before and after the group.

The original 42 unrelated working paths retained their content digest.
No product changes, Dagger run, push or hosted CI claim. The installed
guard still needs separate enforcement work. General extraction,
other targets and platforms remain open.

## Next decision

Review the [bounded design reconciliation](specs/solver-guided-reduction/design.md#sg56-scope-for-review)
and [group review](specs/solver-guided-reduction/research-loop.md#group-review-after-sg56)
with the owner before generating production tasks. Phase approvals
are unchanged. Tasks remain ungenerated and unapproved, and
implementation remains closed.
