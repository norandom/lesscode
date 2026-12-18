# R409 · Two faults survived the original suites and failed protected regressions

- Written 2026-12-18 at 19:43 CET, executed 19:40:31–19:42:40 CET
- Status is bounded protection evidence for [B and C](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
- Preregistered [H-ULS-337](uls-protected-workers/protocol.md) follows [R406](75-original-worker-selection.md)

## Decision

The original Python and JavaScript suites missed a public input fault
each. A regression caught each fault and failed again on an intervening
edit. Both repairs restored the observed reference state. Keep the
observations for the current inputs. The ordinary publication gate
stays open because the harness supplies the selection and history.

## Hypothesis and falsification

R406's original tests already rejected the faults. Change the cursor
only on a forward offset of one, and drop the queue head only on
undefined. Require both suites to miss their change, the new tests
to distinguish the public result, divergent implementations behind
the same caller, and the same protected test to pass after repair.
Any wrong outcome, absent worker identity or accepted wrong history
rejects the corresponding claim.

## Inputs and method

Start from [R406's upstream identities](uls-selected-workers/README.md)
on 85261a25 in two fresh copies. Exclude unrelated edits. Use the same
images, MIT distributions and AVA lock, the pinned Python dependencies,
one installation per runtime and eight offline commands per language.
The [replay](uls-protected-workers/README.md) includes the exact faults,
added assertions, runner and independent archive audit. The original
suite and protected suite run without the observer. Five instrumented
test executions per target select the clean implementation, faulty
namesake, changed original, intervening change and restored original.

## Evidence

| Target | Original suite on clean and faulty code | First observed difference and public failure | Repaired suite |
| --- | --- | --- | --- |
| Python | 663 passed, one skipped each | Internal seek received zero instead of one. The next element was zero. | 664 passed, one skipped |
| JavaScript | Six AVA passes and tsd success each | After head assignment the queue still had no head. Iteration yielded an empty sequence instead of one undefined element. | Seven AVA passes and tsd success |

The [chain records and raw outputs](uls-protected-workers/results.tar.xz)
contain 16 distinct attempts. For each caller, selecting the alternate
implementation changed the loaded path and state while holding the test
and original module bytes fixed. Comparing those possible traces withheld
the joint result. The harness rejected a different refusal origin and
a stale parent for each repair. No setup correction or retry of a failed
trial. The intended second faulty edit was part of the frozen sequence.

## Limits, costs and COBESY check

The caller selects between implementations through an explicit
environment value. The observer knows which script to watch. The
assertion distinguishes undefined occupancy. JSON array conversion
alone loses the distinction between undefined and null. Python records
loaded frame paths and file hashes. The runner supplies source edits,
test selection and history checks. No automated fault generation,
native attempt identity, solver coverage, ledger or committed guard
is established. Carry the protected sequence into the native selected
workflow before crediting production behavior.

The new runner, staging and audit add 185 physical lines. They reuse
R406's setup, installer and workers plus R377's added regression.
Raw outputs total 67,560 bytes. The archive is 7,640 bytes. The
286,052 KiB trial tree was removed. No product or dependency change.
