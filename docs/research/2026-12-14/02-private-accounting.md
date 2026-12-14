# R243 · Solver checks for the private trial counter

The private layout passes the bounded behavior checks. Accept it as a
small research reduction under SG4's shared-rule objective. Keep the
product unchanged. One outcome decision disappears and production syntax
shrinks by 12 tokens across seven files. Native density remains marginal.

Written 2026-12-14 UTC. Exploratory follow-up at c325a3d. Setup from
09:03 UTC, preflight 09:04:08, comparison 09:05:20–09:07:19.

## Hypothesis and falsification

Follow [R242](01-trial-accounting.md) under [SG4](../../../.kiro/specs/solver-guided-reduction/sg4.md)
and the [reduction decision](../../../.kiro/specs/solver-guided-reduction/acceptance.md#reduction-decision).
The private move should keep a single outcome decision without changing
the guard counts, requests or reports. [Criteria](sg4-solver/freeze)
set after setup began and before comparison. Stop on a wrong prediction,
a clean difference, an unreproduced divergence or a missed control.
Allow 30 minutes total and 60 seconds per native check. No candidate search.

## Frozen inputs and method

Run `TRIAL=/absolute/new/path bash docs/research/2026-12-14/sg4-solver/replay.sh`
from the repository root. The [recipe](sg4-solver/replay.sh) uses SG12's
MIT archive at 69d876445e4b2596b99f712bfc7555cb7c86829f and R242's
[private patch](sg4/private.patch). No working tree changes enter the
specimen. Use Linux x86-64, rust:1.98.1-bookworm, nextest 0.9.152,
lesscode-core 2.5.1 and Z3 4.8.12 with [pinned tools](../2026-12-13/sg11/inputs.sha256).
Network off after fetching locked inputs. The recipe serializes the two
test runs with the comparisons. The recorded run overlapped them.

Use [SG11's driver](../2026-12-13/sg11/check.rs) and scripted Rust observer.
The [adapter change](sg4-solver/adapter.patch) checks the re-export,
constructor and crate-visible inline module, then reads the unique inherent
add method there. It also checks the inclusive comparison helper body.
The two CLI paths, repair loop, accounting, guard conversion and reporting
remain in the [seven-file scope](../2026-12-13/sg12/config.json).
The [script](sg4-solver/check.sh) measures all seven together, retaining
inline tests in the call inventory and excluding them from density.
R242's production-only hashes match after removing guard's test suffix.
Comparing those hashes to full guard files first gave two mismatches.

For each length zero through five, enumerate direct success, repaired
success, rejection and failed call with one repair on two scripted tasks.
Check each arm's three counters and attempted request count against solver
predictions. Require the exact same difference IDs for complete Rust records,
including request order, billing, guard conversion and both report modes.
Replay the solver witness from every affected length on the clean build.

## Evidence and results

[Fresh results](sg4-solver/results.txt) show 124 of 124 unchanged tests
passed on each clean version. Stock SG11 rejected the private source.
The adapted extractor rejected a missing export and an unsupported write.
Shifting both predictions by one failed on the first baseline row.
These are expected assertion failures in disposable research code.

| Compared with original | Histories | Different reports | SAT lengths |
| --- | ---: | ---: | --- |
| Private | 1,365 | 0 | None |
| Inclusive stop | 1,365 | 700 | 5 |
| Moved add counts second attempts as first | 1,365 | 900 | 1 through 5 |

All six clean queries were UNSAT. No unexplained differences in any arm.
For 23010 the inclusive stop made three requests instead of seven.
For 0 the moved fault lost a first pass despite identical request counts.
All six SAT witnesses reproduced and replayed to baseline on clean.
The moved fault tests extraction sensitivity. The paired test sensitivity
result comes from [R242](sg4/results.txt), where the inclusive fault failed
the same three tests on both sides. Its empty-task control remains separate.

See [inputs](sg4-solver/inputs.sha256) and [raw evidence](sg4-solver/receipts.tar.xz).
Extract in an empty directory and run `sha256sum -c evidence/outputs.sha256`.
Inline review verified the archived hashes, target bindings, every event
word, difference ID and witness replay. The adapter patch and scripts are
research costs only. No added product dependencies or tests.

## Limits and next decision

[Density](sg4-solver/density.json) falls from 12,266 to 12,254 tokens
(0.098%). [R242](sg4/metrics.tsv) found two fewer decisions, one fewer
statement, two fewer code lines and unchanged physical lines. The private
module preserves the public path and avoids the cycle. Retain the native
threshold failure. There is little reason to pursue more wiring changes.

The AST check recognizes this pinned shape. It does not resolve arbitrary
Rust imports. The event alphabet and request costs are supplied. Strings,
repair internals and billing have concrete coverage only. No live endpoint,
other platform, installed workflow or universal equivalence claim. Kiro
selected zero files in the changed-file check. Return to bounded design
review under [revise](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md).
