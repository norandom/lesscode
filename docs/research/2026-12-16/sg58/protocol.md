# SG58 · Can ordinary planning expose the two known gaps in terminal colour tests?

Frozen 2026-12-16 before the first plan. Follow [R291](../02-independent-palette.md)
and [requirement 4.1](../../../../.kiro/specs/solver-guided-reduction/requirements.md#4-evaluate-mutation-of-inputs).
This is a disclosed diagnostic of **source faults**. No input search,
blind score, solver, release or production change. Inline review.

## Prediction and decision

For the Rust library colored 3.1.1, test whether ordinary Lesscode
planning can reveal either missing assertion on the original code.
Require at least one generated mutant that survives the original suite
and reproduces the corresponding wrong public result. Compare full
mutated file digests with both archived controls. Also inspect every
other survivor for the same observations. A different edit counts only
with a replayed witness. No survivor means no exposure. Repeat on the
refactoring separately. Never pool the two versions.

| Disclosed case | Call with COLORTERM absent | Correct | Wrong |
| --- | --- | --- | --- |
| code | BrightCyan foreground | 96 | 95 |
| red | TrueColor(103, 0, 0) foreground | 31 | 30 |

After sealing both plans, independently ask whether the ordinary step
check accepts the refactoring with each fault. Check the clean edit and
each single fault with the original suite and again with the shared
R291 regression test registered on both sides. A clean rejection needs
investigation. A faulty acceptance refutes reliance on this suite and
plan for that case. Credit protection only for a failing test that
reports the expected discrepancy. Do not record or publish a faulty step.

## Inputs and bounds

Use the [SG57 archive](../sg57/receipts.tar.xz), MPL-2.0, SHA-256
`cf6cfd87330f2f3b48bd9adf6c5646c5e5c2f20c3fd7fdd45480640fb1448337`.
Restore 67d9f75 and substitute only fd4656d's src/color.rs for the
second plan. Include all six linked modules and the original 155 tests.
Reuse base-config and step-config with only the source roots changed.
This selects both conversion methods, their helpers and compute_style.
No annotations, supplied mutants, extra tests or patch files in the
planner container. Use the same frozen core and nextest hashes as R291,
Rust 1.98.1 on Linux x64, offline Cargo, default features, one worker
and fresh work per run. Require clean opening and closing baselines,
no reuse, no invalid or unjudged outcomes and matching inputs.

Only after planning, restore the archived edit-code and edit-red
patches and test. Reuse step.json with the appropriate base revision.
Hold all settings fixed. Stop on drift, missing evidence, unstable
baselines or a budget breach. Allow 25 minutes from the first plan,
600 seconds per command, 5 GiB scratch, two plans and six completed
checks. Retain setup failures. No changes to the library under study
outside disposable copies. No new size or general efficacy claim.
