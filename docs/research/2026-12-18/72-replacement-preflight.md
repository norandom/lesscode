# R403 · Whole-replacement preflight stops before build

- Written and executed: 2026-12-18 UTC, 17:24–17:26 (read-only inventory)
- Status: stopped candidate at Stage 1; full feature gate remains revise
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/next-gate-bundle.md)
- Hypothesis: [R402 successor rule](71-additive-path-exit-review.md) and the finite bundle's Stage 1
- Type: preregistered preflight

## Decision

Stop this compact-receipt candidate before a build. The current design and
retained overlays do not identify a production implementation path that the
candidate can remove while preserving existing behavior. The proposed receipt
adds a reader and producer contract to the existing selection, comparison and
publication workflow. The whole replacement cannot meet a declared
smaller-and-simpler target on the evidence available. Stages 2–4 of this
candidate are ineligible under the bundle's stop rule. This does not reject the
five-language requirements or the positive compatibility results.

## Hypothesis and falsification

The successor to R402 would name exact old Lesscode code and manual transfer
that a shared mechanism would replace, including its new helpers, callers and
compatibility cost. Finding only additions, or naming code that must remain for
the approved legacy path, rejects Stage 1 before another producer build.

## Frozen inputs and method

Inspected production tree at `5fa8e4a401c5640a12bad3ae59f33b2379b9b63b`.
Unrelated working-tree changes under `.runs/` and
`docs/experiments/deconvolution/regenerator/` were not read or modified for
this result. Read the native module map, Python discovery and driver selector,
reviewed check, manifest, attempt, record, guard, comparison replay, CLI,
provisional file plan, R365, R393, R397, R400–R402 and the finite bundle. No
source edit, experiment, build or test ran. The prototype execution clock did
not start.

## Replacement inventory and results

| Existing ownership | Candidate addition or change | Concrete removal found? |
| --- | --- | --- |
| `native/src/scope/discovery.rs` reads Python roots, `.py` files and the Python pack; `native/src/adapters/driver/functions.rs` selects named functions in a pack; `native/src/cli_deconvolute.rs` dispatches discovery. | Shared component and language selection, binding and caller resolution would add cross-language paths and alter CLI callers. | No. Python discovery remains an approved legacy behavior. A generalized replacement has not been specified down to functions, callers or migration. |
| `native/src/step/reviewed_check.rs`, `attempt.rs` and `manifest.rs` select attempts, require review, publish evidence and write verdicts. `record.rs` validates a complete selected attempt; `guard.rs` judges committed or working verdicts. | R365 compact invocation validation plus R397/R401 partial production and reader dispatch would add helpers and changed check callers. | No. R365, R397 and R401 removed no prior product path. The current complete and legacy readers still have compatibility obligations. |
| `native/src/step/comparison_replay.rs` owns the bounded Rust threshold comparison and controls. | Independent cross-language observation and replay would require new adapters, workers and evidence validation. | No. The installed SG56 behavior must remain; the receipt trial does not replace its algorithm or controls. |
| `docs/agents.md`, `docs/driver.md` and `docs/steps.md` describe manual file review, plans and ordinary commands. | Automatic component selection and observed effects could reduce per-target manual transfer after implementation. | No measured deletion. The research trials still use supplied roots, observers or worker plugins; they have not removed this manual work from an ordinary original-distribution run. |

The `step` module map has no production `invocation.rs`, `observation.rs` or
`selection.rs` corresponding to the scratch receipt modules. The provisional
design's file plan itself labels proposed components and does not identify a
legacy owner to delete. R365's accepted compact evidence was 2,596 bytes larger
than v3; R365 + R397 + R401 added 91 and removed 5 scratch Rust lines, net +86.
R400's 312 matched historical record/guard decisions support compatibility,
not removal. R393's original-distribution partial lacks the complete invocation
and effects required for ordinary publication. These are measurements of the
old candidate, not an estimate of a new architecture.

## Limits and interpretation

This is a read-only ownership and cost preflight, not a proof that a unified
implementation cannot replace current code. It does not measure a redesigned
implementation or run original Python or JavaScript behavior. A prospective
deletion of Python-only discovery or Rust threshold code cannot be credited
while their approved compatibility behavior remains and no complete replacement
is specified. No new disk output or evidence binary was retained.

## Tool/spec consequence and next gate

Keep the gate at `revise`, design approval pending and `tasks.md` absent. A
different candidate needs a revised, bounded gate. Retain the selected compact
shape as feasibility input only. Do not treat this preflight as approval of
production work.

### Clarification · 2026-12-18 UTC, after owner correction

The project entered this spec with installed structural support for Python,
TypeScript, Java and Rust. The Stage 1 stop applies only to the proposed
whole-replacement candidate. It does not mean those four language paths are
unsupported, and their continued operation is a compatibility requirement.
The next provisional design may test the value of adding independent
JavaScript and a unified workflow while accounting for all added code and
manual work. This clarification does not reclassify R403 as a successful
prototype or grant a phase approval.

## COBESY check

The stop result and disproof are explicit. The table names each inspected
incumbent and the missing replacement. Positive earlier controls remain linked,
and the lack of a build or measured new replacement is visible.
