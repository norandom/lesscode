# Task 174 · Released two-sided compiler criterion

[R267](../docs/research/2026-12-14/26-released-compiler-criterion.md) qualified the declared compiler criterion through released Linux plan, check, record and guard. The clean reduction passed all eight checks (1,222 to 1,109 scoped tokens). An unsupported reader passed seven ordinary checks and failed at the declared criterion. Guard accepted in a fresh clone and refused candidate-only and base-only changes. Direct criterion controls separately refused a non-equivalent writer, changed baseline closure, dirty worker and changed pinned input. Verification reproduced both solver answers from the archived MIR.

The [spec gate](specs/solver-guided-reduction/prototype-gate.md) remains **revise**. The next open capability is automatic selection and provisioning of the two-sided compiler criterion by an installed tool. The criterion currently needs Python, the frozen compiler and an external harness. This task ran on Linux x86-64 and is committed on local main.

The [receipts](../docs/research/2026-12-14/sg35/receipts.tar.xz) add 23,040 bytes, SHA-256 `db3655157f0f515efdf55b22c2a1924adf81835138ddba0166628d938b18f8c6`. The scratch specimen, worktrees, proof target and check workspaces occupied 544 MiB and were removed after verification. The existing lesscode cache and native Cargo target retain their previous uses.
