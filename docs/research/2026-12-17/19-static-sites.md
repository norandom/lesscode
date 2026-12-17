# R327 · One of seven JavaScript probe positions was in the static review

**Reject direct reuse of the recorded offsets.** The JavaScript project
does not declare TypeScript. R325 used the other project's compiler
to place its Node probes. The native review had only one of the seven
needed boundaries. The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#probe-positions)
keeps automatic placement open.

Written and executed 2026-12-17 between 20:16 and 20:18 UTC.
[Group 245](../../../.kiro/task_245_handover.md), H-ULS-245 for
A.3, B.1 and C.1. [Protocol](uls-sites/protocol.md) at 64768977
and [comparison](uls-sites/check.py) at ff7116af.

## Method and evidence

If the archived positions suffice, each insertion can use a recorded
boundary in the same bytes. Compare [R324](16-static-leads.md)
with [R325](17-worker-evidence.md) on the same licensed slices.
All 74 input paths and digests matched their respective reviews.
Retain observer-only alternatives from the static review separately.
Check operation and provider declarations, focused test calls and
possible writes. For JavaScript, recover the transformed module hashes
by replaying the recorded insertions at their original offsets.
Compare those offsets against every recorded site start and end.

| Target | Limit on direct reuse |
| --- | --- |
| Python | The test and load declaration were present. The stream advance through read was absent from the write candidates. |
| TypeScript | The v4 assignments were present. The emitted test, implementation and rng each differed from authored bytes. None of the seven offsets was eligible for direct copying. |
| JavaScript | Test offset 287 aligned. The other test position, four v4 positions and the rng entry did not. The original package and lock do not supply the compiler used by the shared probe. |
| Java | The review contained both annotated read declarations and position++. Selecting the executing overload still required evidence. |
| Rust | Candidate writes included an unrelated reset. Both providers appeared. The assertion macro still hid the test call. |

[Two inspections](uls-sites/README.md) agreed on the [output](uls-sites/check.txt).
The 59-line checker used 17,376 KiB including extracted inputs and
replay. No project execution, new compiler or grammar. An insertion
can sit after a statement terminator or inside a function body while
a recorded span ends at an expression. Missing positions concern the
exported review only. The underlying syntax trees may support richer
placement. A hit alone cannot establish semantic safety.
