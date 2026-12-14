# R251 · Can LibAFL supply representative inputs for a bounded SMT search?

**The hybrid reached every attempt/event cell on the larger scope in all
20 seeds.** It also found all six planted behavioral faults in each seed.
Guided mutation without Z3 matched both results, and uniform generation
also found all six faults. The experiment establishes the connection
between exploration, a solver query and concrete replay. It supports
no larger-scope fault-detection advantage for the hybrid on this specimen.

Protocol written on 2026-12-14 UTC at 3cab198, during dependency setup
and before running any search or scoring faults. [AFL focus](../../../.kiro/specs/solver-guided-reduction/brief.md)
and [matched-budget protocol](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#b-does-mutating-inputs-help).

## Decision to test

Use the real frozen guide adapter and repair loop at 48010b5. Drive its
scripted model with the five public reply events. First demonstrate that
six repairs permit seven calls. Derive representation from the events
observed by the caller. Report (1) reachable attempt-number/event cells,
(2) previous-event/current-event cells at each depth, (3) distinct full
executed prefixes and (4) replay-confirmed functional faults. Unused suffixes
must not increase any coverage count. On the larger scope the coverage
target for this pilot is all 35 attempt-number/event cells in each seed.
This is a coarse adequacy target. Also report the finer denominators.

Compare uniform generation, simple typed mutation, Z3 plus uniform,
Z3 plus typed mutation, LibAFL queue and novelty feedback, and their
combination. Include a second predeclared LibAFL mutator that targets
unvisited depth/event cells, with and without Z3. Same two public starting
inputs, 20 paired seeds, 8 or 64 additional proposals for three or seven
events respectively. Rotate arm order. Each search has 30 seconds; each
solver arm may use two queries with a five-second timeout each within that
budget. Include duplicates in the budget. Cap the campaign at four hours.
Use the larger domain for the primary comparison.

LibAFL retains inputs that add an observed transition. Z3 receives a goal
selected from the concrete coverage gaps. A finite, manually specified
reply-history model requires the target to be reached, and prefers to
preserve the chosen parent's earlier retry events. Replay the returned input
on the real adapter, check the target was reached, feed novelty back into
the same corpus and retain the query and solver response. Record whether
a returned witness subsequently becomes a mutation parent.

Save streams before scoring. Use an offline source-variant scorer, disjoint
from the generating process. Six predeclared behavioral faults per scope:
continue after refusal, stop after cutoff, stop one repair early, lose
earlier attempts on a call error, report last admission as first admission,
and lose previous output tokens. Include a clean replay and an equivalent
source edit. Score distinct faults per seed and time/proposals to detection.
The six faults are deliberately planted behavioral changes. Report outcomes
from seeds separately from independent specimens. No adoption decision
without the spec's effect-size, replication and platform evidence.

### Post-search diagnostic amendment

After seeing the generated coverage counts and before inspecting fault scores,
add a diagnostic outside the search budgets. For each larger-domain guided
hybrid corpus, ask Z3 whether the public retry model admits an uncovered
attempt/event cell and, separately, a full executed prefix absent from that
corpus. Replay SAT witnesses against the compiled clean adapter and count
them separately from the frozen search inputs. No diagnostic witness is
eligible for offline fault credit.

### Matched scheduling control

After scoring, run a separate engineering control on the same host.
Replace only LibAFL’s queue traversal and map with a circular index over
the same parents and the same observed feature set. Reuse the four
queue-based arms, RNG, mutators, budgets, Z3 queries and binary reply
adapter. Compare ordered inputs, targets, observed traces and outcomes
at every proposal; exclude timing from the equality check. This tests
whether the crate changed the behavior of this specific scheduling policy.
The diagnostic cannot establish the value of other LibAFL schedulers.

## Executed method and results

The search ran 14:57:22–14:57:49 UTC on 2026-12-14 in a Linux x86-64
container without network. Each call to the frozen scripted model ran the
actual guide adapter and repair loop with a fresh budget and ledger.
Seven malformed replies yielded seven observed attempts; seven valid replies
yielded one. A mutation parent is an input selected for a later proposal.
For uniform generation the proposal is independent of that selection.

The Rust generator used LibAFL 0.15.4’s `QueueScheduler`,
`InMemoryCorpus` and `OwnedMapObserver`. The observer recorded actual
attempt depth and preceding/current event. The guided mutator altered the
selected input to aim at missing cells. Native Z3 4.8.12 filled gaps in a
manually specified finite retry model. All **300** SAT proposals in the
two scopes reached their requested targets on the compiled adapter. The
larger guided hybrid used 20 solver proposals across 20 seeds; returned
witnesses were selected as mutation parents 20 times. The independent
coverage queries below are additional diagnostic calls.

### Seven attempts, 64 proposals per search after two common starting inputs

There are 78,125 possible seven-event words, which reduce to 509 executed
prefixes under the five-event retry contract. The table gives medians
across 20 paired seeds, except the final column which is a mean.
The denominators come from five possible first events and only two events
that continue execution. Header cells are counts, and each prefix counts
once irrespective of its unused suffix.

| Generation policy | Attempt/event cells of 35 | Transition cells of 65 | Executed prefixes of 509 | Distinct faults of 6 |
| --- | ---: | ---: | ---: | ---: |
| Uniform | 22 | 29.5 | 18.5 | 6.00 |
| Simple typed mutation | 19 | 22 | 14.5 | 5.75 |
| Uniform with Z3 | 25 | 34.5 | 20 | 6.00 |
| Simple typed mutation with Z3 | 22 | 25 | 17 | 5.90 |
| LibAFL queue and ordinary typed mutation | 20 | 23.5 | 15 | 5.80 |
| Same queue and mutation with Z3 | 22 | 27 | 17.5 | 5.80 |
| LibAFL queue and coverage-guided typed mutation | 35 | 65 | 51 | 6.00 |
| Same guided policy with Z3 | 35 | 65 | 51 | 6.00 |

Two faults were already observable from the shared starting inputs.
Across both scopes, 320 searches made 12,160 executions. Offline replay
scored 4,031 distinct full inputs and canonical controls per variant.
The independent clean and equivalent replays agreed, and each fault had a
different detection set on the canonical cases. During the first audit
Python reordered the JSON keys before hashing; its serialized bytes
disagreed with Rust on every online input. Preserving the recorded key
order reproduced all 3,867 online word digests. The search streams were
sealed before scoring and the audit correction changed no search input.

On the three-attempt scope the ordinary hybrid detected 4.65/6 on
average against 3.65/6 for the same LibAFL arm without Z3. The paired
difference was +16.67 percentage points (95% paired-seed bootstrap
interval +10.00 to +23.33). The guided hybrid achieved 5.95/6 against
6/6 without Z3. On the primary larger scope, the guided comparison was
0 percentage points in every pair. These seeds all exercised one program.
[All arms](sg20/summary.csv) and [paired differences](sg20/paired.csv).

### What the solver established about breadth

For every guided hybrid seed on the larger scope, Z3 returned UNSAT for
an absent depth/event cell within the five-event model. It returned SAT
for an absent full execution prefix in every seed. All 20 witnesses
replayed on the adapter. The 35-cell criterion passed; a typical corpus
still represented only 51 of 509 observable terminal histories. [R252](11-hybrid-guard-transfer.md)
tests the more consequential question of whether the event encoding spans
the inputs of the operation being optimized.

The matched hand-written queue/map reproduced all **6,080** proposals,
parent selections, target goals, traces and record digests of the four
queue arms on both scopes, excluding timestamps. That closes the question
about this FIFO policy. LibAFL dependency adoption remains open. This pilot
uses transition feedback. It did not evaluate a surviving-training-mutant
scheduler, all candidate structure-aware libraries, or a second machine.
The six held-out edits were predeclared by the same investigator and the scorer
ran after generation. Independent authorship, a separate responsibility,
cross-platform replay, and comparative dependency/build cost remain open
for an adoption decision. No thresholds were changed.

## Reproduction

The [replay](sg20/replay.sh) prepares disposable copies from Git, uses
Cargo’s normal targets, verifies pinned Z3 and nextest, and runs generation
and scoring with networking disabled. The generator and ground truth
edits are staged in separate phases. The clean and equivalent controls
use the archived adapter harness without the online socket transport.
Extract the [receipts](sg20/receipts.tar.xz) into an empty directory.
Run the following from this report’s directory with that directory as
`$EXTRACTED`.

```sh
python3 sg20/audit.py "$EXTRACTED/results" "$EXTRACTED/summary"
python3 sg20/plain_check.py "$EXTRACTED/results"
python3 sg20/routes.py verify "$EXTRACTED/results/guard"
```


A second complete run rebuilt both Rust crates from fresh checkouts and
locked dependencies on the same host. Its main search ran 15:08:32–15:09:01
UTC. The [comparison receipt](sg20/replay-comparison.json) matched all
12,160 main records and 6,080 queue-control records after excluding elapsed
time, plus 996 additional files byte for byte. Those files include the
solver queries and responses, clean and adverse replay data, and the
R252 guard records. The full replay exited zero.
