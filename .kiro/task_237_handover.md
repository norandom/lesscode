# Task group 237 · JavaScript entry selection · 2026-12-17

The owner continued from [group 236](task_236_handover.md).
[R319](../docs/research/2026-12-17/11-entry-selection.md) closes
the [entry decision](specs/unified-language-support/prototype-gate.md#entry-selection)
at **revise**. Only requirements have phase approval.

## Results and review

- 1833d80 froze the protocol, 801796f the isolated candidate and
  90b1545 the test inputs. 8869a37 added the root and import
  challenges before executing them. a254f5e archived the [replay
  kit](../docs/research/2026-12-17/uls-entry/README.md). f130dc6
  records the results and design changes.
- The prototype caught both earlier misses before analysis, scope
  measurement and mutation. All 20 R318 cases matched and the 36
  selection cases repeated. Of the 13 targeted Rust tests, 12
  passed. The driver_admission test for four packs still saw five.
- A child measurement root hid the applicable CommonJS manifest.
  A default import on its own passed empty. Stop both approaches.
  The two completed audits agreed after a [relative path correction](../docs/research/2026-12-17/uls-entry/diagnosis.md).
  No native trial was retried. The 97 calls and all partial results
  remain archived.
- Kiro skills were unavailable. Foreground review covered the input
  manifests, limits, adverse cases and cost. CLI status, check and
  graph found no errors, warnings or unresolved references. All
  44 criteria remain mapped once in the design and bundle. Zero
  guarded pairs were evaluated. No production edits, CI run or push.
  The original 42 unrelated paths retained their porcelain digest.

## Storage and next decision

After checksum, mount and active-user checks, removed the disposable
export under ~/.cache/lesscode/uls-entry-237. The retained binary and
digest under ~/.cache/lesscode/uls-entry-237-evidence occupy 37,004
KiB. Project cache increased from 661,928 to 698,932 KiB including
this evidence. The reusable native/target remained 1,286,924 KiB.
Research grew from 18,312 to 18,444 KiB. Home and root retained
247 GiB and 241 GiB free respectively.

The [bundle](specs/unified-language-support/remaining-work.md)
retains five targets. Preserve reviewed package ownership independently
of the measurement root. Record module dependencies independently of
mutation sites. A future study needs a changed hypothesis and bounded
controls. No installed qualification or production task approval.
