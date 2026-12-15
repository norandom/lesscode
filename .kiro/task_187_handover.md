# Tasks 185–187 · Shared verification and the ordinary edit

Task 185 (0bc1c41) tested one Rust verifier on the reply and Java CSV
evidence. [R277](../docs/research/2026-12-15/02-plan-driven-verification.md)
matched 148 paired decisions and left a calendar control open. Task 186
(03ce048) [isolated the executable](../docs/research/2026-12-15/03-isolated-calendar.md)
and passed the unchanged matrix and calendar probes. Java uses a fixture
ledger and supplied semantics.

Task 187 [returned to the protected edit](../docs/research/2026-12-15/04-discovery-to-repair.md).
Rust generated the run configuration for one conventional package.
Ordinary planning reproduced all seven rows. The supplied criterion
caught 77 differences despite green tests. The pin caught the fault
and the repair passed 399 histories. Native record, repeat and guard
accepted the clean repair without committing the plan or solver output.

Start with [SG47](specs/solver-guided-reduction/research-loop.md#next-decision-after-sg46).
Freeze the planning experiment and controls before execution. Preserve
the original fault and repair. Keep missing solver distinct from
unsupported semantics. The [gate](specs/solver-guided-reduction/prototype-gate.md#ordinary-reply-edit--2026-12-15)
remains at revise. No product code, approvals, push or hosted run.
Review was inline. The application run used the archived original
scorer. Its extracted checks passed on saved outputs.

Both archives passed extraction and checksum checks. Combined Kiro
changed measured five source files, zero errors and two warnings for
the repeated root definition in SG44's audit. The pre-existing full
baseline had 631 errors and four parse failures. Shell lacks measurement.
Unrelated working changes remain outside the commits.

Evidence growth was 331,972 bytes including both archives and the SG45
logs and digest list. Removed approximately 2 GiB of task-owned scratch
under ~/.cache/lesscode after ownership, mount, open-file and evidence
checks. Retained the existing 403 MiB cache and 1.1 GiB native/target
for reuse with 247 GiB free. Clear context before the next task group.
