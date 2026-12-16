# Task 210 · Returned key codes · 2026-12-16

The Rust library `keyboard-types` maps logical keys to legacy numeric
codes. Following [209](task_209_handover.md), the owner asked to proceed
with the proposed independent experiment. Kiro skills were unavailable.
Used the local specification, foreground execution and inline review.

## Result

- Local main `ff2b9c4` committed handover 209. `85e51f0` records
  [R293](../docs/research/2026-12-16/04-returned-key-codes.md),
  the [protocol](../docs/research/2026-12-16/sg59/protocol.md),
  [witness table](../docs/research/2026-12-16/sg59/witnesses.tsv),
  [archive](../docs/research/2026-12-16/sg59/receipts.tar.xz)
  and [decision](specs/solver-guided-reduction/prototype-gate.md#sg59--returned-key-codes--2026-12-16).
- Ordinary planning on all eleven modules changed a helper's error
  message. It survived without affecting any of 438 observations.
  No native fault was planted in the conversion method.
- The disposable rule incremented all 31 direct integer returns
  individually. Each change passed two nextest tests and four doctests.
  The changed public results covered 376 distinct inputs. One new test
  caught all 31 on replay and passed on both clean runs. The test cost
  37 lines plus four for registration. Equivalent and invalid controls
  behaved as expected. No edit to the source project.
- The archive audit verified 236 checksums and six support files,
  reproduced the witness table and rejected a substituted failure log.
  The 27 original file digests matched. The frozen evaluator matches
  R292 by hash. Its build revision is unknown.
- The Kiro CLI reports 31/31 previous tasks, zero errors and zero
  warnings. Topic checks were skipped. New links and whitespace passed.
  Main is eight commits ahead. No push, full Dagger or hosted run.
  The prior 42 unrelated paths retained their hashes. Nothing staged.

## Storage and next decision

Cargo cleaned the two disposable targets. Removed lc-sg59 and the
410 MiB trial at `~/.cache/lesscode/sg59` after ownership, mount and
activity checks. The open-file check warned about other namespaces.
Retained 44 KiB in `~/.cache/lesscode/sg59-evidence` for local checks
and 38,112 bytes in the tracked archive. Retained native/target
(1,286,924 KiB) and the existing Dagger target (822,600 KiB) for reuse.
Free space was 247 GiB on home and 241 GiB on root.

Clear context before the next group. A possible next experiment would
compare equal numbers of source changes on a fresh mapping with existing
assertions, using a budget below its site count. The current example
used 31 changes versus one. Keep the disclosed examples outside blinded
evaluation. No production feature, solver transfer or release approved.
