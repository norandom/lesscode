# R232 · Counting attempted requests exposes the other 45 differences

- Written 2026-12-13 Europe/Berlin. Execution 11:03:41–11:05:25 CET.
- Completed Linux x64 [SG7](../../../.kiro/specs/solver-guided-reduction/sg7.md)
  following [R231](09-source-transitions.md), frozen in c825677. The
  extended observation was chosen after examining SG6, so this is a
  corrective replay on known inputs.

## Decision

The released checker detected exactly the histories that changed the full
reports for both planted faults. Requests sent to a service are observable
even when the service never returns a usable reply. Keep the request trace
as an independent oracle for this responsibility.

## Hypothesis and falsification

If the missing effect was an additional attempted call, including attempt
count should recover all 45 misses. Even one disagreement between a modeled
value and an observed row, or between the projected and full sets of
divergent inputs, invalidates the claim.

## Frozen inputs and method

Reproduce [SG6](09-source-transitions.md) in a disposable tree. Apply
[requests.patch](sg7/requests.patch) with patch -p1 inside the copied sg6
directory before building. Keep the original day/sg5 helper and SG4 corpus.
For a fresh run, from /trial with the original trees restored, use these
commands in order. The first two and last commands use the Rust 1.98.1
build container. The third uses the network-disabled Debian trixie container
with the same mount and the verified release binaries from SG6.

```sh
sh day/sg6/prepare.sh
sh day/sg6/build.sh
sh day/sg6/check.sh
cargo run --offline --locked --manifest-path lower/Cargo.toml --bin verify >verified.json
```

For the recorded run, reused SG6's five frozen arm trees, regenerated
the examples, reran the five nextest censuses and compiled fresh runners.
The first target generation overlapped the last runner build. The checker
refused the stale rename binary hash before evaluating length zero. Retained
the same sources and thresholds, waited for all binaries, regenerated all
target files and verified their pins. A full rerun succeeded. Generate pins
only after a complete build. No endpoint calls or Python execution required.

The input contract specifies one attempted request for direct success or
failure, two for repaired success or rejection. That part is supplied.
The extracted guards determine which events execute. The compiled runner
independently counts requests actually sent to the scripted callback. The
extended integer representation multiplies the three-field code by eleven
and adds attempts (zero to ten). Compare each result with the independently
recorded full row and check the exact divergent IDs for each ordered pair.

## Evidence and results

[Verifier results](sg7/verified.json) and [input and output hashes](sg7/sha256.txt).
Every run returned a receipt. Exit 0 at length zero and exit 1 at each
positive length match the presence of a reproduced planted difference.

| Pair | Full differences | SG6 counts only | SG7 including attempts |
| --- | ---: | ---: | ---: |
| Original vs shared | 0 | 0 | 0 |
| Shared vs consistent rename | 0 | 0 | 0 |
| Original vs rounded threshold | 180 | 135 | 180 |
| Shared vs changed first-pass helper | 900 | 900 | 900 |

Each pair covers 1,365 histories. All 6,825 individual predictions matched.
Every SAT witness replayed. For [033](sg7/hidden-requests.json) the measured
JSON and guard counts are identical but the faulty arm sends a third request.
The [generated length-two target](sg7/target-2.json) yielded [this receipt](sg7/result-2.json).
The solver chose 31, a failed request followed by a trial that would succeed
after repair. [Original replay](sg7/witness-base-rounding-base.json) stops
after one request. [Fault replay](sg7/witness-base-rounding-rounding.json)
sends three. The changed helper already differs on event 1 alone.

## Limits and interpretation

This case checks a declared, finite observation. Two sequences with the
same request count could differ in order or payload. There is no general
effect equivalence result. Extraction uses a known loop and a restricted
helper syntax. Only the observation was extended. No new size claim.

## Tool/spec consequence and next gate

Keep the [overall gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md)
at revise. The offline prototype generates targets and invokes the real
released command. The ordinary step workflow still requires integration,
including receipt freshness and refusal when required evidence is absent.
A second responsibility is needed to test transfer of the extractor.
Windows and LibAFL are untested here.

## COBESY check

One observed gap, one preregistered correction, exact per-case checks,
no cross-project or search-efficiency claim.
