# What the trials showed

[Documentation](../README.md) · [Measured reductions](../results.md) · [Research log by date](../research/README.md)

## Can I trust a proposed edit?

A TypeScript rewrite passed the project's tests, but the tests missed
seven planted faults after the rewrite and one before it. The team
added nine tests and tried the same edit again. The tests now missed
one fault and the step passed.

[![TypeScript example showing the refused edit, nine added tests and accepted retry](../figures/checked-step-example.svg)](../research/2026-11-11/19-refused-pinned-accepted.md)

- [Read the refusal and repair](../research/2026-11-11/19-refused-pinned-accepted.md) or [see the illustrated example](https://norandom.github.io/lesscode/#example).
- [Compare three accepted steps](../research/2026-11-11/18-three-real-steps.md) in Rust, Java and TypeScript.
- [Inspect the controls](../research/2026-11-11/01-specimen-controls-rerun-through-driver.md) to see the difference between hand-picked faults and faults caught by a project's own tests.

## How much did the code shrink?

The [five comparisons](../results.md) measured 5.6% to 18.8% fewer
syntax tree leaves. In the Rust example a 40.2% drop in lines amounted
to a 7.0% drop in leaves. Use the same unit and include every changed
caller and helper when comparing your own code.

| Question | Evidence |
| --- | --- |
| How were the counts derived? | [Original comparisons](../research/2026-11-09/11-multi-language-deconvolution-synthesis.md), [syntax counts](../research/2026-11-11/13-density-by-syntax-specimens-restated.md) and [five JSON receipts](../experiments/annotation-driver/results/density-v2/) |
| Can I reproduce one? | [Run the Rust comparison](../cli-examples.md#1-measure-the-reduction) |
| When was sharing code worthwhile? | [Proxy routing](../experiments/proxy-routing-trial/README.md) removed 16 of 190 statements. All 1,172 tests passed. |
| When did the team keep the original? | [CSV projection](../experiments/facdrone-csv-trial/README.md) saved three lines and introduced another helper. |
| Can simpler state take more code? | [SharedFrame](../research/2026-11-23/10-shared-frame-rework.md) reduced writable combinations from 16 to 6 while adding 57 syntax tree leaves. |

## Which cases did the release cover?

The [3.0 verification record](../../.kiro/specs/unified-language-support/verification/release/README.md)
covers one reviewed behavior per language and a JavaScript-to-TypeScript
integration. It tests discovery, missed faults, repairs and replay.
It supplies no project-wide reduction estimate. Check [support by command](../support.md#support-by-command)
before applying a result to another framework.

## Inspect the underlying work

These reports describe the code, inputs and limitations at the time of each trial.

| Topic | Records |
| --- | --- |
| Driver behavior | [Feasibility](../reports/agnostic-driver-feasibility.md), [five scopes](../research/2026-11-10/19-native-driver-batches-on-gate-scopes.md) and [language pack variability](../reports/slice-b-drift-hardening.md) |
| Adoption | [Local measurements](../experiments/local-adoption/README.md), [self-application](../research/2026-11-09/12-dogfood-self-application-synthesis.md) and [adopter trial](../research/2026-11-10/01-released-binary-adopter-dogfood.md) |
| Paired comparisons | [Native procedure](../reports/native-core-readiness.md), [receipt](native-core-readiness/receipt.json), [ATS](../experiments/native-replay/ats-run/results.md), [NPU](../experiments/native-replay/npu-run/results.md) and [TypeScript](../experiments/native-replay/typescript-run/results.md) |
| Python change in Lesscode | [Trial and review](../experiments/native-self-apply/trial/record.md) and [adopted change](../experiments/native-self-apply/trial/adoption.json) |
| Finding scattered state | [First case](../research/2026-11-18/22-find-step-reply-machine.md), [failure on another repository](../research/2026-11-18/23-finder-on-mmhmem.md) and [revised approach](../research/2026-11-18/24-finder-follows-names.md) |
| Capability scope | [Readiness criteria](../../.kiro/specs/capability-compression-core/readiness.md), [coverage](../../.kiro/specs/capability-compression-core/requirement-coverage.md) and [hypothesis history](../research/README.md#hypothesis-lineage) |
| Research directions | [Constraint modeling](../../.kiro/specs/constraint-guided-compression/research.md), [symbolic execution tools](../symbolic-execution-tooling.md) and [roadmap](../../.kiro/steering/roadmap.md) |
