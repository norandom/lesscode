# Task 158 · Selected test preflight

Completed on 2026-12-14 UTC after [Task 157](task_157_handover.md).
[R249](../docs/research/2026-12-14/08-selected-test-preflight.md) compared
selected test membership and bytes with the resolved Git base in the research
planner. All three changed-test arms exited 3 and named the path and base
before creating a plan or mutation work directory. Clean and unrelated-file
arms produced complete plans with identical classification, committed test
digest and individual outcomes (10 detected, 17 surviving). The native step
suite passed 13/13 and the verifier passed on the extracted archive.

Keep the research gate at **revise**. Next trial a synchronized selected
test edit after preflight and before the mutation driver reads the tests,
with an unchanged control. Preserve the active import, prior 24 tracked
changes and local handovers. Hosted CI pending push.

The owner authorized disposable Linux scratch for this group. Removed the
2.7 GiB Task 158 directory and separate log after archive verification.
Retained native/target (1.1 GiB) and the existing ~/.cache/lesscode
(403 MiB); the workspace volume had 250 GiB free after cleanup. Report,
patch, scripts and archive add 29,589 bytes before index, spec links and
handover.
