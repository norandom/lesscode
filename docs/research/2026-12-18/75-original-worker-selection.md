# R406 · Original tests identify both callers and their changing state

- Written 2026-12-18 at 19:39 CET, executed 19:31:28–19:34:03 CET, replayed at 19:36
- Status is partial for [B](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
- Preregistered [H-ULS-334](uls-selected-workers/protocol.md) follows [R404](73-integrated-capability-preflight.md)

## Decision

A shared offline producer matched 28 actual cross-file calls in eight
fresh test attempts. Original test bytes were sufficient to expose these
two faults. B stays blocked. The observer uses reviewed call shapes
and the current producer is outside native attempt selection.

## Hypothesis and falsification

R404 could not transfer adapted test identities. Use actual worker
frames and loaded paths on both distributions. Require the predicted
state difference and public failure, stable equivalent and restored
effects, and refusal of missing or substituted evidence. Any mismatch
or accepted adverse record invalidates the corresponding claim.

## Inputs and method

Use 85261a25's [pinned R347 distributions](uls-inventory/dist/SHA256SUMS)
and the [R357 lock](uls-js-original/evidence/package-lock.json), excluding
checkout edits. Both upstream distributions include MIT terms. The
[kit](uls-selected-workers/README.md) records setup, tool images and
commands. Use Python 3.12 with pytest 8.3.4 and xdist 3.6.1 and Node
16.20.2 with the locked AVA. One installation each. Only run the two
selected tests. Keep a second unloaded source declaring the same method.
Use a fresh worker and attempt per arm. The [producer](uls-selected-workers/produce.py)
uses the reviewed imports, caller lines, actual frame locations and
ordered states. It reconstructs the source edit from the frozen original.
There is no solver, learned selection, or transplanted worker result.

## Evidence

| Target | Original, equivalent and restored | Fault |
| --- | --- | --- |
| more-itertools 10.5.0, SeekableTest.test_relative_seek | Five calls each. Swapping the max operands preserved cursor and cache observations. | Replacing max with min selected index zero and returned the wrong first element. Python stopped after one call. |
| yocto-queue 1.1.1, original .enqueue() | Three calls each. Parentheses on the head assignment preserved the observations. | Assigning undefined left a tail without a head before size increment. The first dequeue lost the unicorn. AVA still executed all three calls. |

The [raw results and partial records](uls-selected-workers/results.tar.xz)
include the eight unique attempts and 48 refusals. Each record rejected
a supplied unresolved alternative, namesake substitution, missing state,
mixed identity, changed source digest and removed obligations. Offline
replay reproduced the 30,734-byte records file. No retry. The six scripts
add 329 lines and 14,714 bytes. They reuse R393's profiling approach
and R377's Inspector approach with original tests and new capture logic.
Raw logs, metadata and events total 40,834 bytes. The archive is 5,552 bytes.
No product code was removed or added. The 281 MiB scratch tree was removed.

## Limits and COBESY check

Python associates loaded frames with on-disk hashes. JavaScript hashes
the scripts returned by Inspector. These observations cover the chosen
tests and positions. The unimported copy has the same initial bytes.
The ambiguity check supplies a second path and rejects multiple choices.
It does not derive competing runtime outcomes. These tests already caught
both faults, so restoring the original files gives no evidence about
protecting a missed fault. Keep divergent dispatch, ordinary selection,
protected repair and publication open. Use the actual attempt records
for independent digest checks only.
