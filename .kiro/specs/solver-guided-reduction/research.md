# SG56 design decisions

## Summary

On 2026-12-15 the owner chose bounded integration after reviewing
[Task 197](../../task_197_handover.md). This is an integration review of
existing evidence at `f730a97`. No new experiment or product result is
claimed. The [design](design.md) defines the first qualification target.

## Research log

| Question | Existing evidence | Consequence |
| --- | --- | --- |
| What can the engine derive? | [R289](../../../docs/research/2026-12-15/14-threshold-transfer.md) separates expression lowering from the supplied projection, fixed callers and scripted observations. | Keep project-specific semantics outside the neutral driver. Qualify only the reviewed contract. |
| Where does native checking fall short? | [Bound driver](../../../native/src/adapters/driver/bound.rs) compares predicted differences. [Step check](../../../native/src/step/check.rs) can stop before ordinary execution. | Compare each prediction to its own executable. Preserve model gaps even alongside an ordinary refusal. |
| Can the existing ledger prove the run? | [Record](../../../native/src/step/record.rs) calls standing and rereads the verdict. [Guard](../../../native/src/step/guard.rs) checks revision freshness. The [research publisher](../../../docs/research/2026-12-15/sg56/publish.py) relies on a separate selected run. | Validate one snapshot against a trusted expected attempt. Test same-commit substitution and interruption. |
| Which code can ship? | [Unix installation](../../../scripts/install.sh) and [release assembly](../../../.github/workflows/release.yml) reference Python helpers. [Solver](../../../native/src/adapters/driver/solver.rs) already pins bytes and obtains the executable version. | Rust verifies the version as well as the digest. Stage a local validation package with neither helper. Keep full release qualification open. |

## Architecture pattern evaluation

Extend the step commands and the Rust adapter. One typed obligation
connects coverage, replay and the result to the selected run. A separate
service adds no coverage for the trusted single-writer assumption. A
standalone criterion leaves publication dependent on the research wrapper.
Automatic observer synthesis changes the tested assumptions.

## Design decisions

Use native Rust, existing locked libraries, full enumeration and the pinned
external Z3 executable. Keep the research Python and shell orchestration as
historical evidence. Reproduce the adverse cases in Rust. Use no new
production dependency. Preserve the broader [search design](design.md#exploration-and-checking)
and [target matrix](targets.md) for separate gates.

## Risks and mitigations

- A changed surrounding effect can invalidate a correct expression model.
  Withhold the query and retain any observed difference.
- A retry of identical source can look current. Replace the active selection
  before execution and verify it independently of the submitted bundle.
- A package can appear native while setup still uses Python. Inspect its
  contents and process evidence with Python absent during installation and use.

## Review

The inline design review found the bounded workflow suitable for task
planning. It traced the [32 criteria](requirements.md) through the file plan,
the source and observation contracts, and the publication checks. The
existing [group review](research-loop.md#group-review-after-sg56) supplies
independent prototype evidence only. New acceptance and release decisions
require fresh evidence.

Lesscode discovery supplied the component survey. OpenIDEA Kiro's extension
discovery, synthesis and design review rules guided the dependency, boundary
and traceability checks. The owner retains phase approval.
