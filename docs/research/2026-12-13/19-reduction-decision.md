# R241 · Decide reductions from measured benefit and observed behavior

Written 2026-12-13 19:20 UTC. Owner clarification after
[R240](18-smt-checkout.md). Policy amendment only. No experiment ran.

## Decision

Independent registration is optional. This supersedes the proposed next
step in R240. Use the [reduction decision](../../../.kiro/specs/solver-guided-reduction/acceptance.md#reduction-decision)
when the candidate is smaller and simpler across the whole responsibility.
Require passing tests, fault injection and applicable solver checks with
no observed regression. Preserve the limits of the evidence.

## What SG13 established

[SG13](../../../.kiro/specs/solver-guided-reduction/sg13.md) used a fixture
to identify the expected attempt. The guard refused an older successful
bundle for the same source. The experiment did not compare ways of supplying
that expectation. It gives no reason to require a separate service.

[Requirement 5.1](../../../.kiro/specs/solver-guided-reduction/requirements.md#L83)
still rules out a result from another run. Under the [amended proposal](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#owner-decision-after-sg13),
a retry cannot inherit an earlier pass. Accepting A after requesting B
would violate that contract even if the source were identical.
The proposed workflow relies on the invoking step retaining the expected
run. SG13 did not test that integration.

## Consequence

Proceed to review the bounded design using the [existing evidence](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#sg13-and-owner-decision).
Preserve the recorded trial outcomes and phase approvals. No general
support, implementation or release decision follows from this amendment.
