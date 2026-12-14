# SG21 · Surviving verdict state as a search objective

Frozen 2026-12-14 UTC on cc12f5d before normal tests, generation or scoring.
[Requirement 7](../../../../.kiro/specs/solver-guided-reduction/requirements.md#7-evaluate-hybrid-feedback-in-rust)
and [budget and isolation](../../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#c-native-deployment-and-hybrid-feedback-amendment).

## Question and limits

Does one objective from a functional training fault bring detection forward
or increase held-out yield over the SG20 guided hybrid, charging training
executions? Use the seven-attempt case only. R251 already reported all six
held-out faults per control seed. This is a ceiling check and an incremental
ablation, with no credible expectation of raising that ceiling.

Keep the primary measure and threshold from the prototype gate. Use paired
differences in the fraction of six held-out edits detected, with a 95%
bootstrap interval across the 20 seed pairs. A gain of at least ten
percentage points with positive lower bound, clean controls and stable
replay would justify a replication. Report first hits by charged execution
and time, training hit separately, absolute clean and training costs,
duplicates, distinct clean prefixes and transition cells. First-hit gains
alone cannot qualify an adoption. Stop on failure of survival, drift,
invalid controls or exceeded budgets. Keep all failures. Limit this task to
35 minutes including setup and analysis within the four-hour campaign cap.

## Source and controls

Use the R251 Rust specimen 48010b5, its normal guide optimizer tests and
the identical SG20 scripted fixture and lockfiles. Insert one fault into
`Authoring::one` in `tools/guide-optimizer/src/adapter.rs`. Replace
`judged = Some(verdict);` with `judged.get_or_insert(verdict);`. This
caches the first verdict even when a later repair changes it. Run the normal
unmodified guide optimizer test suite on each version before adding the
research transport. Require the existing adapter tests to run and pass
on both. No alternate training fault if the suite detects it.

Keep SG20's six independent source edits and equivalent control for
offline scoring only. The investigators know the previous results. The
generator receives neither these edits nor their scores. Hash and close
the entire stream before staging the scoring edits. Replay every proposed
full word, including unused suffixes, on clean, equivalent, training and
held-out versions without intermediate instrumentation. Compare detection
sets for specificity on all 509 canonical clean histories padded with zero.
Validate every online digest and require agreement between the ordered
control stream and SG20, excluding elapsed time and added bookkeeping.
No generated input may depend on the offline census.

## Fixed comparison

Use SG20's guided-hybrid LibAFL queue, typed mutation, native Z3 and
five-event contract. Alternate order within seeds 0 through 19. Both
arms start with two free clean executions, all valid and all malformed.
Allow 64 additional adapter executions per arm and seed, 30 seconds per
search including observation and training and at most two five-second
solver queries at SG20's proposal indices. Charge every duplicate, solver
witness and training run. Keep every clean input in the stream. Retain
only novel clean transitions as parents besides the two starting cases.
Run with fresh state per history and no network during experiment execution.

In the training arm also execute the all-malformed starting history on
the mutant for one charge. Observe each checked verdict and the value
actually stored in the cache. If two successive unsuccessful checks leave
the cache equal to the latest verdict, target a changed verdict at the
earliest such retry. Take that training input as the next parent, keep
its preceding retry and use SG20's guided mutation to request an admitted
reply there. Charge one clean and one training replay for this proposal.
Check site reach, a difference between the computed and stored verdict and
a changed public adapter record separately. Require all three for online
confirmation. Spend the remaining charges on unmodified guided exploration
without further training. This policy uses the supplied meaning of the
admitted event. It tests a single intervention, not general mutant synthesis.

Audit the distinction between changing local state and observing a result
after sealing, using a first-call error, unchanged repeated rejections,
an intermediate change followed by a call error, and a repaired acceptance.
These additional checks are diagnostic and earn no search credit. Retain
the training and clean binary records for the controls. Treat coverage of
other source sites, other reply payloads, a second responsibility or a
different platform as unresolved.
