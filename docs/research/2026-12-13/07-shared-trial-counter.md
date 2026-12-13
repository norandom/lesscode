# R229 · One trial counter preserves 1,366 reports and removes 35 tokens

- Written 2026-12-13, Europe/Berlin. Setup began 10:45 CET, execution
  approximately 10:47–10:50:43 CET. Linux x64, offline scripted calls.
- Completed bounded [SG4](../../../.kiro/specs/solver-guided-reduction/sg4.md)
  at 59c6a44 after [R228](06-target-relative-usefulness.md).

## Decision

The isolated [candidate](sg4/candidate.patch) meets the scoped objective.
The original measurement loop ran a second match on repair outcomes. Reuse
of TrialCounts::add removes it. Failed attempts drive the early stop. Only
after the loop do unstarted trials contribute to the public not-run count.
The guard module imports Counts from measure, so the change adds a dependency
back to guard. Review that coupling before any adoption. No product edit.

## Hypothesis and falsification

Any report, request or guard projection change rejects the candidate.
Changing the strict one-fifth stop to inclusive should stop the runner early.
A clean mismatch, missing witness or replay discrepancy invalidates this trial.

## Frozen inputs and method

Use the seven paths and commit in SG4. Export model, native and
.kiro/vocabulary.toml to /trial/src. Keep original model/src as /trial/original.
Apply the patch in a separate copy. Save measure.rs as /trial/candidate.rs.
For fault.rs change only above(observed.not_run, trials, NOT_RUN_AT_MOST)
to at_least with the same arguments. Save original model/tests/measure.rs
as /trial/orig-test.rs. Copy [census.rs](sg4/census.rs) to /trial.
In the Rust 1.98.1 bookworm container use cargo-nextest 0.9.152 and
CARGO_TARGET_DIR=/trial/target. Run the unmodified model suite with
`cargo nextest run --locked --manifest-path model/Cargo.toml --no-fail-fast`
then run [runs.sh](sg4/runs.sh) from /trial/src. The planted suite must
fail and the script records its result. No Python tool or live model call.

The Rust harness appended to a disposable copy uses actual measure,
with_repairs, guard conversion, JSON and line rendering. Four events encode
direct pass (0), repaired pass (1), two rejected replies (2) and failed
request (3). Enumerate all lengths zero to five and one empty set. Compare
complete JSON lines including requests, billing and both verdict modes.
[Checksums](sg4/sha256.txt) identify the recordings and solver inputs.

Run [size.sh](sg4/size.sh) with the verified v2.5.1 binary and the model
sources in /trial/metrics on Ubuntu 24.04. A bookworm attempt could not
load GLIBC_2.39. Kiro's first changed-file check lacked Git in Ubuntu.
Rerunning on the container with Git, the snapshot owner's UID and explicit
base SHA worked despite a weak glibc warning. Use a disposable git root with
the frozen model/src, spec metadata and rules. No project baseline created.

### Solver

Manually encoded the two counter transitions in [queries.rs](sg4/queries.rs).
In /trial, write observed.tsv by joining the original, candidate and fault
records by word in generation order. Skip the empty-set control. Columns
are the event word and, per arm, not_run, first_passed, passed and calls.
Compile with rustc --edition 2021. Run the generator and pass each SMT2 file
to pinned Z3 4.13.3 under a ten-second timeout. Write new.answer and
fault.answer. Run [replay.sh](sg4/replay.sh) from /trial/src.

## Evidence and results

- [Tests](sg4/results.txt) passed 124/124 on both clean versions. Two
  baseline runs and the candidate produced identical bytes for all 1,366
  cases. The mutant failed three existing tests and changed 700 reports.
- [Original](sg4/original.json) and [candidate](sg4/candidate.json) each
  reported 67 functions, 108 calls, 141 edges and 23 module hops. The
  inventory did not expose the new reverse module dependency. [Size](sg4/density.json)
  fell from 12,266 to 12,231 tokens, 0.2853% of the full scope. The native
  density policy still returns marginal. [Kiro](sg4/kiro.txt) found one
  fewer statement, six fewer code lines and no blocking regression.
  The existing lines-per-statement warning in Measured::lines remains.
- All 1,365 nonempty-task input words yielded UNSAT for a mismatch between
  observed counters and predictions across all three versions. The bounded
  [clean query result](sg4/new.answer) was UNSAT. The [fault witness](sg4/fault.answer)
  was 32203. Fresh [original](sg4/replay-original.jsonl) and corrected runs
  both reported two not run and five answered calls. The [fault](sg4/replay-fault.jsonl)
  reported five not run and zero answered calls. Both still said no verdict.

## Limits and interpretation

Integer formulas cover counters and stop decisions. They omit the actual
judge, strings, retry implementation, arbitrary task sets and endpoint effects.
The tests already caught this error. No advantage over existing tests is
established. Research files are excluded from product savings.

## Tool/spec consequence and next gate

Keep the overall gate at revise. Try a [bounded guard extraction](../../../.kiro/specs/solver-guided-reduction/sg5.md)
on the real loop with a separate rounding control.

## COBESY check

One real consolidation and one known planted divergence. The formulas and
fault were written by hand. No automatic extraction or adoption claim.
