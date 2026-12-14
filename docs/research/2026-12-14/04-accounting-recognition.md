# R245 · Recognizing the trial accounting obligation

The revised prototype passed the frozen recognition controls. Native plan
and check recognized all three clean layouts. The final private verdict
preserved the mutation refusal and the unsupported write as independent
reasons. Keep the production gate at **revise**.

Written and executed 2026-12-14 UTC. Freeze and setup from 09:13:45.
Final batch 09:35:06–09:44:09. Archive review completed 09:44:20.
Linux x86-64, disposable Rust engine and specimen.

## Question and method

[SG14](../../../.kiro/specs/solver-guided-reduction/sg14.md) was frozen at
6df9ec0 after [R244](03-bounded-design-review.md). Would the two ordinary
step commands schedule and enforce the check when the source bytes and the
owner of the outcome match change? A silent skip, a missing control, a
wrong report or an unexplained difference defeats the affected claim.
The test uses the SG12 Rust model checkout at 69d8764 (MIT). Both command
and guard callers reach measure, which delegates to with_repairs and
projects its results for reporting. The seven paths come from the
[existing plan configuration](../2026-12-13/sg12/config.json).

Plan and check call the same Rust classifier on Git blobs at the resolved
base. It checks the two callers' imports and call sites, the three Outcome
variant names and the pinned with_repairs function. The extractor reads the
two mutable counter names from their tuple binding. For the private layout
it checks the constructor and re-export and reads the method in the inline
accounting module. The plan carries the scope's blob IDs, base, field updates,
stop condition and projected counters. Check compares this classification to
the saved plan, then classifies the edit before asking the solver. File hashes
identify the evaluated inputs. The syntax checks determine eligibility.

Keep the accounting operation fixed across three different baselines. Rename
the local ran to completed in one. Apply R242's private move in another.
The clean edit changes a comment so the candidate commit differs while the
observable rule stays fixed. The negative edit adds a bitwise OR assignment
of zero to the trial count. Rust can execute it with the same value, but
the extractor supports only a restricted set of writes. A successful test
suite alone cannot discharge the planned check. To exercise that refusal,
the research declaration allows up to eight additional tokens before any
edit and focuses its paired mutation checks on measure. The plans still
use the original seven-file configuration.

## Setup and controls

Run `TRIAL=/absolute/new/path bash docs/research/2026-12-14/sg14/replay.sh`
from the repository root. Fetch the locked inputs, then run offline in
rust:1.98.1-bookworm with nextest 0.9.152 and native Z3 4.8.12. The
disposable engine builds on the SG12 patch, with the R243 observer and
extraction changes. The observer retains four scripted events, lengths
zero to five, one repair and the original scheduled count for each history.
[Replay recipe](sg14/replay.sh) and [cases](sg14/cases.sh)

The first version launched an external classifier from the step module.
Twelve of 13 native regression tests passed. The step_guard test detected
a new process launcher outside the allowed modules. The original plan was
interrupted. Linking the same classifier as a local Rust library brought
all 13 tests to green. The final batch restarted the original plan, which
could reuse mutation outcomes for that identical baseline. All solver
runs used fresh output directories. The dependency belongs to the research
engine. [First regression run](sg14/initial-regressions.log)

## Final clean comparisons

| Baseline | Plan with Z3 hidden | Paired measure faults detected | Histories compared | Divergent reports |
| --- | --- | --- | ---: | ---: |
| Original | Reached preflight | 9 of 9 on each side | 1,365 | 0 |
| Renamed local | Reached preflight | 9 of 9 on each side | 1,365 | 0 |
| Private module | Reached preflight | 9 of 9 on each side | 1,365 | 0 |

All 18 queries over lengths zero to five returned UNSAT. The three
baselines also produced byte-identical concrete report files at each length.
Each seven-file plan found 10 detected faults and 17 survivors, including
16 survivors in adopt and one in measure_once. The focused paired results
cover measure. The repeated event histories count once per layout.

## Scope of recognition

This probe starts from a configured Rust measurement file. It requires the
seven named modules. Two checked caller bodies each contain one syntactic
call to measure. The extractor follows a recognized private constructor,
module and re-export and checks the add body's supported writes. Guard CLI
and report files contribute their source identities. General name resolution,
aliases, shadowing across imports and arbitrary module moves still need
evidence. The repair function body and the unmodeled billing and request
boundary use reference syntax. The observer supplies the event alphabet
and compiles the corresponding scripted executions.

Only the Rust accounting model, native CLI prototype and Linux process
boundary participated here. The Python and shell files assemble fixtures
and audit results. Installed solver distribution, step-owned retry identity,
the other target languages and broader effect coverage retain their prior
statuses. This recognition trial measures no additional product reduction.

## Scheduling revision during the trial

At 09:34:16 UTC all three clean comparisons in the first linked build had
passed. The unsupported write was refused for one reason. Removing that
write was a surviving mutation, so the existing fault gate rejected the
step before SG12 called its SMT checker. The verdict omitted the required
SMT row. The post-plan control in SG14 item 3 therefore failed.

The revised prototype compares the committed base classification with the
plan and checks the candidate's source even when an independent check
already refused the edit. An unsupported transition records its own reason.
For classifiable source with an existing refusal the solver run is marked
pending. Only an otherwise accepted candidate starts the full comparison.
The edit and the detection threshold are the same in both runs. A return
type error in the first rebuild was corrected before the second batch.
[Scheduling change](sg14/scheduling.patch)

The final build passed 13 of 13 native step regression tests. On the
private scope exclusion, plan named repair.rs, Outcome and with_repairs
before any Z3 preflight. With the full scope and the extra write, tests
passed, 12 faults were detected on both sides and deleting the extra
statement survived only on the edit. The verdict recorded that survivor
and the unsupported transition. The committed plan matched the clean
private plan byte for byte.

Extract the [records](sg14/receipts.tar.xz) into an empty directory and
run the [verifier](sg14/verify.py) there with Python 3. Inline review
checked all 18 targets, solver identities, receipt hashes, event words,
full records and both refusals. The archive includes the earlier verdict
that omitted the SMT check. The replay uses the final build and existing
step regression tests. The patches reproduced the tested Rust source
bytes. All changes to the engine, classifier, scripts and fixtures count
as research apparatus.

## Next design check

Plan now recognizes the committed base, while the ordinary mutation planner
still takes its files from the configured working directory. All three trial
baselines were clean. The next bounded question is whether a dirty measurement
helper can cause those paths to evaluate different inputs for a single plan.
Use the private baseline and compare a clean run to the same HEAD with a
working-tree-only helper change. The design calls for identifying the dirty
input before issuing the plan. [Plan contract](../../../.kiro/specs/solver-guided-reduction/design-proposal.md#what-the-plan-covers)
