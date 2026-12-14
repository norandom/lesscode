# R255 · Candidate-only sink feedback did not improve held-out detection

Written and executed 2026-12-14 UTC. The first paired search ran from
15:49:37 to 15:49:40 UTC. [R254](13-stream-panel-qualification.md) froze
the target, panel, domain, seeds, budgets and threshold. The [SG23
protocol](sg23/protocol.md) froze the scheduling rule and target model
before search. This experiment evaluates transfer of the training intervention
from [R253](12-training-mutant-feedback.md) under the [approved
design](../../../.kiro/specs/solver-guided-reduction/design.md).

## Decision

Retain the guided hybrid as the control. Training exposed the candidate-only
sink error in every seed. The control detected 55 of 80 held-out seed–edit
combinations (68.75%) and feedback detected 53 (66.25%). The paired difference
was −2.5 percentage points, with a 95% bootstrap interval of [−12.5, +7.5]
over the 20 seed pairs. The preregistered ten-point gain and positive lower
bound were both missed. Only two seeds per arm found the whole panel.
The [production gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md)
remains **revise**.

## What was measured

The Rust public library and its stream-test callers remain pinned to 740311d.
The target takes two event streams, groups payloads by sink, compares their
contents and reports ordering differences. It shares no source with the
previous reply adapter. The Rust executable returns ordered JSON findings.
An instrumented build additionally reported counts and the last candidate
payload from the actual grouped vectors. The LibAFL queue held concrete
pairs. The Python generator retained new aggregation cells and public
(sink, finding kind) observations. At charges 33 and 49 it asked native Z3
to fill an unseen aggregation cell, decoded the six-slot assignment and
checked the executed trace. Z3 modeled those cells only. Python, the queue
binary and Z3 were research tools. The fixture uses no external service.

Each arm received two free starts and 64 charged monitor executions per
seed. A training replay repeated the first eligible clean observation. When
the public output changed, the next clean comparison repeated a candidate
event on the affected sink. The follow-up consumed another charge. The
raw stream was sealed before held-out edits entered the scoring workspace.
The same researcher knew R254 and worked in the foreground. Generation
never read its labels, qualification examples or scores.

| Held-out edit | Control seeds detecting / 20 | Feedback seeds detecting / 20 | Median first charge when detected, control / feedback |
| --- | ---: | ---: | ---: |
| Count characters in the dropped-byte witness | 6 | 6 | 34 / 20 |
| Collapse repeated commutative lines | 9 | 7 | 20 / 27 |
| Collapse repeated sink names before order comparison | 20 | 20 | 2 / 2 |
| Reverse the ordered findings | 20 | 20 | 3 / 3.5 |

The aggregate difference comes from two fewer detections of the commutative
line edit. The per-seed differences ranged from −50 to +25 points. These
four fixed edits are the population for the reported comparison. Conditional
first-hit medians exclude undetected seeds.

| Across 20 seeds | Guided hybrid | With training |
| --- | ---: | ---: |
| Clean executions, including starts | 1,320 | 1,300 |
| Training executions | 0 | 20 |
| Duplicate clean proposals within a seed | 7 | 14 |
| Median reached aggregation cells (192 possible) | 81.5 | 76.5 |
| Solver assignments confirmed in executed monitor state | 40 | 40 |
| Queue selections using a previous solver witness as parent | 21 | 25 |

The 2,640 records contained 2,420 distinct concrete pairs. The scorer
checked each online public response against an uninstrumented binary.
The stable-sort equivalent agreed with clean on every distinct pair.
The five original nextest cases passed on all seven uninstrumented variants.
A second search reproduced the ordered decisions, queries and answers
byte for byte. A separate timed replay also matched. Median times from the
first start's logged response through charge 64 were 63.32 ms for control
and 61.19 ms with feedback in that replay. These are descriptive same-host
measurements. The primary comparison uses execution counts.

## Reproduction and limits

From the repository root, export TRIAL as a new absolute scratch directory.
Run the scripts below with bash in order. Setup fetches locked dependencies
and checks the hashes of Z3 and cargo-nextest. Subsequent containers run
offline. The separate timing pass takes an independent copy of the clean
generation inputs.

1. [setup.sh](sg23/setup.sh)
2. [generate.sh](sg23/generate.sh)
3. [repeat.sh](sg23/repeat.sh)
4. [score.sh](sg23/score.sh)
5. [timed.sh](sg23/timed.sh)

The [summary](sg23/summary.json) and [raw receipts](sg23/receipts.tar.xz)
include the paired differences, first-hit charges, sealed stream, all 80
SMT queries and answers, timing rows and execution logs. The scorer
reran every query and checked the decoded assignment, observed goal,
queue admission and public record. The retained archive was extracted
and compared with the scored results.

Both same-host repeats reused build artifacts. The experiment used an
extracted public module, bounded payloads and a hand-written scheduling
rule. It provides no estimate across arbitrary responsibilities. There is
room on this panel, but these data do not justify another tuning pass scored
as a fresh test on its known labels. A follow-up can examine missing
line-content distinctions in the current aggregation model as exploratory
work. A claim of generalization needs fresh held-out evidence. Cross-platform,
C/C++, different-code and end-to-end reduction evidence remain open.
