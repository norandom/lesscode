# R224 · Native binaries run without Python but Unix setup skips features

- Written 2026-12-13, Europe/Berlin. Executed 09:34:10–09:34:22 CET.
- Completed exploratory deployment check following [R223](01-solver-guided-reduction.md).
- [Spec §§6–7](../../../.kiro/specs/solver-guided-reduction/requirements.md)
  and [gate C](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md).

## Decision

Include skill installation and model configuration in the no-Python release
gate. Evaluate the hybrid scheduler as Rust libraries. No adoption decision.

## Hypothesis and falsification

If the shipped toolchain is self-contained, a clean host without Python
should install both binaries and all five skills and expose endpoint setup.
Any omitted feature falsifies that deployment claim.

## Frozen inputs and method

Used the [v2.5.1 assets](https://github.com/norandom/lesscode/releases/tag/v2.5.1)
verified in [task 124](../../../.kiro/task_124_handover.md) on Linux x64.
Ran an ephemeral ubuntu:24.04 container with networking disabled. Checked that
python, python3 and pip were absent from PATH. A curl substitute copied each
requested release file by basename from the read-only local release directory.
Ran the released install.sh with LESSCODE_WITH_MODEL=1, LESSCODE_WITH_KIRO=0
and default skills. Mounted native/src at b94d2a6 read-only. Ran both version
commands and deconvolute measure-scope for Rust with bound.rs, bound_target.rs
and solver.rs together under adapters/driver.

## Evidence and results

The first stub lost its destination argument during quoting. The corrected
stub passed the fifth curl argument unchanged. Both binaries reported their
versions (core 2.5.1 and model 0.1.0). Measurement returned 6,247 bytes.
The installer skipped skills and reported model setup unavailable.

## Limits and interpretation

This checks Linux installation and one static measurement only. Windows uses
PowerShell today. macOS shares the shell path and was not executed. No solver,
endpoint, Python project test, hybrid generator or reduction was exercised.

## Tool/spec consequence and next gate

Require the packaged workflow to pass without Python on all release platforms.
Compare a Rust [LibAFL observer](https://docs.rs/libafl/latest/libafl/observers/index.html)
against simpler controls. Keep the existing solver and mutation gates.

## COBESY check

One failed harness attempt, one successful installation with two missing
features, no inference about search quality.
