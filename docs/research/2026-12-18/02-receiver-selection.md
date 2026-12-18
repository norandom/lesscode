# R333 · The generated Java check followed the queue in both call orders

**Keep the design at revise.** A receiver check recovered the missing
Java case and retained the other four. All five generated checks caught
state faults on the runnable inputs. The Java repair reached local
publication despite two mutation timeouts. Neither timeout establishes
detection. Keep those outcomes open even though the independent test
confirmed the repair.

H-ULS-251 follows [R332](01-generated-checks.md) for A.3, B.1–3,
C.1–3 and D.1 of the [assignment](../../../.kiro/specs/unified-language-support/remaining-work.md).
See [group 251](../../../.kiro/task_251_handover.md) and the
[gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#receiver-selection).
The [protocol](uls-resolution/protocol.md) was frozen at bd01e697,
the native overlay at 92707f0f, the [controls](uls-resolution/controls.py)
at 3e3a3f13 and the [reference results](uls-resolution/frozen.tar.xz)
at eaa82631 before revealing any comparison inputs to the container.

## Hypothesis and falsification

The Commons Collections test uses add on a list and a queue.
The earlier generator took the first call. If construction is a
useful discriminator, it should prefer the queue in either order,
locate an existing read on the same variable and withhold a check
after a new assignment. A wrong selection, missing method entry
inside the generated operation, unstable observation, missed fault
or stale acceptance defeats the associated claim.

The [replay kit](uls-resolution/README.md) reuses the known
[R331 inputs and adaptations](../2026-12-17/uls-unseen/inputs.md),
R332 generator, offline Linux environment, experimental grammar
and receipt patches on the 9130349 export. The prior findings and
the client idioms were known. The five independent clients remained
outside the experiment until the checks were frozen. No production
dependency, dirty source, random sample or solver result was used.

## Static proposals and observed calls

The [native pass](uls-resolution/receiver.rs) locates the enclosing
class or implementation, retains same-name uses in the selected
test and inspects assignment nodes. It proposes a simple receiver
whose constructor name matches the enclosing type. It keeps the
constructor expression and source lines. It also checks for another
assignment before the read. The [overlay](uls-resolution/wire.py)
allows a literal membership read and preserves the generic argument
cast. It narrows the Rust import guard. Static commands ran with
an unavailable PATH.

| Runnable slice | Uses in selected lead | Construction → call → read lines | Observation | Entries inside generated operations |
| --- | ---: | --- | --- | ---: |
| more-itertools | 5 | 3369 → 3370 → 3371 | next(s) after a zero move returned 0 → 1 | 6 |
| yocto-queue | 14 | 7 → 8 → 9 | Empty string → undefined on dequeue | 6 |
| typescript-collections | 6 | 15 → 31 → 32 | Size 3 → 4 with a zero head | 6 |
| Commons Collections | 4 | 29 → 35 → 37 | Same null exception, membership of A true → false | 5 |
| arrayvec | 2 | 9 → 10 → 11 | Same capacity error, hello world → empty | 4 |

The first three Java calls used ArrayList. The selected fourth
call used CircularFifoQueue through the Queue interface. A separate
fixture initialized the queue with the same three values via
Arrays.asList and moved the list writes to the end. The call at
line 32 became the first add. Both orders produced the same
reference and exposed the same missing member on the fault.
The five main checks cover 22 variants and 27 delimited method
entries. The reordered Java check adds five entries. An exact
entry count and equal output support the tested executions only.

The first trace reader incorrectly required adjacent intervals.
Java initializes each queue using addAll. Three additional entries
between variants belong to construction. The [correction](uls-resolution/resume.py)
at 3089534b requires all three per variant, four original test calls
and exactly the predicted count inside each interval. It reused the
original logs without rerunning the completed comparisons. The
first failure is retained. The separate Java recovery briefly
overlapped the independent Python reference checks.

Python, JS and Rust yielded templates on the original test selections.
The Rust extern crate false alarm was removed. The original TS pair
of queues and legacy Java test still prevented generation. The Rust
mixed file and opaque macro remain unresolved. Keep the original and
adapted populations separate. On runnable slices all five recovered
a moved test and a renamed variable. All refused the missing test,
duplicate declaration, stale snapshot, helper collision and missing
nearby read. Ten self-assignments, one before each operation and one
between each operation and read, caused refusals. They demonstrate
conservatism even where the object identity would be unchanged.

A constructor spelling can identify another module's type. The
pass recognizes only selected fixture syntax and simple writes.
It does not prove import resolution, identity across aliases,
Java overloads, trait dispatch, arbitrary fixture order or lack
of dynamic rebinding. It proposes one witness and retains other
uses. No general dispatch claim follows. Keep the five earlier
divergent dispatch examples, helper conditions and SG56 obligations.

## Protection, integration and costs

Every selected original suite passed on its assigned fault. With the
generated assertions all five passed on reference, extra newline,
rename and exact repair and failed on the fault. The independently
written clients confirmed all five differences. The Java null
insertion still threw NullPointerException. The reference retained
A while the fault lost it. The generated test distinguished the two
using contains on the queue. R332 had stopped on the list.

The uuid v3 comparison retained the first changed handler argument
behind an equal response on the compensating pair. Both endpoints
were restored on repair. Four builds passed the 19 isolated tests
and direct handler control. Keep the invalid namespace and missing
module failures. The static JS scan lacked the v3 declaration and
the TS reader still rejected the type export. This remains a
separate integration check with a supplied stimulus.

The overlay adds 106 and removes five native lines from the R332
generator, growing it from 183 to 284 physical lines. The selector
and CLI wiring are reused. The dev tool grew from 38,684,368 to
38,798,160 bytes (+113,792, 0.29%). New support and diagnostic
files total 323 lines. They adapt R332's 72-line reference driver,
26-line measurement helpers, 36-line direct challenge and 153-line
audit, retaining the [earlier support costs](01-generated-checks.md#cost-and-interpretation).
The five emitted checks total 173 lines and 5,787 bytes against
43 lines and 1,226 bytes for the five manual clients. Java accounts
for 37 new emitted lines. This replaces one remaining manual fault
detector in the controlled setting. No shipped code disappeared.
The usefulness target for fault detection was met. Compression
and installed qualification remain unproven.

## Native evidence and timing

Each protected fault was refused. Each exact repair linked to that
refusal, recorded one ledger entry and passed guard. Both commands
then refused a changed source in all five cases. The criterion used
a separate focused execution. The [archive](uls-resolution/records.tar.xz)
and [audit](uls-resolution/audit.txt) preserve the provisional
observations and Git histories. Counts below describe the repair.

| Target | Sites | Without operator | Killed | Survived | Timeout | Commands | Summed seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Python | 6 | 2 | 4 | 1 | 0 | 30 | 141.800 |
| JavaScript | 7 | 1 | 5 | 1 | 0 | 42 | 9.428 |
| TypeScript | 7 | 4 | 3 | 0 | 0 | 54 | 90.745 |
| Java | 16 | 3 | 10 | 2 | 2 | 54 | 136.143 |
| Rust | 20 | 17 | 4 | 0 | 0 | 30 | 103.143 |

Sites can have multiple mutations. The Java baseline had ten kills
and four survivors. The repair retained ten kills. Two survivors
gave way to timeouts. Its run reported `incomplete: false`. The
[comparison](../../../native/src/step/check_runs.rs) checks for an
increase in unnoticed faults. That condition did not fire. Keep the
historical acceptance and withhold the design's completeness claim.

The [diagnostic](uls-resolution/diagnose.py) frozen in d347fe74
reconstructed both mutation digests. Mutant 10 changed the inclusive
end check on line 248 to a strict comparison. Mutant 11 removed
the reset on line 249. Both let the cursor reach three in a
three-slot queue. Inserting D after A, B and C removed A and threw
ArrayIndexOutOfBoundsException. The generated handler caught that
runtime exception and still queried membership of A. The iterator
wraps its index before it can equal the invalid end. A bounded
inspection yielded B, C, null twice and still reported another
element on both mutants. The reference yielded B, C, D and stopped.
This explains the stall without rerunning or reclassifying either
outcome. Limit future probes after unexpected exceptions and keep
an external deadline even for apparently simple reads.

Executed and written on 2026-12-18 UTC. The build ran 08:05:02–08:06:08.
[Focused nextest](uls-resolution/nextest.txt) passed 17 selected
tests and skipped 232. The 210 logged commands ran 08:06:36–08:15:11.
The archive replay produced the same five Git heads and byte-identical
input logs. The original controller output for the final replay diff
was unavailable after context recovery. No third audit was run.
