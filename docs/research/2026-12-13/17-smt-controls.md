# R239 · Freeze the checkout test before changing the guard

Written 2026-12-13 18:56 UTC. Preregistered, execution pending.
[SG13](../../../.kiro/specs/solver-guided-reduction/sg13.md) follows
[R238](16-smt-contract.md) for [requirements 1–3 and 5.1](../../../.kiro/specs/solver-guided-reduction/requirements.md).

## Decision and disproof

Keep **revise**. Test whether a verifier can accept the direct evidence
child of the checked repair from committed objects and an external
registration alone. A false refusal on the clean checkout, acceptance
of altered evidence, execution of checkout code or an unintended ledger
write defeats the claim. An unavailable verifier leaves it unresolved.

A receipt swap can fail on a file hash alone. Replacing the complete
bundle with another successful attempt at the same commit also tests
whether the verifier consults the external selection. Record must bind
the bytes it validated even when the file changes before append.

## Frozen inputs and limits

Use the MIT repository at a6c508621e5d9d7a7b71f16e5dd79648c09e21c2
and [R237](15-native-step-smt.md) for setup and tool pins. The 24 existing
modified evidence files remain outside the experiment. Their sorted Git
status path list piped through per-file sha256sum and then sha256sum gave
`742c9824b3a4c5e498aeec5d904877cf4548ae561d57db4067a7e937c0def38c`.
Exclude local handovers. SG13 fixes the arms, budgets, controls and outputs.
Archive the new evaluator and its digest before executing any case.

No SG13 results yet. The [old controls](sg12/controls.sh) rely on local
files. The next disposable prototype must generate fresh artifacts and
exercise [record](../../../native/src/step/record.rs) and
[guard](../../../native/src/step/guard.rs) through their native commands.
The fixture tests consumption of trusted data. Its provisioning in CI
remains open. No new extraction, fidelity, compression or adoption claim.
