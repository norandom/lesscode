# R257 · Line-set feedback and a fresh four-edit panel qualify for paired search

Written and executed 2026-12-14 UTC. Qualification ran from 16:07:18 to
16:07:36 UTC. [R256](15-stream-line-history.md) identified inputs that
shared line counts while disagreeing on line values. The [SG25
protocol](sg25/protocol.md) froze the clean observation, all four new
substitutions, cost accounting and the next paired search before this run.
This group qualifies those inputs under the [approved design](../../../.kiro/specs/solver-guided-reduction/design.md).

## Decision

Use the new panel and observation in a paired comparison. All four fresh
edits survived the five ordinary tests. Each designated case exposed its
edit, and each edit had a distinct public detection signature across the
1,284 qualification cases, including comparisons with all four prior
held-out edits. The median random batch detected two of four new edits.
The [production gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md)
remains **revise** pending evidence of search benefit and whole-scope reduction.

## Observation and cost

The clean [Rust stream monitor](../../../native/src/stream_monitor.rs) at
740311d groups event payloads by sink and concatenates them before testing
commutative content. The [research instrumentation](sg25/observe.py)
compares the two sets of lines at that point for z. If neither stream has
a z event, both sets are empty. The bit uses only clean execution state.
The callers exercised here are the [ordinary integration tests](../../../native/tests/stream_monitor.rs)
and the pinned research driver. No product dependency or runtime changed.

On all 24,336 z-only comparisons (zero through three events per side, five
payloads), the bit agreed with the independent Python set oracle. Exactly
1,404 pairs had equal sets. Grouping the 156 individual histories by line
set and summing squared group sizes independently reproduced that count.
All 1,284 mixed-domain qualification calls also agreed, with equal sets on
625 calls. Removing the bit and tab from the observed output reproduced the
entire clean response byte for byte in both populations.

Twenty paired batches each replayed the same 1,280 uniform inputs. Median
batch wall times were 51.55 ms clean and 52.65 ms observed. The median
**paired** difference was +0.87 microseconds per comparison, with the
observed variant slower in 13 of 20 pairs. Individual paired differences
ranged from −9.01 to +8.53 microseconds per comparison. Emitting the bit
added exactly two bytes per call. This same-host measurement includes
the process, monitor and pipe traffic. The input JSON was serialized before
timing. It does not isolate the cost of the Rust set operations.

## Fresh edit panel

| Edit | Distinguishing case | Differing records / 1,284 |
| --- | --- | ---: |
| Treat the terminal separator as another line | On z, compare a line ending in newline with the same line without it | 8 |
| Report sorted lines as the expected text | On z, compare a newline-terminated line with a different value and inspect the witness | 16 |
| Classify a matching suffix as a truncated prefix | On x, compare `aaé` with `é` | 8 |
| Drop empty-payload events from the ordering check | Reverse two empty events on different ordered sinks | 10 |

Four directed cases precede the random pairs and earn no calibration yield.
Of the 20 uniform batches of 64 comparisons, four detected zero edits,
four detected one, nine detected two, two detected three and one detected
all four. These labels concern the complete ordered public record, including
the expected-text field. The equivalent control agreed throughout the
qualification batch. The eleven compiled variants each passed all five
original nextest cases.

## Reproduction and limits

From the repository root, set TRIAL to a new absolute scratch directory
and run `bash docs/research/2026-12-14/sg25/replay.sh`. The process fetches
locked dependencies before running offline in the pinned Linux image. The
[receipt](sg25/qualification.json) contains the observation totals, ordered
output and signature hashes, per-batch counts and raw timings. The
[input hashes](sg25/inputs.sha256) and [execution log](sg25/replay.log.xz)
identify the source and build. The foreground researcher knew the edits.

The next trial compares unchanged SG23 control admission with retention
of newly observed combinations of the z aggregation cell and the Boolean.
The protocol fixes 20 fresh paired seeds, two starts and 64 charged
executions per arm. It requires the generator to seal its clean input
streams before the scorer receives the panel. This group measured the
observation's cost and established calibration headroom. It did not measure
search yield on those fresh seeds. Platform transfer, other responsibilities
and the end-to-end reduction gate remain open.
