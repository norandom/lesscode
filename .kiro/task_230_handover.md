# Task group 230 · Signer attempts inside pytest · 2026-12-17

The owner continued after [group 229](task_229_handover.md).
[R312](../docs/research/2026-12-17/04-python-signer-attempts.md)
closes one Python binding and effects decision at **revise**.

## Decision and evidence

- 6ded41e fixed the control set. cab37eb froze worker capture and
  the Rust comparison. e7b93eb fixed the additional same-class
  omission check. bc14e2a preserved the [archive and replay](../docs/research/2026-12-17/uls-receivers/README.md).
  043389c updated the evidence and provisional design.
- Seven suites yielded 310 matching test outcomes. Six traced suites
  supplied 84 signer entries in 66 selected loads. Both upstream
  fixtures called the same method twice with different settings.
  One attempt failed and the next succeeded. The added regression
  failed on the protected fault. The repair passed all 45 tests.
- Six planned adverse controls produced structured gaps. Two archive
  audits matched. The [additional check](../docs/research/2026-12-17/uls-receivers/omission.json)
  exposed a false report that the successful fallback went unused.
  The probe numbered observed instances without independently
  identifying the configured slot. Stop this comparison. The open
  overall verdict does not make that explanation valid.
- Kiro skills were unavailable. Foreground inline review covered
  class identity, inherited methods, settings, sequence, missing
  calls and cost. Kiro CLI status, check and graph reported zero
  errors, warnings or unresolved references. All 44 approved
  criteria are unchanged and mapped once. Zero guarded pairs.
  Verified checksums, links, source hashes and whitespace. No
  production changes, solver, mutation, Dagger or hosted run.
  Kept local because a push would publish 99 earlier commits.
  Preserved 42 unrelated paths.
- The disposable ~/.cache/lesscode/uls-receivers-230 held the
  fixtures, isolated build and replay. It measured 67,860 KiB
  during final checks. Used Cargo clean and removed the scratch
  after checking ownership, mounts, active users and archive.
  Retained the executable and checksum for replay under
  ~/.cache/lesscode/uls-receivers-230-evidence (6,880 KiB).
  Prior caches and evidence used 538,088 KiB. Reusable native/target
  remained at 1,286,924 KiB. Research gained 112 KiB. Home had
  247 GiB free and root 241 GiB.

## Next decision

Clear context before the next group. Resume on owner instruction
from the [phase record](specs/unified-language-support/spec.json),
[phase rules](specs/unified-language-support/agent-routing.md)
and [gate](specs/unified-language-support/prototype-gate.md#current-disposition).
Only requirements have approval. Review the remaining A–D questions.
Keep the configured choices, observed attempts and justified exclusions
separate. No automatic follow-on. A further study needs a changed
hypothesis or scope and explicit limits. All five language targets,
the crossing, migration and installed verification remain open.
