# Task 209 · Terminal colour faults · 2026-12-16

The Rust library `colored` converts requested colours into terminal codes.
The owner requested the next whole group. Task 208 scheduled no work.
I followed [Task 207's proposed diagnostic](task_207_handover.md#next-decision)
and R291. Kiro skills were unavailable. Foreground execution with inline
review used the local specification and CLI. No production code,
dependency, approval, release or upstream library changes.

## Decision and evidence

- `660dec8` committed handover 208. `95ab868` records
  [R292](../docs/research/2026-12-16/03-terminal-colour-faults.md),
  the [protocol](../docs/research/2026-12-16/sg58/protocol.md),
  [archive](../docs/research/2026-12-16/sg58/receipts.tar.xz)
  and [SG58 decision](specs/solver-guided-reduction/prototype-gate.md#sg58--terminal-colour-faults--2026-12-16).
- Ordinary planning with the original suite missed both disclosed errors
  on each version. The tests detected every generated fault, 15 before
  and 19 after. Neither plan changed the code or channel values at issue.
- All six step checks completed in separate disposable repositories.
  Both suites accepted the clean refactoring. The original suite accepted
  each faulty edit. R291's regression test caught bright cyan returning
  95 instead of 96 and RGB (103, 0, 0) returning 30 instead of 31.
  Both failures repeated. Retain the protected change and reject the
  faulty variants. No ledger writes. No solver or blinded evaluation.
- R292 records the setup failures and recovery. The evaluator matches
  R291 by hash. Its build revision remains unknown. The archive replay
  verified 102 prior and 99 new checksums, four support files, 17 saved
  planning files and all six verdicts. The audit rejected a substituted
  verdict. Both source trees reconstructed with all 32 hashes matching.
- Kiro CLI reports 31/31 prior tasks, zero errors and zero warnings.
  Topic checks were skipped. New links and Git whitespace checks passed.
  Main is six commits ahead of origin/main. No push, full Dagger or
  hosted run. The 42 unrelated paths retained their hashes. No staged files.

## Storage and next decision

Cargo cleaned the isolated worker targets. Removed lc-sg58 and the
4.05 GiB trial at `~/.cache/lesscode/sg58` after ownership, mount and
activity checks. The open-file tool warned about other namespaces.
Retained 60 KiB in `~/.cache/lesscode/sg58-evidence` for local checks
and 29,428 bytes in the tracked archive. The existing native target
(1,286,924 KiB) and Dagger target (822,600 KiB) remain for reuse.
Free space was 247 GiB on home and 241 GiB on root.

Clear context before another group. A possible next experiment would
test mutation of literal values in returned data on independent code
under a fixed budget. Keep these cases out of any blinded score.
No follow-up implementation is approved.
