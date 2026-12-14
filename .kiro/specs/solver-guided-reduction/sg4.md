# SG4 · Share trial accounting without changing the observation

Frozen 2026-12-13 before editing, following [R228](../../../docs/research/2026-12-13/06-target-relative-usefulness.md).
Use disposable copies of Lesscode 69d876445e4b2596b99f712bfc7555cb7c86829f.
No production edit, real credentials or external endpoint. Apply the
[separate decisions](acceptance.md) and retain negative results.

## Responsibility and cost

For scripted model calls, report trials, not run, passed and first passed.
Track both stop timing and billed replies. Trace model/src/main.rs and
guard_run.rs to measure.rs and repair.rs, plus guard.rs, guard_report.rs and
guard_cli.rs. Freeze these seven Rust files together as in R227. Measure
both copies with 2.5.1 measure-scope and count production syntax with
density in the same order as R227. Include any new helpers or callers.
Retain existing model tests, including measure, guard, guard_command and
repair. Count research code separately.

Aim to replace the two Outcome accounting matches with one existing
TrialCounts::add. Keep the public types and wire fields unchanged. Replace
the second match and ran/failed locals with one accumulator and project its
totals into Counts, including unstarted trials only after the loop. The
removed block has an 87-token ceiling. Expect tens of tokens of wiring and
a modest net decrease. Report it as compression only if the entire scope
shrinks. Structural success requires one shared rule, no duplicated outcome
classification and no new public API or wrapper. Disclose dependency costs.

## Behavioral checks

Use the real measure function and scripted calls. Enumerate all words of
length zero through five over direct acceptance, acceptance after repair,
rejection and endpoint failure. Include an empty task set. Give each trial
one repair. Require matching counters, request order, calls, output tokens,
seconds, verdict and serialized measurement for every case. Repeat the
baseline. Compare the guard projection and require exact output equality.
A threshold of exactly one fifth must allow another trial. Plant a change
from strict to inclusive comparison at the stop condition. Require a real
difference at five scheduled trials. Check whether existing tests catch
it and preserve the answer. Reject drift and keep the original version.

## Independent solver check

Ask native Z3 for a divergence in the bounded counter transitions and replay
its assignment against actual output. Verify the clean comparison and the
planted control. Keep the model provenance explicit. A manually modeled
transition cannot pass automatic extraction. Query limit ten seconds.
Stop after 90 minutes total, two candidate revisions or an unresolved
source mismatch. Separate tool setup from behavioral failure. No installed
workflow, generator, platform or production claim follows from this spike.

## Outcome · 2026-12-13

[R229](../../../docs/research/2026-12-13/07-shared-trial-counter.md) confirmed shared accounting on the frozen domain. Extraction and the ordinary installed solver path remain open.

## Coupling review · 2026-12-14

[R242](../../../docs/research/2026-12-14/01-trial-accounting.md) compares
the original, SG4 and two alternative layouts. The private accounting
module removes two decision increments and avoids the reverse dependency.
Its wiring consumes four of the six code lines saved. Preserve the original
trial result separately. No production change or solver qualification follows.

## Private layout solver follow-up · 2026-12-14

[R243](../../../docs/research/2026-12-14/02-private-accounting.md) found
no bounded divergence with the private move. Both planted faults produced
replayable witnesses. Accept the scoped research reduction of 12 tokens
and two decisions. Native density remains marginal. Product unchanged.
