# R254 · Four stream-comparison edits survive the existing suite

Written and executed 2026-12-14 UTC. The first calibration ran from
15:45:24 to 15:45:36 UTC. This panel qualification follows
[R253](12-training-mutant-feedback.md) under the approved
[solver-guided design](../../../.kiro/specs/solver-guided-reduction/design.md).
The protocol and substitutions were written before the first run in the
same working tree. The author knew the four directed cases.

## Decision

Freeze this panel for a paired comparison. All four functional edits survived
the five ordinary tests, each had a distinct public signature, and none of
the 20 random batches detected all four. How much headroom the guided hybrid
has remains an empirical question. The [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md)
remains **revise**.

## Scope and method

At source revision 740311d, the [Rust library](../../../native/src/lib.rs)
exports [the stream monitor](../../../native/src/stream_monitor.rs).
Its [five integration tests](../../../native/tests/stream_monitor.rs) are its
only in-repository Rust callers found. The monitor groups payloads by sink,
concatenates them, compares commutative sinks by sorted lines, then checks
the order of events on the other sinks. The public observation is the
ordered list of findings, including kind, sink, text and byte-count witness.
This responsibility shares no implementation with the guide reply adapter.

The [protocol](sg22/protocol.md) specifies the input domain and rejection
criteria. An isolated Cargo package compiled the pinned library module and
unchanged test file. Its [Rust driver](sg22/main.rs) reads paired event
arrays from JSON lines and returns the serialized findings. The
[Python calibration](sg22/qualify.py) supplied the same 1,284 pairs to all
seven variants. Four directed cases established observability. The remaining
1,280 pairs came from 20 fixed seeds at 64 executions each. Python is
experiment tooling. Dashboard rendering, syntax analysis, the full native
crate, external callers and cross-platform behavior were outside the check.

## Results

| Compiled edit | Differing records out of 1,284 | Directed case exercising the edit |
| --- | ---: | --- |
| Count characters in the truncation witness | 2 | Drop one multibyte character |
| Collapse repeated commutative lines | 1 | Drop one of two equal lines |
| Collapse repeated sink names before comparing sorted sequences | 78 | Change the number of empty events on one sink |
| Reverse the ordered findings | 702 | Omit output on two sinks |
| Training edit omitting candidate-only sinks | 610 | Scored separately from the four held-out edits |
| Equivalent stable sort | 0 | All inputs agreed with clean |

One random batch detected one edit, 18 detected two, and one detected three.
Only the directed case detected the commutative line edit. The multiplicity
edit also changed the first directed case, so witnesses need not isolate a
single edit. No inputs or panel members were replaced.

## Replay and limits

From the repository root, set TRIAL to a new absolute scratch directory and
run `bash docs/research/2026-12-14/sg22/replay.sh`. The pinned Rust image and
extracted-package lockfile reproduce the build inputs. Setup requires a
registry connection. Tests and scoring run offline. The
[receipt](sg22/receipt.json) contains ordered input/output hashes, source
hashes, directed signatures and per-seed totals. The [first run](sg22/qualification.log.xz)
and [same-container-image repeat](sg22/repeat.log.xz) each passed 35 test
executions. The repeat reused the build directory and reproduced the receipt
byte for byte. Review and execution were in the foreground.

This qualifies the fixed panel against uniform sampling on a bounded
alphabet. The next group must measure control and treatment on fresh seeds.
AFL–SMT transfer, model fidelity, cost to first detection and whole-scope
code reduction have yet to be measured on this responsibility.
