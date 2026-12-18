# Group 341 · Five structural paths · 2026-12-18

The owner approved tree-sitter-javascript 0.25.0 via ast-grep-language
after [the hosted control](task_340_handover.md). Recorded in 12750743.
[Scope, review and evidence](specs/unified-language-support/verification/group-a.md)
cover 1.1 at 117a5d34, 1.2 at cf73c534 and 1.3 at 9f35eaba with review
fixes through 4f8f4934. Kiro skills were unavailable. Used the approved
spec, inline review, cargo-nextest and local Kiro checks. No subagents.

The structural changes keep four existing drivers, Python v1 and
16 historical outputs intact. Reviewed discovery now finds the original
Python and JavaScript test calls. The Python receipt is truncated.
Installed release claims and runtime bindings remain separate.
The owner authorized only the earlier isolated hosted candidate.
Production stays on local main. No release, merge or production push.

The first Dagger runs on successive revisions overlapped on a shared
Cargo target. The original SG56 publication test correctly rejected
a binary mismatch. [Full verification](specs/unified-language-support/verification/linux.json)
passed at 4f8f4934 and again with exclusive use of the target at
66784313. The installed binaries matched. All 25 checks and the
aggregate exit passed, including 754 native and 124 model tests,
two SG56 committed guards and 20 publication refusals. The native
suite skipped 31 under its configuration. Group A is complete.
The [original worker](task_342_handover.md), [protected changes](task_343_handover.md)
and [reader](task_344_handover.md) checks ran independently during
verification. Keep groups B–D blocked under the approved plan.

Kiro status, check, graph and the independent mapping check account
for all 44 criteria exactly once across the 12 children. B needs the
selected producer itself to refuse missing effects and retain
unresolved alternatives. C depends on that producer and actual
protected attempts. D needs capable readers and integrated delivery.
No new dependency or task approval is pending.

Home free space went from 232 to 229 GiB. Docker retained 229 GiB
free. The shared native/target went from 11,485,932 to 14,600,156
KiB and stays for reuse. The shared Dagger engine held 16,014,500
KiB at exit. No shared caches were cleaned. Removed the 834,008 KiB
uls-group-a.iGHpEi under ~/.cache/lesscode after ownership, mount
and process checks. The cache went from 1,778,716 to 1,868,140 KiB.
The 89,424 KiB growth is retained evidence at uls-341-evidence,
including the pre-A and post-A reader binaries, compressed exports,
focused logs and checksums. Unrelated working files were preserved.
