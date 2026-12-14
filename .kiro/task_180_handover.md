# Task 180 · Declared evidence and independent Rust replay

[R272](../docs/research/2026-12-14/31-declared-replay.md) removed the
SG38 success oracle on the protected reply pair. Both fresh checks passed.
Rust caught the consistent error at history [0] and the substituted query.
All 15 record and guard refusals, six malformed sets and five tree controls
held. The archived audit, strict Git check and replay passed. Changed Kiro
passed. The baseline has 631 errors and four parse failures.

The [loop](specs/solver-guided-reduction/research-loop.md) advances to
Task 181 on the same bundle. Keep the production gate at revise.
No push or production changes. The archive adds 75,660 bytes. The local
SG40 scratch under ~/.cache/lesscode/sg40-task180 and its archive and
verification siblings are owned by this batch. Reuse its locked Rust build
for SG41 and remove the disposable directories at batch completion.
