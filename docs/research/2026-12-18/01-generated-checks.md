# R332 · Generated checks caught four state faults and missed the Java receiver

**Keep the design at revise.** A native generator reused the selected
clients' setup and assertions to expose four differences that the
existing tests missed. Java stopped on a list operation in the test
fixture. The intended queue operation came later. A method name and
a nearby assertion do not establish which object the test exercises.

H-ULS-250 follows [R331](../2026-12-17/23-unseen-selection.md) for
A.3, B.1–3, C.1–3 and D.1–2 of the [assignment](../../../.kiro/specs/unified-language-support/remaining-work.md).
See [group 250](../../../.kiro/task_250_handover.md) and the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#generated-state-checks).
The [protocol](uls-generated/protocol.md) was committed at f9bf5521,
the [generator](uls-generated/amplify.rs) at 30cded13, the reference
driver at 817c0985 and the [sealed outputs](uls-generated/frozen.tar.xz)
at 596eefd7 before the comparison inputs entered the container.
The publication adaptation followed at def7b3f0.

## Hypothesis and falsification

A passing test may already contain the state observation needed to
catch a fault, yet omit the triggering input or call sequence. Find
a test lead, extract a setup prefix and a terminal observation, then
vary an argument, a setup input or the number of calls. Require two
matching reference outputs before generating an assertion. A missed
fault, wrong receiver, unstable reference, changed control or accepted
stale attempt defeats the respective claim. A compiler error or absent
test cannot count as detecting the fault.

This is a fixed evaluation on **known** examples. The researcher knew
the previous findings and inspected the tests before setting the bounds.
The generator never received an oracle expression, fault, case label or
expected value. Language branches recognize specific client idioms.
The result tests automatic execution on those idioms. It cannot
establish transfer to a further sample.

## Method and controls

The [replay kit](uls-generated/README.md) uses the isolated export of
9130349, its experimental patches and the [R331 populations](../2026-12-17/uls-unseen/inputs.md).
It keeps original and runnable slices separate. The native selector
reads syntax trees with no target runtime on PATH. The generator
starts at the first matching call in the single lead. It uses
line-based rules for the setup, test syntax and an asserted expression
within four lines. Terminal reads can consume state. Each variant
gets a fresh receiver. The generator emits the body and assertion
template. The driver inserts the observed string after two identical
reference runs. Neither the query nor the checks changed after
revealing the comparison inputs.

| Target | Source of the observation on the runnable slice | Distinguishing variant and result |
| --- | --- | --- |
| Python | tests/test_more.py lines 3370–3371, next(s) | A zero relative move returned the string 0 on the reference and 1 on the fault. |
| JavaScript | test.js lines 8–9, queue.dequeue() | An empty string could be dequeued on the reference. The fault returned undefined. |
| TypeScript | src/test/queueTest.ts lines 31–32, queue.size() | A zero at the head left size 3 after removal on the reference and 4 on the fault. |
| Rust | tests/tests.rs lines 10–11, the borrowed string | Repeating the append returned the same capacity error. The reference retained hello world and the fault emptied the string. |
| Java | CircularFifoQueueTest.java line 26, no usable observation | No check. The first three add calls belonged to the setup list. The queue call at line 35 was never selected. |

Of the unadapted source slices only Python and JS produced templates.
The TS queues competed, Java lacked a recognized direct test, and the
Rust guard refused an ordinary extern crate declaration as an observer
collision. This overstates the evidence of a collision. Keep the
mixed Rust file and macro gap from R331. The same runnable restrictions
and adapters as R331 were applied independently of the raw result.
The TypeScript setup inlines a local helper and uses a receiver typed
as any. The Rust client uses std and one selected test. No raw JS
execution under AVA or complete project suite is claimed.

All five runnable scopes refused a changed snapshot, a missing test
and a duplicate declaration. Moving the test preserved the four
templates and the Java gap. For each of the four templates an added
helper conflict stopped generation. Moving the assertion past the
search limit also stopped it. Exact restoration recovered the same
plan. Renamed receivers produced new checks with the original values.
These lexical checks cannot establish general helper binding.

The four templates cover 18 variants. All five original selected
suites passed on the fault. Each of the four generated checks passed
on the reference, an extra newline and exact repair. Each failed on
a different printed observation on the fault. The five independent
clients agreed on the presence of a difference, sometimes using
different inputs or reading another property. Java's independent
client caught the state loss behind an unchanged null exception
and passed again after repair. No generated Java check or related
native publication was available. The [frozen inputs](uls-generated/frozen.sha256)
separate that omission from the four tested results.

## Integration and limits

The [uuid 11.0.5 control](../2026-12-17/uls-unseen/cross.py) supplies
a v3 request and a deliberately compensating pair of edits. The audit
derives a reference from the sequence of loaded paths and arguments
and locates the first changed request without consulting file roles.
The launcher sent !example.com to the handler. Removing the prefix
inside the handler restored the UUID while leaving the changed request
visible. Repair restored both. Each build passed 19 isolated tests
and its direct handler check. Invalid namespace and missing handler
controls failed as expected. JS still lacked a v3 declaration and the
native TS reader stopped at index.ts line 1 column 7. The trace
comparison reuses an existing harness. It does not generate a
cross-language client or certify joint publication.

## Cost and interpretation

The [native generator](uls-generated/amplify.rs) adds 183 physical
lines and six inserted CLI lines to the R331 build. The new support
scripts total 369 physical lines. The reused selector is 126 lines.
The common driver, comparison helpers, runner, crossing and hook add
199 reused lines. The publication and criterion wrappers materialize
69 lines from R331. Include those in any replacement estimate. The
existing experimental grammar and receipt patches remain in the
binary. The dev build grew from 38,572,272 to 38,684,368 bytes
(+112,096, 0.29%). No production edits or new dependencies.

The four emitted tests contain 136 lines and 4,113 bytes versus
33 lines and 888 bytes for the corresponding independent clients.
That is 103 extra lines and 3,225 extra bytes. The manual Java
client adds ten lines and 338 bytes separately. No shipped code
disappeared. The prototype met the generator and support bounds
and fell short of the five-client automation target. It replaces
some manual test writing on known shapes. It offers no evidence
of smaller code or of complete behavioural coverage.

A nearby read may be destructive, may refer to a different object,
or may omit a relevant property. Text rendering can lose distinctions.
A stable reference can also preserve an existing bug. Keep the
original five dispatch uncertainties and SG56 obligations open.
Require a deliberate choice of receiver and use before generating
an assertion. A wider search window alone would still start with
the wrong object in Java. See the [scope decision](../../../.kiro/specs/unified-language-support/remaining-work.md#probe-generation-decision).

## Native checks and evidence

Written 2026-12-18 at 07:00 UTC. The [build](uls-generated/build.txt)
ran from 06:52:03 to 06:53:04 UTC on the first attempt.
[Focused nextest](uls-generated/nextest.txt) passed 17 with 232
skipped. Live commands ran from 06:53:32 to 07:00:20 UTC.
Both [audits](uls-generated/audit.txt) matched by 07:00:33.
The [records](uls-generated/records.tar.xz) retain 158 commands,
timings, test artifacts, mutation outcomes, traces and Git bundles.

| Target | Calls | Summed seconds | Sites / without operator | Mutants killed / survived on repair |
| --- | ---: | ---: | --- | --- |
| Python | 27 | 142.256 | 6 / 2 | 4 / 1 |
| JS | 39 | 9.823 | 7 / 1 | 5 / 1 |
| TS | 50 | 101.969 | 7 / 4 | 3 / 0 |
| Java | 15 | 6.353 | No generated test | Not run |
| Rust | 27 | 105.081 | 20 / 17 | 4 / 0 |

All four protected faults were refused during native testing with
the predicted difference in the worker logs. Each exact repair
passed check, recorded once and passed guard. Changing source then
invalidated both publication commands in each repository. Mutation
counts were identical before and after each regression on the
repaired source. Sites may yield several operators. Preserve the
two survivors and all unsupported sites.

The criterion trusts a separate focused run. The receipt is
provisional and lacks a discovery plan digest. Git and file hash
checks in the audit cannot certify that each worker loaded only
the approved inputs. Keep delivery, installed tooling and migration
open. No production task or phase approval follows.
