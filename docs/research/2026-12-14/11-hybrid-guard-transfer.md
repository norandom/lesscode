# R252 · Does the AFL corpus represent the inputs of the refactored guard?

**The five-event corpus covered four of the six guard input classes.**
Z3 identified the missing malformed-cutoff and malformed-refusal cases.
After the fixture could encode both, the corpus covered all six classes.
A malformed refusal exposed an observable feedback difference that an
admit/reject-only comparison missed.

Protocol written after [R251](10-hybrid-reply-search.md) on 2026-12-14,
before the transfer run. Reuse guided-hybrid seed 0 at seven attempts and
the real [SG2 guard extractor](../2026-12-13/sg2/probe.rs). Preserve all
R251 scores. This diagnostic asks if breadth in the five-event alphabet
covers the actual decision, which takes both a stop reason and a payload
for the judge. A call error delivers no reply.

Project only executed events onto complete, cutoff or refusal with either
a valid Java pack or the malformed payload `{}`. Ask Z3 for reachable
cells absent from the corpus. Add each returned cell to the concrete replay
set and repeat until UNSAT. Extend only the fixture to encode the two
additional payload/stop combinations. Use complete replies with both
payloads as controls for the pack judge. The failure condition is a missing
cell after completion, a witness that the fixture cannot execute, any full
adapter record disagreement between 214c2a1 and 48010b5, or failure of
the source-derived distinction to predict the adverse guard’s result.

Run the frozen SG2 extractor on each guard and replay its clean and
missing-refusal-arm predictions through the real compiled adapters using
the same input set. Keep the two-input guard model, finite history replay
and measured reduction separate. This does not revise the historical SG1
size decision or the held-out fault scores.

### Amendment after the Boolean model failed the full-record check

The original transfer mixed two observations. The Boolean guard predicted
23 admission differences; the concrete replay found 30 full-record
differences. In the seven additional histories a malformed refusal stayed
rejected but the rejection feedback changed. Preserve the failed assertion.
Test a narrower explanation: distinguish pack rejection, cutoff, refusal
and acceptance for the two fixed payloads. Derive which stop guards are
present from the existing source-lowered predicates, ask Z3 for a change
of route with equal admission, and replay the returned input in the compiled
baseline, clean and adverse versions. Require exact agreement on per-arm
route observations and the set of 30 differing records on this batch.

## Results and decision

The source-derived clean guard comparison returned UNSAT on the six-cell
domain. Deleting the refusal guard returned SAT for a refused valid payload.
That counterexample replayed through the real compiled code. The revised
routing query also returned SAT for a refused malformed payload where
the two arms both rejected the reply. The original guard reported refusal;
the changed code reported pack validation errors. The fresh witness
`6000000` executed only its first event.

| Refused payload | Clean guard | Adverse guard | Admission-only comparison |
| --- | --- | --- | --- |
| Valid Java pack | Reject with refusal feedback | Admit | Detects the change |
| Malformed pack | Reject with refusal feedback | Reject with pack-validation feedback | Misses the change |

The three full adapters replayed 92 histories apiece, including all 59
distinct words proposed in the selected guided-hybrid seed. Baseline and
candidate records agreed on all 92. The planted edit changed 30 records.
The initial Boolean check failed to explain seven changes in attempt and
feedback fields. After the dated amendment, the four-way routing model
predicted the per-arm reasons on both payloads and identified all 30
differing records. The independent SG2 shared-wrong-result control
disagreed with five compiled cells per clean arm.

This qualifies the routing observation for these two fixed payloads and
the stated stop cases. It does not model arbitrary validator messages or
prove equivalence of the complete retry loop. The five-event and expanded
six-cell results refer to different projections. Keep the scripted
model, supplied event meanings, curated payloads and Linux-only replay
visible when transferring the design. The historical size gate still stands:
the original change removed 41 tokens across four files, below its frozen
1% requirement. [R225](../2026-12-13/03-reply-scope.md)

The [receipt archive](sg20/receipts.tar.xz) contains all three sets of
concrete records, actual solver queries and responses, source-fragment
probe log, outcomes and first failed assertion. The [full adapter replay](sg20/guard_transfer.py)
and [routing check](sg20/routes.py) reproduce the comparison. See the
[design draft](../../../.kiro/specs/solver-guided-reduction/design.md) for
how a replay disagreement revises the observation model.
