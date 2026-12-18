# R413 · Native mutation runs identify both original workers

- Written 2026-12-18 at 21:49 CET. Setup began at 21:43:06, runs ended at 21:44:47 and replay passed at 21:46:44.
- Preregistered [H-ULS-342](uls-native-attempts/protocol.md) follows [R406](75-original-worker-selection.md).
- Partial evidence for [Group B](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates), criteria 4.1, 5.1–5.4 and 6.3.

## Decision and hypothesis

A real native mutation plan now ties both original test commands to
independent worker output. R406 generated the attempts outside the
driver. Here the driver chose the mutation and ran the test in each
copy. Require the exact planned bytes, actual caller, original test,
ordered effects and agreement with R406 on the two unchanged runs.
Any substituted evidence accepted by the verifier defeats this claim.

## Frozen inputs and method

Use the [replay kit](uls-native-attempts/README.md), pristine upstream
MIT distributions and original test entries from R406, a same-name
copy outside the import path and acdc445b's native debug driver.
Its reviewed inventory covered each distribution. The external
configuration named the implementation file, function and test.
Python discovery had hit the read limit. No complete discovery digest
was claimed. The installed AVA dependency was outside the copied
project. The old Node image lacked glibc 2.32 through 2.34. After
this version check the unmodified Node 16.20.2 executable ran in
the pinned Python container. One installation per target and one
native run each with networking disabled. No project retry.

The driver recorded the inventory snapshot and a digest over the
command including a fresh run identifier. Each test invocation
created a separate event identifier. Compare the command, source,
test, configuration, import chain, times, worker, loaded paths,
observations and reconstructed negation against the receipt and
the upstream inputs. Check the actual exception separately from
the Python profiler's return event.

## Evidence and results

| Project | Clean, changed and restored calls | First difference |
| --- | --- | --- |
| more-itertools 10.5.0 | 5, 1, 5 | Negating the check at line 2942 left the cursor unset. Addition raised TypeError on line 2945 during test line 3370. |
| yocto-queue 1.1.1 | 3, 1, 3 | Negating the head check at line 27 selected the missing tail. Assignment raised TypeError on line 28 during test line 6. |

The actual runner classified both mutants as killed. The original
tests passed again. [Raw output and audit](uls-native-attempts/results.tar.xz)
contain 18 executed calls over six invocations. Both unchanged arms
matched R406. The audit refused 36 changed inputs across six classes.
Replay reproduced the report digest. The failure prefixes retain only
executed events. The 228 new Python lines cost 10,991 bytes plus 98
reused observer lines and R406 setup. The archive is 10,724 bytes.
Scratch used 406,424 KiB. No model or solver ran.

## Limits and COBESY check

The caller and namesake assumptions are still supplied. The negative
control adds a second possibility where the two observed outcomes
disagree. It does not infer a runtime dispatch set. The test command
identifies the adapter invocation. Its digest alone cannot authenticate
observer bytes or cause ordinary readers to check the event files.
The Python profiler associates its loaded paths with disk hashes.
JavaScript hashes the worker scripts. Traces are confined to these
methods. No production observer was added.

Retain [R409](78-missed-input-repair.md) separately. Returning to the
original file after a caught mutation is a cleanup check. A protected
repair requires the original missed input, intervening failure and
current repaired attempt together under the same verified selection.
This trial leaves that link and ordinary publication open. B remains
at revise.
