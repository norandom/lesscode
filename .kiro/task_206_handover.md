# Task 206 · SG56 hosted CI corrections

2026-12-16 on `main`. The owner asked to proceed after the two failures
in [Task 205](task_205_handover.md#hosted-verification--2026-12-16).
The Kiro implementation, debug, review and completion skills were unavailable.
Used the approved [solver task 5.2](specs/solver-guided-reduction/tasks.md),
[import tasks 4.1 and 4.2](specs/surface-import-reduction/tasks.md),
Kiro CLI, foreground execution and inline review.

## Changes and evidence

- `102fb62` records the [first hosted run](https://github.com/norandom/lesscode/actions/runs/49752458822).
- `d998456` preserves an invalid plan's diagnostic alongside the platform
  restriction. Outside Linux x64, even a valid plan still returns an error.
  The ordinary refusal and pending solver status stand. Both regression
  tests retain their original assertions and check the platform message
  on Linux architectures other than x64.
- `177b300` renews the verdict for the active import step. The previous
  verdict failed the guard on `d998456`. The [replay and receipt hashes](specs/surface-import-reduction/fault-evidence.md#recheck-after-sg56--2026-12-16)
  distinguish the scoped candidate `e4c86d3` from the full checkout.
  Reconstructing the local object reproduced the exact commit ID.
  All 37 candidate fault outcomes matched a fresh run on the full tree.
  Two traversal mutations still timed out. The ledger grew by one entry,
  a repeat left it unchanged, and the committed guard accepted main.
  No scope, declaration, platform eligibility or override changed.

Local receipts are under `~/.cache/lesscode/ci206-evidence/`.
The isolated x64 probe selected the unsupported comparator in a disposable
copy. The first attempt lacked the toy example. After building examples,
the original failed at the two hosted assertions and the fix passed both.
See `setup.log`, `before.log` and `after.log`. The normal build passed
formatting, all-target Clippy, 18 planning tests and the native checker
on 149 paths, including seven existing dispositions. The import checks
passed 91 integration tests, the isolated event-order test and 11 frozen
CLI comparisons. See `focus.log`, `budgets.json`, `current-tests.log`,
`order.log` and `replay.log`.

Kiro CLI reports 31/31 solver tasks. The two-spec check passed with two
existing warnings on the older import spec, its unrecognized phase and
missing file structure plan. Its manually checked task list reports 0/0
in the CLI. The two edited Rust files had zero errors and three warnings,
including an existing test file over the 500-line guideline that grew
by ten code lines. See `code` and `changed` for the individual measures.

## Storage

Removed the group's two isolated containers and 11.53 GiB of disposable
copies, tool and worker outputs under `~/.cache/lesscode/ci206` after
checking ownership, active users and mounts. The container driver had
already exited. The open-file check warned about other container namespaces.
No shared targets were cleaned. The existing native target (1.22 GiB)
and Dagger cache remain for reuse. Home and root had 247 and 241 GiB free
after cleanup. Local evidence grew by 552 KiB. All 57 SHA-256 checks
passed in the evidence directory.

## Hosted result and next step

The [push run on 177b300](https://github.com/norandom/lesscode/actions/runs/49764030077)
passed all six jobs. Step guard printed `main: accepted`. Linux ARM64
passed 720 tests including both previous failures, with four skipped.
Windows passed 689 tests and both macOS jobs passed 690 each, with one
skip per job. Hosted Linux x64 Dagger passed export and enforcement in
a 27m 58s job. That leaves 2m 02s before the timeout. No timeout or
test selection changed. The full Dagger run was hosted.

Remote and local main agree at `177b300`. The 42 unrelated local paths
matched their starting hashes. Nothing is staged. This handover stays
local. The original import declaration remains active. A future change
to its scope, test tree or declaration will require fresh verification.
The fixes confer no new platform support for solver comparisons.

Clear context before a new group. The proposed next decision is whether
to prototype a substantial reduction on independent Rust code. SG57 has
no approved implementation plan. No release was requested.
