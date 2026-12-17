# R321 · A fresh checkout selected its own check

**Revise.** A new check on the candidate worked without copying a
selection. It cost 24.768 seconds. Prefer this local policy when no
trusted selection exists. It says nothing about whether an earlier
remote run was the latest or whether the observer used the right code.

Written and executed 2026-12-17. Commands ran 19:50:28–19:53:47 UTC.
[Group 239](../../../.kiro/task_239_handover.md) addresses C.2–3 in
the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#local-recheck).

## H-ULS-239

Under the [frozen protocol](uls-recheck/protocol.md), the local
attempt must differ while the candidate, reference, observed criteria
and mutation results agree. An accepted old pair, a second ledger
line, an intervention or disagreement would defeat the proposal.
The [kit](uls-recheck/README.md) reuses the R316 experimental binary,
itsdangerous 2.2.0 serializer slice, two workers and isolated Git copies.

## Results and challenge

- Original and equivalent passed. The missed stream fault was refused,
  the protected change failed its tests, and an exit-zero missing report
  remained unjudged. The repairs passed against the original.
- In the clone both publication commands refused the submitted pair
  without a selection. The new check selected a distinct attempt.
  The guard refused the earlier submission. Record, repeat and committed
  guard passed on the new pair with one ledger line. No selection
  crossed repositories. A dirty retry independently revoked the source
  selection. Seven historical decisions survived, including acceptance
  of an old substituted report. Keep that compatibility risk visible.
- [Audit](uls-recheck/audit.txt) covered 59 commands, 198.003 seconds
  summed, eight checks, one dirty attempt and 50 publication calls.
  Fifteen mutant records. The protected candidate stopped before mutation.
  No live retries or interventions. One audit setup error used the live
  fault branch after publication had advanced its head. The second audit
  used the prescribed original heads and archived publication bundles.
  It passed, including altered output, attempt and digest controls.
  No check was rerun to repair the audit.

The four new controller files and replay total 80 lines. The assembled
kit has 889 script lines including reused code and inserted checks.
Scratch including replay reached 107,108 KiB at close. This is one
local Linux slice. The observer remains external and the host still
chooses the candidate. C.1 and production publication remain open.
