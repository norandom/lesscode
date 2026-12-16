# Task 213 · QR alphabet test · 2026-12-16

The owner requested the next whole group after [212](task_212_handover.md).
Used its proposal to compare one alphabet test with the seven earlier
examples. Added a compact seven-case loop to isolate the cost of the old
setup. Kiro skills were unavailable. Used the approved local specification,
Kiro CLI and foreground inline review.

## Decision and evidence

- Local main `ff35f50` committed handover 212. `a3166c6` records
  [R296](../docs/research/2026-12-16/07-qr-alphabet-test.md),
  the [protocol](../docs/research/2026-12-16/sg62/protocol.md),
  [comparison](../docs/research/2026-12-16/sg62/comparison.tsv),
  [archive](../docs/research/2026-12-16/sg62/receipts.tar.xz)
  and [decision](specs/solver-guided-reduction/prototype-gate.md#sg62--qr-alphabet-test--2026-12-16).
  Replay also needs [SG61](../docs/research/2026-12-16/sg61).
- Froze 45 new character exchanges before writing the tests. The
  original suite caught 22. Of the 23 remaining distinct errors, the
  alphabet test caught all 23 and both seven-case suites caught seven
  each. All 24 earlier files reproduced their original results. No
  previous detections were lost. A control that changed only `00` to
  encode as `01` escaped all 115 tests. The public observer detected it.
- Complete alphabet test cost 15 lines, 629 bytes and 150 syntax tree
  leaves. It saved 199 leaves versus the archive, below the native
  minimum of 400. It used 12 more bytes than the compact loop.
  Keep the result as research on individual symbols. These deliberately
  chosen swaps cannot establish general coverage.
- All 74 runs completed. Both clean replays passed 115 nextest cases
  and 19 doctests with two ignored. The initial audit stopped on three
  shifted Rustdoc line numbers. Verified the shifts and mapped the
  affected names. No outcome changed. Archive replay verified 391 files
  and seven support files, reproduced the table and rejected two log
  substitutions. The evaluator's exact build revision remains unknown.
- Kiro CLI reports 31/31 previous tasks, zero errors and zero warnings.
  Topic checks were skipped. Links and whitespace passed. All 42
  unrelated paths retained their hashes. No staged files. Local main
  is 14 commits ahead. No push, hosted CI, full Dagger run, upstream
  edit or production approval.

## Storage and next decision

Cargo cleaned the isolated target. Removed lc-sg62 and the 610,456 KiB
trial under `~/.cache/lesscode/sg62` after ownership, mount and activity
checks. The open-file tool warned about other namespaces. Retained
80 KiB in `~/.cache/lesscode/sg62-evidence` for local verification and
123,428 bytes in the tracked archive. Native target (1,286,924 KiB)
and the Dagger target (822,600 KiB) remain for reuse. Free space was
247 GiB on home and 241 GiB on root.

Clear context before a new group. A possible next experiment would
check whether a compact ordered-pair test catches independent faults
limited to the first or second position while keeping all earlier
single-symbol detections. Freeze fresh changes and test size and
execution budgets first. Keep the known `00` control separate from
fresh findings. No implementation is approved.
