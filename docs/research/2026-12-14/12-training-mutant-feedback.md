# R253 · Training on a surviving verdict-cache fault

Written and executed 2026-12-14 UTC. Preregistered incremental trial following
[R251](10-hybrid-reply-search.md) and [R252](11-hybrid-guard-transfer.md).
The [approved design](../../../.kiro/specs/solver-guided-reduction/design.md)
calls for LibAFL exploration, SMT checks for missing cases and independent
scoring. This trial measures the marginal value of one scheduling decision.

## Decision

Keep the existing guided hybrid as the control for the next experiment.
The cache-specific rule can turn an intermediate observation into a
reproducible failing case, but using it did not increase held-out yield.
The [production gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md)
remains **revise**. No production reduction or dependency change was tested.

## Hypothesis and method

A cached verdict can grow stale when a later repair succeeds. The clean Rust
guide adapter at `48010b5` stores the latest verdict. The training edit keeps
the first one. Both binaries passed all three tests in the original guide
optimizer suite before insertion of the research fixture. The intervention
observed the stored verdict on repeated rejections and targeted an admitted
reply at the earliest retry. This was a hand-specified scheduling rule.

The [frozen protocol](sg21/protocol.md) called for a ten-percentage-point
paired increase with a positive lower confidence bound. The previous trial
had already reached the six-fault ceiling. We kept both the denominator
and the threshold. On each of 20 seeds, both arms received the same two
free starts and 64 additional adapter executions. The training arm spent
two of those executions replaying the training edit. Solver witnesses,
duplicates and the clean execution of the targeted input used the same
budget as other clean proposals. Two harness calibration calls preceded
the searches. All searches used seven-event words and fresh adapter state.
The control received no feedback from either the training or held-out edits.

## Observations

| Across 20 paired seeds | Guided LibAFL + Z3 | With training feedback |
| --- | ---: | ---: |
| Clean search executions, including starts | 1,320 | 1,280 |
| Training executions | 0 | 40 |
| Held-out edits found in every seed | 6/6 | 6/6 |
| Median charged executions to find all six | 6 | 8 |
| Median distinct executed prefixes per seed (509 possible) | 51 | 51 |
| Median distinct prefixes in the retained parent corpus | 44.5 | 46 |
| Transition cells reached in every seed (attempt, preceding event, event) | 65/65 | 65/65 |
| Z3 inputs returned and concretely replayed | 20 | 20 |

The paired yield difference was zero percentage points in every seed
(95% paired bootstrap interval [0, 0] for this fixed panel). Each SAT
assignment reached the requested transition and was subsequently used as
a parent. These queries tested gaps in the supplied five-event model.
The targeted training mutation was a separate proposal. All 20 training
runs reached the affected assignment, changed the stored verdict relative
to the newly computed verdict, and changed the public record at charge 3.
They produced the same distinguishing word, `1011111`.

The scorer replayed all proposed words including unconsumed suffixes,
plus the canonical histories, after sealing both streams. Clean and
equivalent controls agreed across 1,923 words. Of these, 1,894 were
seven-event words; 29 were inherited three-event calibration cases excluded
from search scores. Independent uninstrumented
training replay matched all 40 online training records. Four separate
diagnostics distinguished (1) failure before the verdict assignment,
(2) repeated matching rejections, (3) a changed cached verdict hidden by a
later call error, and (4) a repaired acceptance with a changed public
record. The third case, `1240000`, is a concrete reason to keep intermediate
state and observable output as separate assertions.

The 1,749 distinct online words were scored offline. On the 509 canonical
seven-event histories, the training edit changed 316 public records. Its
detection set differed from each held-out edit's set. The signatures overlap:
all 126 canonical words detecting the first-admission edit also detected the
training edit. The error-history edit shared zero detecting words. The
generator was isolated from held-out labels; investigators knew R251. By seed, median
clean duplicate counts were 6.5 for control and 6 for treatment. Median
search time was 141 ms and 143 ms, respectively. All six held-out edits
were first detected by median row-end times of 16.1 ms and 21.7 ms.
Duplicate full words accounted for 135/1,320 and 121/1,280 proposals.
All proposals were valid. Per-fault first-hit
charges and row-end times are in the audit. A clean first hit in a row
with a subsequent training execution earns credit at the clean execution;
its timestamp includes both.

## Reproduction and limits

From the repository root, set `TRIAL` to an unused absolute directory and
run `bash docs/research/2026-12-14/sg21/replay.sh`. The scripts use the
pinned Linux image, SG20 locks, Cargo default target directories, native
Z3 4.8.12 and cargo-nextest. Network access is confined to setup.
[Generator inputs](sg21/setup.sh), [independent scorer](sg21_score/audit.py)
and [raw receipts](sg21/receipts.tar.xz) include the source identities,
build/test logs, ordered public-record hashes, queries and model outputs.
The first setup began at 15:34:48 UTC. Its paired search ended at
15:37:13 UTC. The held-out replay finished at 15:39:39 UTC. A fresh same-host build completed a second generation at
15:41:33 UTC. All 2,600 ordered records matched after excluding only
elapsed times, and all 80 query and answer files matched byte-for-byte.
Run `sg21/repeat_check.py` with the extracted `results` and `repeat/results`
directories to check both streams. Recomputing the audit from the archive
reproduced the score file byte-for-byte. A tampered stream seal was rejected.

This is one functional training edit on one Rust responsibility, a fixed
event alphabet and a previously saturated held-out panel. The interval
summarizes seed variation only. Full transition coverage left many distinct
histories unexplored. The next comparison needs an independent responsibility
and a frozen panel with headroom, with ordinary tests, source-disjoint
controls and identical cost accounting. Cross-platform replication and the
whole-reduction gate remain open.
