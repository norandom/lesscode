# How much smaller does the code get?

The [published comparisons](research/2026-11-11/13-density-by-syntax-specimens-restated.md)
measured 5.6% to 18.8% fewer syntax tree leaves across five source
sets. All five size verdicts were `marginal`. The 3.0.0 release checks
measured behavior and coverage. They provide no new reduction percentage
for JavaScript or for a whole repository.

| Rewrite | Leaves before → after | Fewer leaves | Fewer named nodes |
| --- | ---: | ---: | ---: |
| Java CSVPrinter | 1,420 → 1,341 | 5.6% | 4.4% |
| Rust lifecycle | 1,846 → 1,716 | 7.0% | 7.5% |
| Python lifecycle, 7 files | 11,241 → 10,400 | 7.5% | 8.3% |
| Python report envelope, 6 files | 11,132 → 10,036 | 9.8% | 9.9% |
| TypeScript degradation | 1,283 → 1,042 | 18.8% | 20.9% |

A density `pass` requires at least 400 fewer leaves, 20% fewer
leaves and 10% fewer named nodes together. The Rust example
removed 40.2% of lines with code but only 130 leaves.
[Reproduce it](cli-examples.md#1-measure-the-reduction) with the released CLI.

For your own project, count changed callers, helpers and moved code.
Report tests, configuration and dependencies separately. Check that the
same behavior and public contracts survive. A smaller state space or
fewer duplicated rules can still justify a marginal size result.
The [counting rules](ontology.md#source-size-and-ai-usage)
reserve *tokens* for AI usage. The JSON field `tokens`
counts syntax tree leaves.

[Inspect the individual receipts](experiments/annotation-driver/results/density-v2/).

## Why a smaller rewrite can still fail

A TypeScript function checked six rules in two long conditions. A rewrite
put each rule in its own statement and passed every test. When Lesscode
planted faults in disposable copies, the tests missed seven faults after
the change and one before it. The tests never passed the function a file
with the wrong shape. After the developer added nine tests, the same
rewrite passed the check.

[![One real step in a TypeScript project. A rewrite of one function passes every test and is refused, because planted faults that go unnoticed rise from 1 to 7. Nine tests are pinned first. The same rewrite is then accepted, with 11 faults noticed where 3 were before.](figures/checked-step-example.svg)](https://norandom.github.io/lesscode/#example)

[Read the recorded trial](research/2026-11-11/19-refused-pinned-accepted.md) · [Try a checked step](steps.md)

[More trials and evidence](evidence/README.md) · [Lesscode documentation](README.md)
