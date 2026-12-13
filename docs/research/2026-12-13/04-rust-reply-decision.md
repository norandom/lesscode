# R226 · Z3 distinguishes one missing refusal guard in compiled Rust fragments

- Written 2026-12-13. Executed 09:54:23–09:54:42 CET.
- Completed isolated feasibility probe following [R225](03-reply-scope.md).
  [SG2](../../../.kiro/specs/solver-guided-reduction/sg2.md) at ecce15b.
  Overall gate remains **revise**.

## Decision

Source-derived predicates and native Z3 agreed with the six observations
per arm on this one guard. Retain the witness as a regression example.
The result gives no evidence that a complete reduction invokes the solver.

## Hypothesis and falsification

A missing refusal check should change exactly one combination of delivered
stop and Boolean judge response. A clean difference, wrong prediction,
missed planted edit or failed fresh replay would reject the probe.

## Frozen inputs and method

[Inputs and solver hashes](../../../.kiro/specs/solver-guided-reduction/sg1-inputs.txt).
The first two commits supply the adapter. On Linux x64, export each file
under its seven-character revision directory, preserving its repository path.
Extract the two pinned Debian trixie packages with dpkg-deb -x into z3/
and set LD_LIBRARY_PATH to z3/usr/lib/x86_64-linux-gnu under the work directory.
Use rustc 1.93.0 from ghcr.io/rust-cross/cargo-zigbuild at digest
`sha256:3abe26afb5537ea225c223c6790c1bf056271ef51ea52d2c4e343c569c8f129a`.
In the disposable directory compile [probe.rs](sg2/probe.rs) with
`rustc --edition 2021 probe.rs -o probe` and run `./probe`. The PATH supplied
Rust tools, ld, cc, as and timeout. Neither python nor python3 was on PATH.
The execution container had no network. Run only on the two trusted blobs.
This standalone probe compiles source fragments and invokes them as programs.

The initial formatter invocation failed because the container lacked rustfmt.
The probe ran after removing that formatting step and again after formatting
outside the container. Both runs yielded the same observations.

## Evidence and results

[Run log](sg2/run.txt), [clean query](sg2/same.smt2) and
[planted query](sg2/counterexample.smt2). Each per-cell mismatch query
returned UNSAT. The clean pair returned UNSAT. The planted edit returned
SAT with stop 2 (Refused) and judge true. Fresh executions gave false,
false and true respectively. A shared always-success prediction disagreed
with five observations per clean arm. The guarded-pattern control was refused.

## Limits and interpretation

The Rust probe reads the two match expressions using a hand-built recognizer
specific to the frozen syntax. It compiles those bodies with stubbed helpers
and assumes a correctly populated cell. It does not derive data flow, model
the judge, compare full records or exercise the retry loop. Full enumeration
also found the discrepancy. No search advantage, automatic extraction across
languages, LibAFL result, Windows result or reduction acceptance is claimed.

## Tool/spec consequence and next gate

Keep the original production criteria. Before another end-to-end attempt,
freeze a distinct real consolidation with a credible whole-scope saving.
Test the missing handoff using the full adapter, including a stale-cell
control. Do not reuse the synthetic judge as the real application's oracle.

## COBESY check

One prediction and two adverse modeling controls on six input combinations.
The earlier compression miss and the absence of an installed workflow stand.
