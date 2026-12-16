# Task 223 · Executed tests and modules · 2026-12-16

The owner continued from [222](task_222_handover.md). E1–E5 finish
the bounded study of the TypeScript worker outputs and the real uuid
command. The [gate](specs/unified-language-support/prototype-gate.md#executed-tests-and-modules--2026-12-16)
remains **revise**. Only requirements are approved.

## Work and evidence

- 4f3829a recorded the prior handover. cc02f85 set the limits.
  7c83bb9 froze the protocol before execution. 549d451 documented
  the first missed distinction. ed3396e preserved and audited the
  [evidence](../docs/research/2026-12-16/uls-execution/README.md).
  e8f9834 recorded [R305](../docs/research/2026-12-16/16-executed-tests-and-modules.md)
  and updated the spec.
- The same TypeScript revision produced byte-identical verdicts for
  ten and twenty passes. A second path with identical contents ran
  in both candidate workers. The stale regression caused refusal.
  Removing it restored acceptance with the fault still present.
  No record or guard. The first audit incorrectly expected an empty
  mutation list on the void run. It retained 20 reused rows and zero
  fresh worker mutations. The earlier failed assertion is archived.
- The external loader and V8 audit covered 64 suite launches and
  eight observed CLI invocations. Changing the compiled handler bytes
  preserved the result and all 18 paths. Withholding it left the
  launcher loaded without observed evaluation. A withdrawn coverage
  file and a substituted handler digest both failed the offline audit.
  A fresh archive extraction reproduced the original result.
- Kiro skills unavailable. Foreground inline review included worker
  reuse, actual test sets and loading versus execution. Kiro CLI
  status and check passed with 44 criteria and zero guarded pairs.
  Checked whitespace, 59 links including seven anchors, 275 inputs,
  five tools, 15 kit files and 42 unchanged unrelated paths.
  Local main is 58 commits ahead. Nothing staged. No production edit,
  solver run, push, Dagger or hosted validation.
- After checking ownership, Docker mounts and open files, removed
  ~/.cache/lesscode/uls-execution. The committed kit adds 444 KiB.
  Existing frozen evidence and caches remain at 531,152 KiB in
  ~/.cache/lesscode. Retained native/target at 1,286,924 KiB for
  reuse. Free space was 247 GiB on home and 241 GiB on root.

## Next question

Clear context before the next group. If directed to continue, start
from R305 and the gate. Compare clean output builds and a source-derived
test list. Freeze both stale cases, a legitimate added test, a missing
required output, restoration and independent execution checks. A silent
omission must block that approach. Keep production tasks, dependencies,
other language qualification and the deferred experiment stream open.
