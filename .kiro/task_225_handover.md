# Task 225 · Build and execution · 2026-12-16

The owner continued from [224](task_224_handover.md). G1–G5 complete
the bounded TypeScript study. The [gate](specs/unified-language-support/prototype-gate.md#build-and-execution--2026-12-16)
remains **revise**. Only requirements are approved.

## Work and evidence

- 8afa935 recorded the previous handover. 7b468ab set the limits.
  c90d204 froze the compiler callback, test comparison and schedule.
  d01b6af audited controls through preflight. 82cfe11 preserved
  the [late change, recovery and replay](../docs/research/2026-12-16/uls-emit/README.md).
  92fd6e0 recorded [R307](../docs/research/2026-12-16/18-build-and-execution.md)
  and updated the provisional design.
- Both workers blocked a matching file without a fresh compiler
  output, a missing output and substituted bytes before launch.
  A scheduled substitution after comparison ran a duplicate suite.
  Both workers passed twenty tests and the faulty revision was
  accepted. Removing the substitution reproduced the original
  refusal byte for byte. Restoring v4 reproduced eleven passes.
  No record, guard, solver or product change.
- Eleven native checks, 151 wrapped calls, 140 Node test launches
  and fifteen independent build and direct test pairs. The offline
  audit matched compiler IDs, worker digests, loader and V8 reports
  and retry counts. An early read of an unfinished log stopped until
  the command completed. No semantic retries. Fresh extraction and
  final replay matched. Changing a compiler record or loader digest
  and withholding V8 evidence each failed the expected check.
- Kiro skills unavailable. Foreground inline review covered fresh
  emission, selected and executed bytes, preflight stops, refusal
  and reuse. Kiro CLI status and check passed with 44 criteria and
  zero guarded pairs. Verified whitespace, 62 links including seven
  anchors, 24 inputs, five tools, 14 kit files and 42 unchanged
  unrelated paths. Local main is 70 commits ahead. Nothing staged.
  No push, Dagger or hosted validation.
- After checking ownership, Docker mounts and open files, removed
  ~/.cache/lesscode/uls-emit. The committed kit adds 756 KiB.
  Kept prior frozen evidence and caches at 531,152 KiB in
  ~/.cache/lesscode and native/target at 1,286,924 KiB for reuse.
  Home has 247 GiB free and root has 241 GiB free.

## Next question

Clear context before the next group. If directed to continue, start
from R307 and the gate. Close the runner comparison. Test offline
whether a reader without stage names, intervention labels or expected
outcomes can identify agreement, contradiction or missing evidence
from the archived attempts. Preserve actual refusals and reuse,
challenge exchanged evidence and compare cost against direct review.
Do not change historical verdicts or advance production approvals.
