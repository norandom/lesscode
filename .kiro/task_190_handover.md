# Task 190 · Generated criterion and the changed query

**Stop at committed evidence.** [R282](../docs/research/2026-12-15/07-generated-criterion.md)
generated the reply criterion without reading the historical declaration.
Seven refusal controls passed after a diagnostic repair. The ordinary
checker ran the selected command. It refused 77 differences, the pinned
test caught the fault and the repair passed all 399 histories. Record
appended once and repeated unchanged. Guard accepted c310f2c, refused
the changed declaration and accepted ed517e1 with only the query changed
from the repair's UNSAT query to the fault's SAT query.

Start with [SG50](specs/solver-guided-reduction/research-loop.md#next-decision-after-sg49).
Use the archived history.bundle and R282 replay commands. Test the same
failure before any transfer. The [gate](specs/solver-guided-reduction/prototype-gate.md#generated-reply-criterion--2026-12-15)
remains at revise. The adapter is external and the Python model and
profile are supplied. No production changes, task approval, push or
hosted CI. Review was inline. The 42 unrelated changes remain separate.

Verified the archive, both Git bundles, the three linked attempts and
the single-file reproducer. Kiro against fe7c040 measured four files,
zero errors and four warnings about reused probe path definitions.
Shell was unmeasured. The full baseline had 631 errors and four parse
failures. The archive adds 105,732 bytes. Retained the executed binary
at ~/.cache/lesscode/sg49-evidence/bind (1,065,488 bytes) because its
digest is in the declaration. Removed 964 MiB of task-owned scratch
under ~/.cache/lesscode/sg49-task190 after verifying evidence, ownership,
mounts and open files. The cache holds 405 MiB including prior evidence.
Retained native/target at 1.1 GiB for reuse with 247 GiB free.
Clear context before the next task group.
