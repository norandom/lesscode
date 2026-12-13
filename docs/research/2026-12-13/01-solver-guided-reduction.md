# R223 · Where could input mutation improve solver-guided reduction?

- Written 2026-12-13, Europe/Berlin. Execution interval for prototype trials is not-run.
- Status is exploratory screening only. No generator benchmark or crate installation.
- [Spec](../../../.kiro/specs/solver-guided-reduction/requirements.md) and [proposed protocol](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md).
- H223 follows [R152](../2026-11-18/18-bound-check-in-core.md) and [R154](../2026-11-18/20-reply-machine-one-place.md).

## Decision

Test mutation as a way to reach distinguishing histories sooner under a fixed
budget. Keep the full census when affordable. Evaluate a crate against direct
Rust edits before adding a dependency.

## Hypothesis and falsification

A valid prefix followed by an unusual combination of events may be expensive
to rediscover from scratch. Mutating a prefix that reaches a new state may
expose the difference. Early termination can also make many edits invisible.
Count executed prefixes, including the first divergent event. Reject the
benefit claim if mutation fails the paired comparison against fresh inputs
after identical solver work. Test mutation without solver guidance separately.

## Frozen inputs and method

Inspected Lesscode at `feb62de136329f269c3655578c0fdc4b900a9b97` and the
historical reply-cell change specified in the gate. The production manifest
already includes Rust parsing, language packs, JSON and hashing. No direct
dependency on the three candidates below. The native solver accepts supplied
terms. The ordinary step skill does not call it. Corrective [port decisions](../../../.kiro/corrective-tasks.md#L145)
also rule out hard-coding the historical subject in core.

| Candidate | Use in evaluation | Limitation to measure |
| --- | --- | --- |
| [mutatis](https://docs.rs/mutatis/latest/mutatis/) | First candidate for typed event values and structured mutations. Its [session API](https://docs.rs/mutatis/latest/mutatis/struct.Session.html) supports a seed. | Requires our own validity policy, prefix feedback, replay and accounting. |
| [proptest](https://docs.rs/proptest/latest/proptest/) | Alternative for fresh typed strategies and shrinking if direct generation becomes unwieldy. | Shrinking a discovered failure is a separate outcome from discovering it. |
| [LibAFL mutators](https://docs.rs/libafl/latest/libafl/mutators/index.html) | Revisit if scheduling several operators or richer feedback is necessary. | Evaluate extra integration, dependency and host build costs before bringing in a fuzzing framework. |

Pin versions, checksums and enabled features in an isolated Rust trial before
execution. Check licenses, stable toolchain and reproducibility on Windows,
Linux and macOS. No decision to use an in-process Z3 binding is implied.

## Evidence and results

R154's refusal fault changed 39 of 125 concrete records. For eight independent
uniform draws with replacement the probability of at least one hit on this
specific fault is `1 − (86/125)^8 ≈ 94.98%`. This is a calculation from prior
evidence. It assumes every draw can run. It gives little room to demonstrate
a large improvement on that fault. After exhaustive enumeration zero additional
in-domain histories remain. Neither observation estimates performance on rare
faults or the larger case.

## Limits and interpretation

The old program change is known and the harness is specimen-specific. The
125-case result cannot demonstrate automatic extraction. Counting edits to
unused suffixes or kill counts without replay would overstate benefit.

## Tool/spec consequence and next gate

Review the requirements and freeze the [gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md).
Require proof of actual solver invocation through the ordinary workflow.
Report negative mutation and crate results independently.

## COBESY check

One concrete prior result, a reproducible calculation, separate hypotheses
and a proposed falsifier. No measured improvement or adoption claim.
