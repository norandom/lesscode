# R260 · The ordinary step accepted a smaller stream comparison

Written and executed 2026-12-14 UTC, between 16:31 and 16:39. The
[protocol](sg28/protocol.md) extends the [different-code stream](../../../.kiro/specs/solver-guided-reduction/brief.md)
beyond the earlier accounting specimen. It builds on R255–R258's compiled
stream-monitor evidence and R250's [planning experiment](09-snapshot-plan.md).
The [approved design](../../../.kiro/specs/solver-guided-reduction/design.md)
keeps the candidate decision separate from the production feature gate.

## Decision

The Linux installed binary accepted a bounded reduction on a second real
Rust responsibility, recorded it, and accepted the recorded revision in a
fresh checkout. The three-file scope fell from 1,222 to 1,109 syntax tokens
(113 fewer, 9.25%) and 1,009 to 906 syntax nodes. Public records agreed on
all 26,584 distinct inputs. The change remains in the research specimen.

## Scope, baseline and candidate

The public module from 740311d and its original Rust integration tests were
built in the SG22 extraction. The library export and JSON-lines driver
were measured together with the whole stream monitor. The three call
edges from the driver into the public function and on to its two helpers
were identical before and after. The test binary exercises the library
directly. The driver is research apparatus included unchanged in both
token totals. The entire native workspace was outside this comparison.

The original collects chunk references in two maps, constructs a union
of sink keys and concatenates chunks before comparing each sink. The
candidate accumulates the two texts in one sorted map. Separate iteration
over baseline and candidate preserves their event order. This removes
the key union and two temporary chunk vectors per sink. The ordering
check and content-reporting helpers are unchanged. Physical lines across
the three files fell from 181 to 178. The separate test file grew by 12
lines for a regression covering chunk order and a candidate-only sink.
The regression preceded the production edit in the isolated Git history.
No dependency was added.

## What ran

| Check | Observation |
| --- | --- |
| Baseline and repaired candidate builds | Both compiled under the pinned Linux toolchain. Five original nextest cases passed on baseline; all six passed after pinning and on the repaired candidate. |
| Ordinary step plan | Complete. Four of five planted changes to the target function were detected on baseline. |
| Wrong append direction | The candidate prepended later chunks. A pinned test failed and ordinary step check refused the edit. The independent bounded replay found 13,903 public differences. |
| Solver witness | Z3 4.8.12 selected a candidate-only x stream with payloads `a` followed by `a\n`. The two compiled binaries reported different actual text. |
| Repaired append direction | The per-sink disagreement query was UNSAT. The 2,420 archived pairs and all 24,336 bounded commutative pairs, with 172 overlaps, produced zero differences. |
| Installed check | All eight checks passed, including the declared solver criterion. Four of four planted changes to the target function were detected on the repaired step. The two mutation inventories have different denominators. |
| Record and guard | The step was recorded as accepted. A fresh clone with the declared local base accepted the committed verdict. A later source change was refused. |

The declared criterion checks the worker's module digest and compares the
driver and manifest inputs with the baseline revision. Its string model
uses one arbitrary sink, three optional event positions on each side and
arbitrary string payloads. It compares deferred concatenation and incremental
accumulation, including key presence when an event has an empty payload.
The solver's adverse example was executed against both compiled binaries.
The ordinary refusal happened at the test stage. The adverse solver result
came from a separate criterion invocation. On the repaired step the ordinary
check itself ran the criterion. A missing rustfmt component initially
interrupted setup after pinning. Encoding the intended layout in the
candidate fixture removed that formatting dependency.

## Reproduction and limits

From the repository root, export TRIAL as a new absolute scratch directory
and run [setup.sh](sg28/setup.sh) followed by [run.sh](sg28/run.sh) with
bash. The scripts verify the installed lesscode-core, cargo-nextest and
Z3 inputs against SG11's hashes, fetch the locked dependencies, then run
offline in the pinned Linux image. Cargo uses its default targets.
The [receipts](sg28/receipts.tar.xz) include both public-output hashes,
the exact solver queries and answers, regression counts, plan, both verdicts,
ledger, guard outcomes and the disposable Git history as a verified bundle.

The fresh guard initially reported that the symbolic base main was missing;
that clone had only origin/main. Creating the local main ref at origin/main
made the accepted revision verifiable. This prerequisite is retained in
the replay. Solver semantics here were supplied and tied to the source by
the researcher. The installed planner did not derive them automatically.
Research scripts and the specimen build require Python and Cargo. The
candidate result therefore leaves the automatic extraction, installer and
cross-platform obligations in the [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md)
at **revise**.
