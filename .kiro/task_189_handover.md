# Tasks 188–189 · Scheduling the protected reply and CSV comparisons

Task 188 (d762959) [retained the reply obligation](../docs/research/2026-12-15/05-obligation-planning.md)
before solver preflight. The ordinary suite missed the guard fault.
The supplied criterion found 77 differences, the regression caught
the fault and the repair passed 399 histories. Record, repeat and
guard passed for the existing native outputs. The initial archive
failure and successful rerun are retained.

Task 189 [reused the same Rust binary](../docs/research/2026-12-15/06-csv-obligation.md)
on the Java observer. The JVM reproduced all eight known differences.
The extra write left the ordinary trace unchanged. An unreviewed tree
blocked the comparison on each target. Both need supplied profiles.

Start with [SG49](specs/solver-guided-reduction/research-loop.md#next-decision-after-sg48).
Freeze controls before execution. Test whether the selected plan can
supply the criterion without the historical declaration. Keep the same
source edits, reference and Python model. The [gate](specs/solver-guided-reduction/prototype-gate.md#csv-obligation--2026-12-15)
remains at revise. No production changes, task approval, push or hosted
CI run. Review was inline. The 42 unrelated changes remain outside the
commits. Kiro changed against 7101f70 measured two files with zero errors
or warnings. Shell and inline Python were outside that check. The full
baseline had 631 errors and four parse failures.

Verified both archives, nested SG43 checksums, all three Git bundles and
the offline Java audit. The archived receipts add 152,624 bytes. Kept
the frozen scheduler at ~/.cache/lesscode/sg47-evidence/schedule
(1,559,304 bytes) for exact replay. Removed task-owned scratch under
~/.cache/lesscode/sg47-task188 after evidence, ownership, mount and
open-file checks. Retained 404 MiB under ~/.cache/lesscode including
earlier evidence and 1.1 GiB in native/target for reuse. Free space
was 247 GiB. Clear context before starting the next task group.
