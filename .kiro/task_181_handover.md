# Task 181 · Rust record and guard on the protected reply pair

The two-iteration [research loop](specs/solver-guided-reduction/research-loop.md)
completed [R272](../docs/research/2026-12-14/31-declared-replay.md)
and [R273](../docs/research/2026-12-14/32-rust-reply-lifecycle.md).
Rust replay caught the consistent wrong request on [0]. Rust record
and guard matched the 16 paired outcomes and five tree controls on each
of two runs. A next-day replay broke the first build. The correction
passed both matrices, the date rollover and impossible-date controls on
a clean rebuild. Both audits and strict Git checks passed. Kiro changed
passed with four warnings. The pre-existing baseline remains red.

**Keep the gate at revise.** Read the
[gate review](specs/solver-guided-reduction/prototype-gate.md#rust-lifecycle-result--2026-12-14).
Next, test Rust ownership of selection and sealing on the same pair with
interruption and supersession controls. Keep the interpreter boundary
visible. Preserve ordinary checks and the revisions module contract.
Review was inline. No product edits, task approval, push or hosted run.
Unrelated worktree changes remain outside both task commits.

SG41 adds 82,756 bytes of retained archive evidence, 158,416 bytes
including SG40. Removed 1.7 GiB of batch scratch under ~/.cache/lesscode
after checking ownership, mounts, active users and retained copies.
The existing 403 MiB cache and 1.1 GiB native/target remain for reuse
with 247 GiB free. Clear context before the next task group.
