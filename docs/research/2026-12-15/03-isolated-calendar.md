# R278 · The shared verifier passed the isolated calendar test

**Return to the ordinary edit.** [R277](02-plan-driven-verification.md)
left three calendar observations open. The same Rust verifier passed all
three under executable isolation. No phase or target approval follows.
See [the gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#isolated-replication--2026-12-15).

Written 2026-12-15 at 08:05 CET. Ran 08:05:00–08:05:09 CET on
0bc1c41. Completed exploratory replication for §5. The
[SG45 protocol](sg45/protocol.md) froze ten minutes and zero repairs.

## Hypothesis and falsification

If the selected binary is the only one available, unmodified SG41 probes
must fail when it is absent and match every expected outcome when it
is present. Any unexpected result or digest change stops the experiment.

## Frozen inputs and method

[Run](sg45/run.sh) after SG44 with the same TRIAL. Two separate offline
container mounts isolate the original scripts from the legacy executable.
[Input digests](sg45/harness.sha256) bind SG40, SG42 and the unmodified
scripts. The contract, locked binary, original target, licensing and
measurement scope are unchanged from R277. No new target build or solver
query. Each decision retained its 30-second limit.

## Evidence and results

The [absence control](sg45/absent.log) gave three exit codes of 127 and
failed the script as required. Trailing spaces were stripped from this
log. [The isolated run](sg45/isolated.log) verified the SG44 binary
digest before and after the probes. The full matrix matched. Record
on the next day preserved bytes, committed guard accepted and the
impossible date 2026-02-29 was refused without a write. No repairs.

This resolves the missing control independently. R277's historical
calendar output stays excluded. The earliest manual dependency in
[the original workflow](../2026-12-14/sg38/start.sh) is the handwritten
file inventory, function filter and test command before step plan.
Test discovery there with a named function, then replay both the
missed fault and the protected repair. Automatic SMT scheduling,
lowering and ordinary ledger enforcement are separate open claims.
