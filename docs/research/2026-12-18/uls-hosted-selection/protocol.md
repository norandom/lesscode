# H-ULS-339 · Hosted verification of the selection candidate

Frozen 2026-12-18 CET before publication. Owner instruction to proceed
with the isolated verification branch and Native core correctness.
Use [R407](../76-selection-budgets.md) unchanged. This independent
hosted qualification tests [A and migration](../../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates).
Both bounded local Dagger runs are closed. Do not retry them.

Use only verify/uls-r407-20261218 from hosted main 177b3003167b8f7b12360c12fde2a9c88c20787d.
The candidate b7a897bc75fb4ff0823e0fdce41fc4fb8d24cb3d has one parent.
Match R407's nine-file diff on 85261a25 plus the exact filtered
CI inputs. Require no change to workflows, checks or limits. Use
one dispatch and the existing job timeouts of 15 minutes for step
guard and 30 minutes per native runner. Inspect all six conclusions
and the exported evidence, including SG56 repair, publication and
the required refusal counts. No test reruns on a negative outcome.
Allow one transport recovery if no run was created. Cap downloaded
artifacts at 2 GiB and keep generated files in the group's disposable
directory. Record any missing platform, altered input or failure.
Only the tested candidate can gain platform evidence. No merge,
production dependency adoption or release is authorized.
