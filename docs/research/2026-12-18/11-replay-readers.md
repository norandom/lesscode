# R342 · Automatic replay preserved older publication decisions

**Revise.** The two readers agreed on 312 paired cases across
30 publications under active policy. The R339 reader understood
the four new publications. With missing or changed review both
readers refused. The new reader named the missing input and the
check to run after restoring it.

H-ULS-260 · Preregistered successor to [R340](09-active-review.md)
and [R341](10-automatic-replay.md). [Group 260](../../../.kiro/task_260_handover.md)
reviews C.3 and D.2 under the [approved scope](../../../.kiro/specs/unified-language-support/remaining-work.md#ordinary-replay).
See the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#replay-readers)
and [protocol](uls-readers/protocol.md) at 8e1e7012. Corrected two relative links in the protocol after the runs.
Written and executed 2026-12-18 UTC. Report at 10:14.
First pass 10:12:12–10:12:58. Second pass ended at 10:13:44.

## Hypothesis and falsification

Reusing the published receipt format should preserve both earlier
decisions and the meaning of the new ones. A changed earlier outcome,
accepted stale or incomplete state, altered ledger or missing recovery
action on the new reader would defeat the corresponding claim.

## Frozen comparison

[Replay instructions](uls-readers/README.md) pin the archived R339
and R341 Linux binaries, earlier matrix and all seven input archives.
Use the same 26 publications as R340 and four new automatic replays.
Five Java exclusions remain, the missing terminal read in R332 and
incomplete results in R335, R337, R339 and R341.

The [reader comparison](uls-readers/matrix.py) ran record and guard
against fresh, unrelated, restored and stale fixtures. Include
missing selection, missing fault and altered counterexamples on
the 12 invocation histories. Restoring private state is strictly a
reader test fixture. It does not replace a check on a clean clone.

The [policy controls](uls-readers/policy.py) returned both readers
to the publication commit with the exact selected attempt and
refusal. Recompute the review digest for a size allowance reduced
from 40 to 39. Then remove the mounted policy. Keep only Git on
the command path and compare ledger contents after each command.


## Evidence and cost

Both passes produced byte-identical [decisions](uls-readers/matrix.json),
[changed policy results](uls-readers/changed.json),
[missing policy results](uls-readers/missing.json) and
[command totals](uls-readers/results.txt). Each row below counts
both readers in one pass. Each successful command used the exact
restoration. Record found an existing publication. Guard accepted it.
All ledger comparisons and final clean worktree checks passed.

| Histories and conditions | Commands | Successes | Refusals |
| --- | ---: | ---: | ---: |
| 26 earlier publications, active policy | 512 | 104 | 408 |
| Four R341 publications, active policy | 112 | 16 | 96 |
| Eight reviewed publications, reduced allowance | 32 | 0 | 32 |
| Same eight, review absent | 32 | 0 | 32 |
| Total | 688 | 120 | 568 |

The 256 earlier pairs matched R340. All 56 additional pairs agreed
on exit and trimmed output too. With changed policy the new reader
directed the user to select the reviewed revision and run step check.
When the policy was absent the previous reader reported a file error.
The new one directed the user to restore the reviewed policy and run
step check. These messages identify the next action. The changed
policy message still groups policy and revision mismatches together.

The two passes took about 92 seconds together. The offline containers
used two CPUs and a 2 GiB limit. Combined scratch used 261,016 KiB.
Support totaled 162 Python and shell lines. No correction, new
dependency, compilation or execution of the target projects.
See the [checksums](uls-readers/SHA256SUMS).

## Interpretation and limits

Keep the existing receipt format for this comparison. Agreement on
the selected histories establishes neither installed compatibility
nor authority to trust copied state. Missing policy still requires
external restoration. A fresh check must support a new claim.

No Java publication exists for R341. The
[timeout diagnosis](10-automatic-replay.md#java-timeout-diagnosis)
suggests a separate [observation decision](../../../.kiro/specs/unified-language-support/remaining-work.md#post-error-observation).
Preserve both timeouts and the earlier exclusions. No phase change.
