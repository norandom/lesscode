# Task 156 · Selected source preflight

Completed 2026-12-14 UTC after [155](task_155_handover.md).
[R247](../docs/research/2026-12-14/06-selected-source-preflight.md) tests
the research-only source check on the private layout. Clean and unrelated
tracked edit produced complete plans with identical classification and
fault results (10 detected, 17 surviving). The dirty helper exited 3,
named its path and base and created no plan or mutation work directory.
All 13 native step regressions passed. The verifier passed on the extracted
archive. Keep the prototype gate at revise. Hosted CI pending push.

Next trial: change a selected test input with source bytes fixed. Check
whether the plan binds those test bytes to the classified base, with clean
and unrelated-file controls. Concurrent changes remain untested. Preserve
approvals, active import, prior 24 tracked changes and local handovers.

No D mount on this Linux host. Removed this task's isolated 2.7 GiB cache
after archive verification. Retained native/target (1.1 GiB) and prior
~/.cache/lesscode (403 MiB); 251 GiB free. Report, scripts, patch and
archive add 18,468 bytes before the index, design link and handover.
