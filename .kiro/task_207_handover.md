# Task 207 · SG57 independent Rust palette trial

2026-12-16 on local main. Interpreted the owner's direction to proceed
from [206](task_206_handover.md) as the proposed disposable prototype.
No production work, release or change to the original crate. Kiro skills
were unavailable. Used local steering, the approved specification's
[reduction decision](specs/solver-guided-reduction/acceptance.md#reduction-decision),
CLI checks and inline review. No subagents.

## Result

- `57f3ca6` committed handover 206. `0b60d54` records
  [R291](../docs/research/2026-12-16/02-independent-palette.md),
  the [protocol](../docs/research/2026-12-16/sg57/protocol.md),
  observer, measurements, [receipts](../docs/research/2026-12-16/sg57/receipts.tar.xz)
  and [gate](specs/solver-guided-reduction/prototype-gate.md#sg57--independent-rust-palette--2026-12-16).
  No approval state changed.
- In the colored 3.1.1 trial, `80daffd` protected the original and
  `fd4656d` removed 532 production tokens, 560 nodes and 93 lines.
  Including the new test and its registration, total physical lines
  grew by 49. The mixed file remained marginal on density.
- The independent oracle agreed on all 16,777,216 direct RGB fallback
  inputs. Both implementations passed 155 original tests, 17 doctests
  and the added pin. Two of three manual faults survived without the pin,
  none with it. Ordinary check accepted `ee62d90` with 15/15 and 19/19
  native faults caught. Repeated record produced one entry. Guard
  accepted `339bb9a` in the disposable repository and from the archive.
- Read R291 for the missing helper, environment, runner formatting and
  test discovery failures. The preregistered limits held. No solver
  model applies to this operation. The local evaluator is identified by
  hash, with no verified build commit. Preserve that qualification.

## Verification and storage

Reran the published replay block from the archive after correcting the
measurement log redirection. All 102 archive checksums, six support
hashes, input and fault audit, committed guard and measurement comparison
passed. Kiro CLI reports 31/31 prior tasks, zero errors and zero warnings.
Topic-based checks were skipped. No production files changed. No new
Dagger, push or hosted run. Main is two commits ahead of origin/main.
The prior 42 unrelated paths retained their hashes. Nothing staged.

Removed the isolated container and 585 MiB working directory
`~/.cache/lesscode/sg57` after ownership, mount and open-file checks.
The latter warned about other container namespaces. Used Cargo cleanup
on its target first. Retained 1,228 KiB of local evidence in
`~/.cache/lesscode/sg57-evidence` plus 98,352 bytes in the tracked
archive. Retained native/target (1,286,924 KiB) and the existing Dagger
target (822,600 KiB) for reuse. Free space was 247 GiB on home and
241 GiB on root.

## Next decision

Clear context before a new group. A proposed follow-up is to test
whether native planning exposes either missed palette fault without
receiving its patch. Keep both disclosed cases separate from blinded
evaluation. No follow-up implementation is approved.
