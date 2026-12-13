# Solver-guided reduction

Rust implements the engine. [Target coverage](targets.md) includes C, C++, Java, JavaScript, Python, Rust and TypeScript, individually and in mixed projects. No language is the default.

Complete the connection between the [corrective port](../../task_75_handover.md)
and an ordinary checked edit. An agent should be able to consolidate a scattered
rule, learn exactly which input breaks a faulty attempt, repair the edit and
show what was checked. The user supplies neither SMT-LIB nor a solver harness.

The [requirements](requirements.md) carry forward the existing contracts.
The [design proposal](design-proposal.md) describes where to connect them.
The [prototype gate](prototype-gate.md) separates three decisions.

1. Can Rust extract a faithful bounded model and use Z3 in the reduction loop?
2. Can mutating inputs find more reproducible differences per budget than
   generating fresh inputs or using solver witnesses alone?
3. Does a Rust crate improve on a small, explicit mutation strategy enough
   to justify the dependency?

A negative result on either generation question leaves solver integration viable.
See [R223](../../../docs/research/2026-12-13/01-solver-guided-reduction.md).

The [native deployment amendment](requirements.md#6-deploy-without-python)
covers installation as well as execution. [R224](../../../docs/research/2026-12-13/02-native-deployment.md)
documents the v2.5.1 gap. The gate now evaluates Rust LibAFL feedback with Z3.

[Agent routing and Windows verification](agent-routing.md) proposes model
and reasoning choices per change, escalation criteria and independent review.

See the [independent acceptance decisions](acceptance.md) for the evidence required from each experiment.
