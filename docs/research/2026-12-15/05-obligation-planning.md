# R280 · Rust kept the reply comparison required when Z3 was missing

**The external scheduler can decide when to require a reviewed observer.**
It froze identical plans with the pinned solver, with no solver and with
a different executable. Only the pinned one could advance. A new effect
blocked the comparison while the ordinary tests remained usable.
The [gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#reply-obligation--2026-12-15)
remains at **revise**. The observer contract and model still need an author.

## Hypothesis and falsification

Exploratory SG47 after [R279](04-discovery-to-repair.md), targeting
[§1](../../../.kiro/specs/solver-guided-reduction/requirements.md#1-plan-the-check-automatically)
and §5 on Linux. The [protocol](sg47/protocol.md) froze the controls before
setup. An unavailable solver changing the plan, stale acceptance, an
uncovered effect qualifying or a different outcome for any original
edit would defeat the corresponding claim. All cases were known.

## Frozen inputs and method

Start on 7101f70 with the MIT Lesscode sources. Use the same [SG38
isolation](../2026-12-14/sg38/setup.sh) of e9ae411, main 5447a31.
The pinned source excludes unrelated changes. The tracked diff and
untracked checksum list before work had SHA-256 digests
`98fff16b270dc11cf3291baa15ebc2f0acf4e301bdb3670805e7dcc8c6e07d6e`
and `c4cc1756061c4cac44fc168d7e96a78155fb1ebd49a9a99d8d99c183f117f5a1`.
Run from the root with a new absolute scratch path under ~/.cache/lesscode.

```bash
export TRIAL="$HOME/.cache/lesscode/sg47-replay"
s=docs/research/2026-12-15/sg47
bash "$s/setup.sh" && bash "$s/build.sh" && bash "$s/run.sh" && bash "$s/collect.sh"
```

[Schedule](sg47/schedule.rs) matches committed Git objects against a
[trusted contract](sg47/reply.json). It checks the graph of all five
Rust files and the integration test. Both observe and run call
with_repairs, which can change the next request via repair_request.
It locates production and observer sites for each ordered request,
judgment, attempt, outcome and payload. The plan includes every match,
initial state, bounds, tests and solver pin. Qualification depends on
reviewed tree identities. Text matches and graph edges alone would miss
an extra effect. Unknown input trees conservatively withhold the query.

[Dispatch](sg47/replay47.py) rechecks the plan from a clean baseline
copy, matches the scheduled adapter to the pinned SG38 declaration,
then delegates to [SG46](sg46/check.py). The reviewed regression tree
uses the original sources with the test from 523fef3. This yields a new
planning snapshot de57cda while the actual comparison stays against
5447a31. The historical revisions are attempt labels. The ordinary
commands have no shared attempt ID. Each plan is identified by its
SHA-256 in checks.log. Setup used locked dependencies, then the
container ran offline with a single worker.

## Evidence and results

The first run passed the probes but Git interpreted tests as both
a directory and a branch during bundle creation. The archive retains
attempt1. Qualifying the ref and ending the revision list fixed it.
A fresh clone repeated all probes. One of two harness repairs used.

| Check | Observation | Decision |
| --- | --- | --- |
| Missing and wrong Z3 | Both exited 2 before an edit. Byte-identical required plans. | Blocked as intended |
| Manifest, lock, test, regression or source drift | All five refused the old plan. Only the reviewed regression qualified on reclassification. | Passed |
| Dirty tree, missing judgment map, extra stderr write in observer | Dirty tree produced no plan. The other two withheld SMT. All 12 ordinary tests passed on the extra write. | Passed |
| Ordinary plan | Seven rows matched. The suite caught ten faults in with_repairs and missed one. | Passed |
| db09747 | Tests and fault checks passed. SAT with 77 of 399 histories different. | Refused by criterion |
| f043691 | Only the pinned test failed among 13. No solver run. | Refused by tests |
| 0b4af29 | Tests and fault checks passed. No differences across 399 histories, bounded UNSAT. | Accepted |
| 3b4ddb0 | One ledger entry, unchanged repeat, committed guard accepted. | Passed for existing native outputs |

The shortest divergent input [6,0] changed the second request from
color to a correction prompt after an unrecognized stop. Z3 returned
[2,6,2]. Both replayed. Each executed comparison had zero prediction
errors against each side's concrete observations.

[Receipts](sg47/receipts.tar.xz) SHA-256
`f127dbdb5651bb0e07e3b5119390f8b4c7a0f1414679b06dc292c98e0fcac8ec`.
Extract and run `sha256sum -c SUMS` inside results. Inspect controls.log,
scheduled.json, regression.json, the three plan copies, native verdicts,
solver files, test logs and three Git bundles. Execution ran 2026-12-15
08:06:55–08:12:05 UTC. Report completed at 08:12 UTC.

## Costs, limits and next decision

The original repair removed one source line, six of 2,001 tokens
(0.30%) and three of 1,591 nodes (0.19%). The six-file call graph
grew from 22 to 23 calls with six edges. No helper or caller moved.
The regression adds 15 lines and the supplied declaration 53.
This research adds 164 Rust lines, 54 Python, 136 shell and 25 contract
lines. Kiro counted 103 additional statements in its two measured files,
zero errors or warnings. The pre-existing baseline has 631 errors and
four parse failures. Shell and the JSON contract lack Kiro measurement.
This replay establishes no useful net reduction.

The installed planner still does not select or persist SMT. Supplied
profiles select fixed adapters, the declaration still invokes Python,
and plan, query and attempts remain outside the native evidence commit.
The solver pin is checked when scheduling. The dispatcher assumes an
isolated trusted checkout, profile and toolchain. This is no general
effect classifier, source-derived model or adoption result. Challenge
only the common scheduling decision on the independent Java CSV observer.
