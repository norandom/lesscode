# Task 224 · Test selection · 2026-12-16

The owner continued from [223](task_223_handover.md). F1–F5 complete
the bounded TypeScript comparison. The [gate](specs/unified-language-support/prototype-gate.md#test-selection--2026-12-16)
remains **revise**. Only requirements are approved.

## Work and evidence

- 8ddd4d3 recorded the previous handover. 4c5c1f6 set the limits.
  bf396cf froze both policies and the control schedule. ce62987
  compared ordinary cases. c9c9efc audited and archived the
  [worker and direct evidence](../docs/research/2026-12-16/uls-selection/README.md).
  75a5485 recorded [R306](../docs/research/2026-12-16/17-test-selection.md)
  and updated the provisional design.
- Both policies excluded stale tests and caught the regression when
  added in source. Clean accepted ten tests with the same verdict as
  eleven when an output was withheld. List stopped before Node. Both
  recovered with eleven passes. Both direct runners passed twenty on
  faulty source when the required path held a duplicate passing suite.
  No native substitution verdict. No record, guard or solver.
- Audited 14 native checks, 206 wrapped calls and 20 independent build
  and test pairs. The first two audits misread retry counts and the
  optional retry field. Both failures are archived. No semantic retries.
  Fresh extraction reproduced the final audit. A withheld V8 report
  and changed test bytes failed separately. Restoration replayed exactly.
- Kiro skills unavailable. Foreground inline review covered actual
  execution, reuse, retry cancellation, omitted and substituted tests.
  Kiro CLI status and check passed with 44 criteria and zero guarded
  pairs. Checked whitespace, 56 links including seven anchors, 24
  inputs, five tools, 14 kit files and 42 unchanged unrelated paths.
  Local main is 64 commits ahead. Nothing staged. No production edit,
  push, Dagger or hosted validation.
- After checking ownership, Docker mounts and open files, removed
  ~/.cache/lesscode/uls-selection. The committed kit adds 1,000 KiB.
  Kept prior frozen evidence and caches at 531,152 KiB in
  ~/.cache/lesscode and native/target at 1,286,924 KiB for reuse.
  Home has 247 GiB free and root has 241 GiB free.

## Next question

Clear context before the next group. If directed to continue, start
from R306 and the gate. Can evidence tied to the current build detect
an old or substituted file at a required path before launch? Compare
against independent execution on the same workers. Include a change
after preflight. Keep actual execution open where the evidence ends.
No production tasks, dependencies, language qualification or resumption
of the deferred experiment stream follow from this result.
