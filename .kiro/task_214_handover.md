# Task 214 · QR ordered pairs · 2026-12-16

The owner requested the next whole group after [213](task_213_handover.md).
Used its proposal to test position-specific faults while retaining the
single-symbol checks. Kiro skills were unavailable. Used the approved
local specification, Kiro CLI and foreground inline review.

## Decision and evidence

- Local main `20625a9` committed handover 213. `5090662` records
  [R297](../docs/research/2026-12-16/08-qr-ordered-pairs.md),
  the [protocol](../docs/research/2026-12-16/sg63/protocol.md),
  [comparison](../docs/research/2026-12-16/sg63/comparison.tsv),
  [archive](../docs/research/2026-12-16/sg63/receipts.tar.xz)
  and [decision](specs/solver-guided-reduction/prototype-gate.md#sg63--qr-ordered-pairs--2026-12-16).
  The [replay script](../docs/research/2026-12-16/sg63/replay.sh)
  also uses the SG61 and SG62 directories.
- Froze 12 substitutions in each position before writing the tests.
  The original suite caught one second-position fault. The new pair
  check caught all 24, yielding 23 additional detections. All 69
  earlier changes matched SG62 and retained all 30 earlier findings.
  Keep both checks. The single and pair checks each caught a distinct
  control the other missed. A change limited to `12AB` escaped all
  117 tests and changed 18 public observations.
- The [combined test](../docs/research/2026-12-16/sg63/segments.rs)
  uses 27 lines, 799 bytes, 228 syntax tree leaves and 2,070 calls
  on clean code. It costs 78 more leaves than the alphabet test alone.
  It saves 121 leaves over the seven examples, below the native
  minimum of 400. Research only. No production or solver approval.
- All 100 runs completed. Both clean replays passed 117 nextest
  cases and 19 doctests with two ignored. The interim identity check
  required SG62's precise Rustdoc line mapping. See R297. Verified
  516 archive files and seven support files. Audit mode reproduced
  the tables. The verifier rejected two substitutions. Checked script
  syntax without a second 100-build run. Evaluator revision unknown.
- Kiro CLI reports 31/31 previous tasks, zero errors and zero warnings.
  Topic checks were skipped. Links and whitespace passed. The 42
  unrelated paths retained their hashes. No staged files. Local main
  is 16 commits ahead. No push, full Dagger run, hosted CI or upstream
  edit.

## Storage and next decision

Cargo cleaned the isolated target. Removed lc-sg63 and the 651,496 KiB
trial under `~/.cache/lesscode/sg63` after ownership, mount and activity
checks. The open-file tool warned about other namespaces. Retained
76 KiB in `~/.cache/lesscode/sg63-evidence` for local verification and
156,044 bytes in the tracked archive. Native target (1,286,924 KiB)
and the Dagger target (822,600 KiB) remain for reuse. Free space was
247 GiB on home and 241 GiB on root.

Clear context before a new group. A possible next experiment would
compare a small selection of longer segments against fresh faults in
later pairs and in an unpaired final character. Freeze new changes,
call and source budgets before evaluation. Keep earlier detections and
the known `12AB` control separate from fresh findings. No implementation
is approved.
