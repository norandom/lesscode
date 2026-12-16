# Task 212 · Mixed QR mutations · 2026-12-16

The owner requested the next whole group after [211](task_211_handover.md).
Used its proposal to compare a fixed equal mix with each source mutation
rule alone. Selected the Rust library `qrcode` and its operation for
appending alphanumeric data to a bit stream. Kiro skills were unavailable.
Used the local approved specification, Kiro CLI and foreground inline review.

## Decision and evidence

- Local main `6d21c5c` committed handover 211. `6219519` records
  [R295](../docs/research/2026-12-16/06-mixed-qr-mutations.md),
  the [protocol](../docs/research/2026-12-16/sg61/protocol.md),
  [comparison](../docs/research/2026-12-16/sg61/comparison.tsv),
  [archive](../docs/research/2026-12-16/sg61/receipts.tar.xz)
  and [decision](specs/solver-guided-reduction/prototype-gate.md#sg61--mixed-qr-mutations--2026-12-16).
- Reject the fixed equal split here. Twelve changes per strategy yielded
  seven distinct punctuation errors from incrementing decimal returns,
  three of those from the mix and none from native changes alone.
  Neither round offered a better three-plus-three subset. Ten eligible
  native changes remained untried. No general ranking follows.
- Froze 2,221 scored calls and 211 out-of-alphabet diagnostics before
  enumeration. All 36 slots compiled. The 12 repeats agreed. Original
  clean runs passed 106 nextest cases and 19 doctests with two ignored.
  Seven assertions in 49 lines caught every confirmed miss. Both clean
  replays passed all 113 cases. All previous nextest outcomes held.
- Verified 415 archived files and seven support files, reproduced the
  table and rejected a substituted test log. Evaluator digest matches
  R294. Its build revision is unknown. Kiro CLI reports 31/31 previous
  tasks, zero errors and zero warnings. Topic checks were skipped.
  Links and whitespace passed. The 42 unrelated paths retained their
  hashes. Local main is 12 commits ahead with no staged files. No push,
  full Dagger run, hosted CI, upstream edit or production approval.

## Storage and next decision

Cargo cleaned the isolated target. Removed lc-sg61 and the 598,916 KiB
trial under `~/.cache/lesscode/sg61` after mount, ownership and activity
checks. The open-file tool warned about other namespaces. Retained
56 KiB under `~/.cache/lesscode/sg61-evidence` for local verification
and 182,480 bytes in the tracked archive. Native target (1,286,924 KiB)
and the Dagger target (822,600 KiB) remain for reuse. Free space was
247 GiB on home and 241 GiB on root.

Clear context before a new group. A possible next experiment on the
same operation would compare a table-driven alphabet test with the
seven cases in `out/regression.rs` in the archive. Freeze fresh mapping
changes independently before evaluation. Check all previous detections,
new detections and total test size separately. Keep the 211 unsupported
bytes outside the score. No implementation is approved.
