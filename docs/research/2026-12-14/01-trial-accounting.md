# R242 · Sharing trial accounting removes two decisions

Written 2026-12-14 UTC. Exploratory follow-up to
[R229](../2026-12-13/07-shared-trial-counter.md) and
[SG4](../../../.kiro/specs/solver-guided-reduction/sg4.md) under
[requirement 8](../../../.kiro/specs/solver-guided-reduction/requirements.md#8-stop-when-further-reduction-has-no-demonstrated-value).
Completed 07:19:22–07:24:41 UTC. Linux x86-64, disposable copies only.

## Decision and falsification

Keep the product unchanged. The [private layout](sg4/private.patch) is the
strongest of the three alternatives for a future checked edit. It leaves one
owner for the outcome decision, preserves the existing public path and avoids
a cycle. Its extra module consumes most of the line saving. The benefit is
having one place to update when repair outcomes change.

The question was whether sharing the rule decreases decisions across the
whole operation without adding a reverse dependency. Reject a layout that
adds a public path, moves the second match elsewhere, changes a report or
loses detection of the threshold fault. This was exploratory. The visibility
check prompted the private variant after inspecting the direct move.

## Where the decision lives

Both the measurement command and guard runner call `measure`. Keep request
order, repair, the reply-only billing callback and the early stop in that
loop. `TrialCounts::add` classifies accepted, rejected and failed trials.
Only failed trials count toward the stop while running. At return add the
unstarted trials to failures. Otherwise the loop could stop before a
request or report the wrong number of missing trials.

- Original measurement and guard maintain separate matches. Guard converts
  measurement counts for reporting.
- [SG4](../2026-12-13/sg4/candidate.patch) calls into guard while guard
  still imports `measure::Counts`. The equal edge totals hide the cycle.
- The [direct move](sg4/direct.patch) puts the type and conversion in
  measure. Re-exporting the type from guard keeps old callers working but
  also exposes `measure::TrialCounts`, contrary to SG4.
- The private variant nests the type in `measure::accounting` with
  crate-only module visibility. Guard re-exports the type. The guard test
  imports Outcome explicitly. No production caller, dependency or wire
  field needs to change outside these two files.

## Whole-scope measurements

| Production measure | Original | SG4 | Direct | Private |
| --- | ---: | ---: | ---: | ---: |
| Cyclomatic complexity of measure | 6 | 4 | 4 | 4 |
| Cyclomatic complexity of TrialCounts::add | 3 | 3 | 3 | 3 |
| Sum across 69 Kiro routines | 201 | 199 | 199 | 199 |
| Routine statements | 390 | 389 | 389 | 389 |
| File code lines | 1,545 | 1,539 | 1,539 | 1,543 |
| Physical lines including comments and blanks | 1,899 | 1,894 | 1,894 | 1,899 |
| Reciprocal guard and measure imports | No | Yes | No | No |

[Totals](sg4/metrics.tsv) use Kiro 1.1.0, configuration 94b6e63a39b0e621.
Sum routine cyclomatic counts once, then subtract one per routine to count
decision increments (132 to 130). All of the drop comes from removing the
three-arm match. File counts include imports and module declarations. Counting
only routine lines would overstate the private saving by four lines.

The Rust pack reports 67 functions and 141 name-based edges throughout.
It reports 23 module hops for the first two layouts and 21 for both moves.
For example it links `u32::from` inside add to a local from. Inspect imports
and call sites directly. These totals cannot establish semantic coupling.
The earlier SG4 run included inline tests in its call inventory.

## Reproduction and limits

Use MIT revision 69d876445e4b2596b99f712bfc7555cb7c86829f, unchanged
model and native locks and the [seven-file plan](../2026-12-13/sg12/config.json).
Apply each patch separately to the original. For measurement only, remove
the trailing test module from guard at its cfg(test) line. Run
`lesscode-core deconvolute measure-scope --lang rust --root .` with all
seven --file arguments together in plan order. Version 2.5.1 receipts cover
[original](sg4/original.json.gz), [SG4](sg4/sg4.json.gz),
[direct](sg4/moved.json.gz) and [private](sg4/private.json.gz).
Use isolated Kiro code baseline snapshots of the same seven production
files for the table. Check changes separately against the unstripped
original with `kiro-cli code check --changed HEAD` in a scratch repository.
All three passed. Both moves retain guard size and function count warnings
and two lines-per-statement warnings. The project baseline was untouched.

Use rust:1.98.1-bookworm and nextest 0.9.152. The initial offline cache
lacked genai. Fetch locked dependencies once, then disable networking.
Run `cargo nextest run --locked --manifest-path model/Cargo.toml --no-fail-fast`
before appending the [census](../2026-12-13/sg4/census.rs) to the original
model/tests/measure.rs. Set SG4_OUT to a fresh path and add
`--test measure -E 'test(=sg4_census)'` for that run. Restore the test.
For the paired fault change only the stop predicate from above to at_least.
Keep one repair and four scripted events through length five, plus the
empty task set. No live endpoint, new solver result or platform claim.

## Observations

The [test summaries and hashes](sg4/results.txt) cover fresh original,
direct and private runs. All 124 unchanged tests passed on each and all
1,366 reports matched byte for byte, including the empty task set. This
covers scripted requests, counters, billing, stop timing and serialization.
The fourth layout uses [SG4's earlier behavior results](../2026-12-13/sg4/results.txt).

Both original and private failed the same three tests when the threshold
became inclusive. The fault changed 700 reports. The direct move was already
excluded by visibility and did not receive another fault run. One paired
fault measures sensitivity to that error only. The new layouts have no
fresh source-derived SMT check. The earlier solver receipts belong to
different source bytes. Retain the private patch for evaluation under the
existing check policy. Do not infer general equivalence or adoption.
