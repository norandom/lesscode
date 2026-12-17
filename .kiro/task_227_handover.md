# Task 227 · Python caller state · 2026-12-17

**Process amendment · 2026-12-17.** This number identifies a
feasibility handover. The [phase record](specs/unified-language-support/spec.json)
still has design approval pending and no production tasks. Resume
from the [current disposition](specs/unified-language-support/prototype-gate.md#current-disposition)
and [phase rules](specs/unified-language-support/agent-routing.md).
The question below is historical context for that decision.

The owner continued from [226](task_226_handover.md) and asked for
[language progress](specs/unified-language-support/alignment.md#language-support-progress--2026-12-17).
I1–I6 finish the bounded study at the first unsupported reviewed
step. The [gate](specs/unified-language-support/prototype-gate.md#python-caller-state--2026-12-17)
remains **revise**. Only requirements are approved.

## Work and evidence

- 1f8e888 recorded the prior handover. a89f80c bounded the study.
  a717d57 froze inputs, schedules and the reviewed declaration.
  ea12a0a verified the cursor controls and structural evidence.
  56c247f checked the ordinary histories. 04787b8 archived the
  [receipts and replay](../docs/research/2026-12-17/uls-cursor/README.md).
  9e44be5 recorded [R309](../docs/research/2026-12-17/01-python-cursor.md)
  and updated the five-target review.
- Five pytest-xdist suites, ten external observations, six structural
  probes and five ordinary checks completed. The fault passed 41
  tests and the ordinary check despite cursors 0 instead of 29 on
  success and 3 on error. Both workers refused the protected fault.
  Repair passed 42. A withheld read stayed open in the external
  comparison. Discovery resolved want_bytes and left signer.unsign
  open. The ten-file scope receipts were identical across the fault.
- The reviewed request stored eight unsupported Python entries under
  rust-trial-thresholds-v1. The pinned Z3 version check passed. The
  separate mutation run reached 240 seconds and was void after 115
  results. No final plan. Both worker trees were restored. Omitted
  file entries kept every site. The ordinary check supplied explicit
  empty lists for seven files. No retry or scope change.
- Archive audit replayed twice. Exchange of trace or verdict and
  changed coverage failed independently. Kiro skills unavailable.
  Foreground inline review covered actual execution, binding limits,
  unsupported coverage and mutation scope. Kiro CLI status and check
  passed with 44 criteria and zero guarded pairs. Verified whitespace,
  75 relative file links including 12 anchors, two local anchors,
  27 study inputs, 16 kit files and 42 unchanged unrelated paths.
  Local main is 84 commits ahead. Nothing staged. No production edit,
  solver proof, record, guard, push, Dagger or hosted validation.
- After checking ownership, Docker mounts and open files, removed
  ~/.cache/lesscode/uls-cursor. The retained kit adds 156 KiB.
  Kept prior frozen evidence and caches at 531,152 KiB in
  ~/.cache/lesscode and native/target at 1,286,924 KiB for reuse.
  Home has 247 GiB free and root has 241 GiB free.

## Next question

Clear context before the next group. If directed to continue, start
from R309 and the gate. Test observation provider selection before
running mutations. Compare the real Python request with covered and
partial or unsupported Rust controls, including omitted versus empty
function entries. Preserve the existing SG56 requirements. Keep
the missing Python provider explicit and report selection cost
separately. No new dependency or production approval follows.
