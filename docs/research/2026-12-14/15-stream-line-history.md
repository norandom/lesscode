# R256 · Counting distinct lines loses their identities

Written and executed 2026-12-14 UTC. The diagnostic ran from 15:54:23 to
15:54:40 UTC. This is an exploratory follow-up to the [paired stream
trial](14-stream-training-transfer.md) using the known SG22 line-multiplicity
edit. The [protocol](sg24/protocol.md) fixed the populations, partitions and
witness selection before replay. [Approved design](../../../.kiro/specs/solver-guided-reduction/design.md)

## Decision

The SG23 aggregation observations lose line-content distinctions that affect
whether a comparison exposes the edit. Adding line counts and distinct-line
counts separated all 28 exposing inputs in the archive from non-exposing
inputs there. Exhaustive comparisons on the commutative sink still placed
296 of 324 exposing inputs in mixed classes. Retain the guided control.
The [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md)
remains **revise**.

## A concrete collision

Compare the following on sink z. Each quoted string is one event payload.
The clean monitor reported content mismatch on both comparisons.

| Baseline events | Candidate events | Finding after the known edit |
| --- | --- | --- |
| `["a"]` | `["a\n", "a"]` | None |
| `["aa"]` | `["a\n", "a"]` | Content mismatch |

The candidate contributes two copies of the line `a`. Both baselines have
one line and one distinct value. In the first comparison, dropping repeated
lines makes both sides equal. In the second, the baseline line is `aa`.
Even the refined observation assigns the two comparisons the same key.
The clean public findings contain the original text. SG23 retained only
the sink and finding kind from those records.

## Replay and population

The [native monitor](../../../native/src/stream_monitor.rs) at 740311d
concatenates payloads in event order, splits the commutative sink text into
lines, sorts them and compares the two vectors. The known edit deduplicates
each sorted vector before comparison. The [five ordinary Rust integration
tests](../../../native/tests/stream_monitor.rs) exercise the public API.
No in-repository production caller was identified in the original survey.

The diagnostic replayed the clean, edited and stable-sort equivalent binaries
on the same concrete inputs. A positive means the complete ordered findings
differed between clean and edited. To test information loss, the original
key combines all three aggregation cells and the entire set of clean
(sink, finding kind) pairs for each comparison. This joint key retains at
least as much information as the isolated features used for novelty in SG23.

| Population and observation | Classes | Mixed classes | Inputs in mixed classes | Positive inputs in mixed classes |
| --- | ---: | ---: | ---: | ---: |
| Archive · original | 1,720 | 10 | 35 | 10 / 28 |
| Archive · add both line counts | 1,848 | 1 | 4 | 1 / 28 |
| Archive · also add both distinct-line counts | 1,859 | 0 | 0 | 0 / 28 |
| Exhaustive z · original | 120 | 29 | 21,896 | 324 / 324 |
| Exhaustive z · add both line counts | 374 | 68 | 7,436 | 324 / 324 |
| Exhaustive z · also add both distinct-line counts | 519 | 60 | 2,191 | 296 / 324 |

A mixed class contains both an exposing and a non-exposing input. Splitting
one large mixed class can create several smaller mixed classes. The count
of affected inputs shows the effect of refinement. The archive comprises
2,420 distinct pairs across three sinks. The exhaustive population comprises
every ordered pair of the 156 z-only histories of up to three events
over the frozen five payloads. Of those 24,336 pairs, 172 also occur in
the archive. Full input identity had zero mixed classes on both populations.

## Verification and limits

All three native variants passed the five ordinary tests. Forward and
reverse input order produced identical responses per input over the union of
26,584 pairs. The equivalent control matched every clean response. All
2,620 archived clean-response hashes and all 2,640 archived grouping traces
matched the diagnostic checks. Rust line counts and distinct-line counts
agreed with the analysis for all 156 single-sink histories. Full witnesses,
partition totals and ordered response hashes are in the [receipt](sg24/diagnosis.json).
Run `bash docs/research/2026-12-14/sg24/replay.sh` from the repository root
with TRIAL set to a new absolute scratch directory. The [execution log](sg24/replay.log.xz)
records the locked Linux build and nextest runs.

This characterizes one known edit on an extracted real Rust module. The
enumeration covers only the declared alphabet, length bound and single
commutative sink. A possible next experiment is to test a clean observation
that records whether the two sides share the same set of line values.
Freeze that observation, its cost and a fresh held-out evaluation before
measuring search yield. This diagnostic establishes neither search improvement
nor an end-to-end code reduction.
