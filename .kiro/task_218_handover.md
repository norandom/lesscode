# Task 218 · Unified language support Group B · 2026-12-16

The owner requested the whole group after [217](task_217_handover.md).
B1–B4 are complete as feasibility experiments. The
[gate remains revise](specs/unified-language-support/prototype-gate.md#group-b-disposition--2026-12-16).
Requirements 9.6 and 9.7 remain open on every target. Only requirements
are approved. No production changes, dependencies, tasks or release claims.

## Evidence and decisions

- 8231210 recorded the prior handover. 03f86ea froze the inputs and
  [protocol](../docs/research/2026-12-16/uls-b/protocol.md). afe773f
  recorded 15 native probes. 1614f35 recorded 47 isolated command
  batches. aeb8a21 recorded [R300](../docs/research/2026-12-16/11-bindings-and-effects.md),
  the [replay kit](../docs/research/2026-12-16/uls-b/README.md) and Kiro disposition.
- Five A scopes matched exactly. Four new scopes failed to choose
  bindings or omitted the call. JS remains unsupported. Python still
  requires review. Six omitted writes preserved the error but changed
  subsequent state. Each expanded dispatch reproduced the sample then
  gave a different outcome. The 21 traced and plain stdout pairs
  agreed. The harness supplied the tests of these observations. Native
  commands did not prove a dispatch-specific refusal. No project suites,
  step checks, solvers, Dagger or hosted validation ran.
- Replay matched the TSV, rejected one substituted outcome and regenerated
  710 input hashes. All 21 kit checksums, 46 added links and whitespace
  checks passed. Kiro skills were unavailable. Foreground review covered
  the provisional design, scope and outcome claims, manual interventions
  and remaining gaps. Kiro status and check passed with 44 criteria and
  zero warnings or errors. No guarded pairs were checked. No independent
  review. Local main is 31 commits ahead, unpushed. No staged files.
  The original 42 unrelated paths retained their hashes.
- Removed the idle owned scratch ~/.cache/lesscode/uls-b (445,132 KiB
  at cleanup) after checking ownership, open files and Docker mounts.
  No new retained build cache. ~/.cache/lesscode remains 523,316 KiB
  including 36,500 KiB for the frozen Group A core and logs. Kept
  native/target at 1,286,924 KiB for reuse. The new committed evidence
  kit is 464 KiB. Free space was 247 GiB home and 241 GiB root.

## Next group

Start from R300 and the revised B question. Trace what the current
consumer can retain before considering new machinery. Freeze a bounded
test of located bindings, ordered effects and unresolved choices with
no per-edit translation. Preserve all six omissions, the five divergent
providers, A's failing barrel and the distinct JS selection. Include
Python aliasing and TS type erasure. Keep Group C, the separate
experiment stream and the later C and C++ extension deferred.
Clear context before starting the next group.
