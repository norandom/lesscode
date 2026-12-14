# Task 157 · Selected test input

Completed on 2026-12-14 UTC after [Task 156](task_156_handover.md).
[R248](../docs/research/2026-12-14/07-selected-test-input.md) tested
whether the source preflight also binds the selected integration test.
All three plans completed. The edited-test receipt used the working test
digest. The clean and unrelated receipts matched the committed test tree.
Classification and individual mutation outcomes agreed across the three
arms. The 13 native step regressions passed and the archive audit passed
after extraction.

Keep the prototype gate at **revise**. Next trial a preflight for edited,
added and deleted selected test paths, with clean and unrelated controls.
Concurrent edits remain open. Preserve the active import, prior 24 tracked
changes and local handovers. Hosted CI pending push.

The owner authorized disposable Linux scratch for this group. Removed
the 3.1 GiB task directory and its separate replay log after archive
verification. Retained the existing native/target (1.1 GiB) and
~/.cache/lesscode (403 MiB) for other work. The workspace volume had
250 GiB free after cleanup. The report, scripts and archive add 21,348
bytes before the research index, spec links and handover.
