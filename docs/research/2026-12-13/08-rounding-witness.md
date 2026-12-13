# R230 · Z3 identifies a two-trial fault that all 124 tests missed

- Written 2026-12-13 Europe/Berlin. Executed approximately 10:52–10:54:20 CET.
- Completed bounded [SG5](../../../.kiro/specs/solver-guided-reduction/sg5.md),
  preregistered in c86bdcb following [R229](07-shared-trial-counter.md).
  The fault was deliberately planted. No production bug is asserted.

## Decision

A stop guard derived from Rust source, embedded in a manually modeled loop,
produced a regression input that distinguished the planted version despite
a green existing suite. Retain the witness and test. Full workflow remains
**revise**. No production patch applied.

## Hypothesis and falsification

Rounding the one-fifth allowance upward admits an extra failed trial when
the scheduled count is small. A control detection by existing tests would
invalidate the missing-test claim. A clean divergence, inconsistent counters
or unreproducible witness would disqualify the model.

## Frozen inputs and method

Use [R229's isolated trees and toolchain](07-shared-trial-counter.md).
Create round.rs by replacing the candidate loop's above call with
`observed.not_run > trials.div_ceil(5)`. Keep the old comparison helper for
other uses. Copy this version to the disposable model/src/measure.rs. Run the
unmodified nextest suite first. Then append [the census](sg4/census.rs)
to the frozen measure test and run just sg4_census with SG4_OUT set to
/trial/round.jsonl. Create /trial/sg5 and run [observations.sh](sg5/observations.sh)
with argument sg5 in /trial using jq. A trial to mount only the host jq
binary into Ubuntu lacked its runtime. The host data transform reproduced
the recorded TSV digest. No user endpoint or credentials were used.

Build [lower.rs](sg5/lower.rs) as lower/src/main.rs in /trial with the
[manifest](sg5/Cargo.toml.example) and [lock](sg5/Cargo.lock.example)
copied without the .example suffix. In the Rust container run
`cargo run --locked --offline --manifest-path lower/Cargo.toml` from /trial.
The visitor reads the if condition, validates the stop action and the exact
above helper, reads the threshold tuple and translates the supported
comparisons. It rejects the unsupported method and altered helper controls.
[Extracted predicates](sg5/lower.out) use MISS for failures so far.

Place the generated guards.txt in /trial/sg5. In that directory apply
[the change](sg5/queries.patch) to a copy of [queries.rs](sg4/queries.rs).
Compile and run the Rust generator there. Execute [solve.sh](sg5/solve.sh)
in the same directory with Debian trixie and the pinned Z3 from SG4.
It checks the clean pair and then increasing fault lengths. All queries
are limited to ten seconds. The solver receives the symbolic transitions
alone for witness search. The observed table is used for separate mismatch
checks. Place [pin.rs](sg5/pin.rs) in /trial and run the witness-specific
[replay](sg5/sg5-replay.sh) from /trial/src. The test was written by hand
after receiving the solver's answer.

## Evidence and results

- [Existing tests](sg5/results.txt) passed 124 of 124 with the fault present.
  Of 1,366 reports, 180 changed. Model versus runtime mismatch checks were
  UNSAT on 1,365 histories across all three versions. Empty tasks were
  checked concretely only. See [hashes](sg5/sha256.txt).
- [Clean pair](sg5/clean.answer) and [length one](sg5/n1.answer) returned
  UNSAT. The [first witness](sg5/witness.txt) used two events, 3 then 2.
  Values beyond n are unused. The first request fails. The second trial
  would reject two replies if started. A single failure out of two already
  exceeds one fifth, so it must never start.
- [Original](sg5/original.jsonl) and corrected versions made one request,
  received no replies and counted both trials as not run. The [fault](sg5/round.jsonl)
  made three requests and charged two replies (14 scripted output tokens).
  Both versions printed the same overall verdict. Checking only that label
  misses the divergence.
- The new test failed on the mutant and passed on both clean versions.
  Restoring the shared candidate with this test and without the research
  census passed 125 of 125.

## Limits and interpretation

This is a fixed Rust AST subset with known binding names and manually supplied
state updates. No general name resolution, automatic source-to-runner linkage
or full-model extraction. Both the exhaustive census and Z3 exposed the
fault. No comparative efficiency claim follows. The test does not measure
LibAFL or Windows behavior.

## Tool/spec consequence and next gate

Keep the source stop predicates and concrete request trace as regression
controls for a broader extraction trial. Check counter updates and caller
bindings from source, then demonstrate the same refusal and repair through
the ordinary step path. Review the guard-to-measure dependency before adoption.

## COBESY check

One real loop, one known fault surviving the old suite, a shortest-length
replayed witness and a new distinguishing test. Scope and manual steps
remain explicit.
