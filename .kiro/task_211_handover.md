# Task 211 · Matched date conversions · 2026-12-16

The Rust library `httpdate` parses date strings into system times.
The owner requested the next whole group after [210](task_210_handover.md).
Used the proposed matched comparison. Kiro skills were unavailable.
Foreground execution and inline review used the local specification
and Kiro CLI.

## Findings

- Local main `1010697` committed handover 210. `d5acea3` records
  [R294](../docs/research/2026-12-16/05-matched-date-conversions.md),
  the [protocol](../docs/research/2026-12-16/sg60/protocol.md),
  [comparison](../docs/research/2026-12-16/sg60/comparison.tsv),
  [archive](../docs/research/2026-12-16/sg60/receipts.tar.xz)
  and [decision](specs/solver-guided-reduction/prototype-gate.md#sg60--matched-date-conversions--2026-12-16).
- Tested five source changes per rule for each of three formats, with
  the same original seven tests, 1,539 public observations and replay.
  Increments of integer returns exposed 11 distinct missed behaviours.
  Native changes exposed seven others. The 18 new tests cost 95 lines.
  No original detection was lost. All selected files compiled.
- After sealing the primary outputs, 15 extra tests of malformed days
  and years exposed panics in all three remaining native variants.
  Both clean runs passed all 40 tests. Keep the 11 versus 7 primary
  result separate from the exploratory 11 versus 10. The methods found
  different errors. No general ranking or production approval follows.
- See R294 for the duplicated invalid input corrected before suites
  ran. All 30 edits matched the original selection. The frozen evaluator
  matches R293 by digest. Its build revision is unknown. Generated one
  lockfile in the disposable crate because the package lacked one.
- The archive audit verified 401 checksums, seven support files and
  252 primary files. It reproduced the comparison table and rejected
  a substituted failure log. Kiro CLI reports 31/31 previous tasks,
  zero errors and zero warnings. Topic checks were skipped.
  Link and whitespace checks passed. The 42 unrelated paths retained
  their hashes. No staged files. Local main is ten commits ahead.
  No push, full Dagger, hosted run, upstream edit or release.

## Storage and next decision

Cargo cleaned the isolated target. Removed lc-sg60 and its 576 MiB
trial under `~/.cache/lesscode/sg60` after ownership, mount and activity
checks. The open-file tool warned about other namespaces. Retained
76 KiB under `~/.cache/lesscode/sg60-evidence` for local checks and
68,468 bytes in the tracked archive. Native target (1,286,924 KiB)
and the Dagger target (822,600 KiB) remain for reuse. Free space was
247 GiB on home and 241 GiB on root.

Clear context before a new group. A possible next experiment would
compare a fixed mix of the two rules against each alone on another
responsibility. Freeze invalid inputs and the same total number of
changes per arm in advance. No implementation is approved.
