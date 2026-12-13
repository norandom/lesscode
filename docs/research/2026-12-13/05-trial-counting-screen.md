# R227 · Sharing trial counters alone cannot reach the size floor

- Written 2026-12-13. Screen executed 10:18:38–10:18:56 CET.
- SG3 exploratory screen following [R226](04-rust-reply-decision.md).
  [Decision table](../../../.kiro/specs/solver-guided-reduction/acceptance.md).
  This is a feasibility estimate. No candidate was built or accepted.

## Decision

Do not use the isolated duplicate outcome match as the next end-to-end
compression example. Keep the trial counter as a potential verification
subject. It has a real boundary between a failed request and an unstarted
trial. Both affect reported counts, while only one can trigger an early stop.

## Hypothesis and falsification

Could reusing TrialCounts::add in measure save five tokens and 1% of the
reviewed production scope? Removing that block and its bookkeeping without
paying for a replacement sets an optimistic ceiling for this particular edit.

## Frozen inputs and method

Inspected commit 1de8bb11b890a8caf858de16191c0dc7cca08be6. The model CLI
and guard runner invoke measure. The repair loop produces accepted, rejected
and failed outcomes. guard.rs also counts them in TrialCounts::add.
The guard CLI reads the serialized counts and guard_report.rs displays
observations. The relevant tests include model/tests/measure.rs, guard.rs,
guard_command.rs and repair.rs. No endpoint was called.

Export model/src from this commit to an empty directory. From there run
[screen.sh](sg3/screen.sh) in a disposable Ubuntu 24.04 x64 container
with the verified v2.5.1 Linux archive under /release. The script runs
measure-scope on seven files together. Its density input excludes the sole
trailing test module, in guard.rs. The deletion deliberately leaves unresolved
names. It estimates headroom only and cannot represent a functional edit.

## Evidence and results

The first expression removed both outcome matches, including the one meant
to remain, yielding an invalid estimate of 147 tokens. Diff inspection caught
the error. The retained script restricts deletion to the measurement loop.
The [inventory](sg3/inventory.json) reported 67 functions and 141 edges.
[Corrected size](sg3/density.json) fell from 12,266 to 12,179 tokens. At
most 87 tokens (0.7093%) disappear before replacement cost. At least 123
are needed. The script's density exit status uses its own default thresholds.

## Limits and interpretation

This upper bound applies only to deletion of the identified lines. Broader
data model changes have different costs and public compatibility risks.
No inference about solver efficacy or mutation follows. This was an
exploratory screen with no claims about runtime equivalence.

## Tool/spec consequence and next gate

Screen for real duplication with demonstrable headroom before freezing a
whole-workflow trial. Independently test held-out generation using the
[revised isolation protocol](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md).
No generator can observe scoring outcomes during search.

## COBESY check

One scoped opportunity ruled out by an optimistic ceiling. Both the failed
selection and correction are disclosed. No production source changed.
