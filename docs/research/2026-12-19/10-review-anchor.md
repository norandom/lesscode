# R425 · A candidate cannot select its own observation policy

Written and executed 2026-12-19 CET, 13:32:51–13:35:50. Preregistered
[H-ULS-356](uls-review-anchor/protocol.md) at d1fe05e5 for
[Group C](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates),
6.1, 6.3, 8.2 and 8.3. Follows [R424](09-artifact-identity.md).

## Decision and hypothesis

Proceed with an operator-pinned full Git commit in the new workflow.
A declaration that substitutes its own trusted root would defeat this
mechanism even if a private attempt proves which check executed.
Require both approved plans and the intended refusal at every boundary
when a review is missing, replaced or no longer active.

## Method and evidence

Verify [SHA256SUMS](uls-review-anchor/SHA256SUMS).
The [recipe](uls-review-anchor/replay.sh) prepares e3f5593c and R424's
delta for a Rust 1.98.1 Linux container. The two archived MIT project
histories are local Git bundles. The first clone had no default HEAD.
Explicit main recovered the named histories. The first build addressed
the guard's parent module incorrectly. The second used the step module.
The first budget check found the added file unregistered. Registered
it under the existing limits and measured again with the same binary.
No CLI case was repeated. See [results](uls-review-anchor/results.tar.xz)
for calls, failed and final measurements, binary and source identities,
compiler diagnostics and the legacy test log.

## Results and limitations

Both original plans passed. Twelve plans, twelve checks and twelve
record requests refused with exit 3. Fourteen guards refused with exit
1. The [controls](uls-review-anchor/controls.py) assert the reason and
absence of a ledger after each command. A substituted base agreed with
its own changed tool and oracle. The independent pin rejected it.
Removing both declaration and policy from candidate and evidence still
required review. All thirteen unpinned guard and driver parity tests
passed. Of 175 registered sources 168 passed and seven retained earlier
dispositions. The kit adds 163 physical code lines plus five caller
lines and seven registration lines, well inside 350. No new dependency.

This is selection evidence. The test inherits the compiled R424
worker and projection checks. It does not execute project tests or
authorize a submitted observer to certify itself. Recheck real worker
capture, private attempt selection, retry, fresh clone and publication
on the production implementation. An operator must provide the pin
outside candidate-controlled project commands, including in CI.
