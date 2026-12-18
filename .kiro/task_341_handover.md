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
a binary mismatch. Retain the logs and require a separate final run.
The [original worker](task_342_handover.md), [protected changes](task_343_handover.md)
and [reader](task_344_handover.md) checks ran independently during
verification. Keep groups B–D blocked under the approved plan.
