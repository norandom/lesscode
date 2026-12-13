# R231 · The counters agree while a request still differs

- Written 2026-12-13 Europe/Berlin. Setup from 10:57 CET. Execution from
  approximately 10:59 to 11:02:51 CET. Exploratory Linux x64 prototype.
- [SG6](../../../.kiro/specs/solver-guided-reduction/sg6.md) after
  [R230](08-rounding-witness.md). Partial result. Revise the modeled boundary.

## Decision

Rust can recover the trial updates from both the original loop and the
separate helper in the frozen sources. The released command consumes the
generated targets. Counter equality alone misses 45 of 180 real report
changes from the planted rounding fault. Keep this failure visible.

## Hypothesis and falsification

Every extracted result must match independent execution, including the
first-pass helper mutation and a renamed binding. A concrete difference
invisible to the projection invalidates any whole-report conclusion.

## Frozen inputs and method

Reuse SG4's snapshot with model, native and .kiro/vocabulary.toml under
/trial/src. Copy the frozen model/tests/measure.rs to /trial/orig-test.rs.
Use the research date directory at /trial/day. In Rust 1.98.1 bookworm,
cargo-nextest 0.9.152, set CARGO_TARGET_DIR=/trial/target and both dev and
test debug levels to zero. Warm the locked model measure test with nextest
--no-run. Run [prepare.sh](sg6/prepare.sh) in a disposable copy. It builds
five native [runners](sg6/runner.rs) and replays the SG4 test census.
The original, candidate and rounding hashes match SG4 and SG5.

[build.sh](sg6/build.sh) combines SG5's predicate reader with the
[transition reader](sg6/main.rs). It reads the match cases, derives the
per-event increments from += expressions, follows the explicit TrialCounts
constructor to its add method and lowers post-loop assignments. The caller
must use the recognized receiver, argument and loop structure. Preserve
the supplied event semantics and immutable call and billing statements.
Counts start at zero by the frozen default contract. Encode not_run,
first_passed and passed in base six, injective over zero through five.

Use the verified x64 v2.5.1 binary as /trial/core and SG4's pinned Z3
layout. Run [check.sh](sg6/check.sh) on Debian trixie with network disabled
and an empty executable search path. Per length the command runs the
compiled programs on the assignments and separately replays each witness.
Then run cargo run --offline --locked --manifest-path lower/Cargo.toml
--bin verify from /trial. The [verifier](sg6/verify.rs) compares each
predicted value in census.txt to the command output and to the fresh
nextest record for its word. [Input hashes](sg6/sha256.txt) include local
build identities. Fresh builds may produce different binary hashes.

Initial offline resolution rejected yanked serde. Seeding the disposable
crate with the existing model lock retained the locked version. Formatting
a digest as LowerHex failed to compile. Formatting its bytes fixed this.
The recorded lock and program include the resolution.

## Evidence and results

- [Lowering](sg6/lower.out) rejected an unknown receiver, a shadowing
  declaration and an unsupported write. Appending a comment to the pinned
  helper after target creation gave [exit 3](sg6/stale.txt) without a
  verdict. Restored that disposable file.
- [Results](sg6/verified.json) show 6,825 correct projections across five
  versions and 1,365 histories each. Clean and consistently renamed pairs
  were UNSAT at all six lengths. The helper fault returned SAT at length
  one. Event 1 was counted as passing immediately after a repair. The
  rounding fault returned SAT at length two on events 3 then 0. All SAT
  witnesses were reproduced.
- The rounding change affected 135 counter projections and 180 full reports.
  For word 033, direct success followed by two failed requests, both report
  one answered call, one pass and two trials not run. The faulty version
  requests a third reply. Including answered calls still misses all 45.

## Limits and interpretation

This is a constrained syntax recognizer over pinned source trees. It does
not resolve arbitrary Rust names, macros or side effects. SG6 measures
extraction, not additional compression. Research Rust totals 473 lines
across extractor, runner fragment and verifier, excluding the reused guard,
dependencies and scripts. No production code, ordinary step integration,
LibAFL or Windows result.

## Tool/spec consequence and next gate

[SG7](../../../.kiro/specs/solver-guided-reduction/sg7.md) checks attempted
requests independently of replies. Do not extend the earlier counter claim.

## COBESY check

One known specimen and a planted fault. Agreement of every predicted
counter coexists with a concrete missing effect.
