# Task 198 · Rust threshold design and implementation plan

2026-12-15 · Local specification work on main from `f730a97`.

The owner approved the [revised design](specs/solver-guided-reduction/design.md)
for bounded task generation. The [plan](specs/solver-guided-reduction/tasks.md)
has seven groups and 24 sequential subtasks. **The owner has yet to approve
the tasks.** Implementation remains closed. Review the plan before starting
1.1. No product code, release assets or experiment results changed.

## Decisions and evidence

Use one reviewed Rust observer selected by the agent. Rust verifies effects
and schedules the required check. Validate the existing local Z3 by version
and digest. One trusted writer owns the attempt that check, record and guard
must verify. The first installed Linux x64 package and workflow exclude
Python, including setup and fallback. Require the missed fault, protected
repair and 20 refusal cases from [R289](../docs/research/2026-12-15/14-threshold-transfer.md).
This is a future acceptance test. Only the research prototype has passed.

The [review notes](specs/solver-guided-reduction/research.md) explain the
integration boundaries. Broader search, language, installer and platform
qualification remain open. The roadmap and dated review now distinguish
the owner decision from the earlier prototype results.

## Verification

- Used OpenIDEA Kiro's design, review, status, task and verification rules
  from the local sibling checkout. Design and task graph review passed
  inline. The independent review in R289 applies to the prototype only.
- Normalized the ten requirement headings and acceptance wording for Kiro,
  retaining the original 32 criterion IDs, intent and legacy anchors.
  `kiro-cli check --feature solver-guided-reduction` passed with zero errors
  and warnings. The roadmap lacks a dependency-order section and the spec
  declares no vocabulary topics. Term and contradiction checks were skipped
  by the CLI. The design contains a manual contradictions review.
- `kiro-cli status solver-guided-reduction` reports tasks-generated, six
  components, 23 assigned paths and zero completed tasks. The graph has
  31 explicit dependencies with zero unknown. All 32 criteria appear in
  the design and task references. References to deferred criteria bound
  the claims of the qualification tests.
- The full Kiro code baseline measured 776 of 780 files, with 631 existing
  errors and four parse failures. The changed code check selected no code.
  The existing native budget command passed in a disposable Debian forky
  container. The existing debug binary required a newer libc than the
  Rust bookworm image provided. No new build, Dagger or hosted run.
- Preserved the 42 unrelated working paths with digest
  `0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2`.
  Main already contained 64 local commits ahead of origin. No push.
- Storage remained at 247 GiB free with the existing 429 MiB
  `~/.cache/lesscode` and 1.1 GiB `native/target` retained for reuse.
  No isolated build outputs or new experiment evidence remain.
