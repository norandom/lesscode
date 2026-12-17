# R309 · Python tests passed while the caller lost the stream position

**The ordinary step accepted a change that left the stream at zero
after success and failure.** An added cursor assertion caught it.
The reviewed planner stored the requested observations and marked
all eight Python file entries unsupported. The solver version check
passed. Keep the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#python-caller-state--2026-12-17)
at **revise**. No target has demonstrated the full
[language support minimum](../../../.kiro/specs/unified-language-support/alignment.md#language-support-progress--2026-12-17).

- Written 2026-12-17 at 07:33 UTC. Setup began at 07:20 UTC.
  Recorded commands ran from 07:23:32 to 07:32:06 UTC that day.
  Archive replay and negative checks finished at 07:33 UTC.
- H-ULS-I follows [R308](../2026-12-16/19-reading-execution-evidence.md),
  [R303](../2026-12-16/14-ordinary-checked-steps.md) and
  [R300](../2026-12-16/11-bindings-and-effects.md). Bounded study
  under [limits](uls-cursor/limits.md) at a89f80c and the
  [protocol](uls-cursor/protocol.md) at a717d57.
- [Requirements 3, 4.1–4.3, 5, 6 and 9.6–9.7](../../../.kiro/specs/unified-language-support/requirements.md)
  inform the study. Only requirements are approved.

## Claim and disproof

Can the ordinary workflow carry the test outcome, an ordered comparison
of state visible to a caller and an unresolved signer choice in the same
attempt? A passing test run with a missed cursor difference defeats the
claim. Require both the state change and unchanged error. A trace of
one signer cannot settle the others. Withholding the cursor must leave
that comparison open while preserving independent differences.

## Frozen comparison

Start at 1f8e888 with native tree
`97c161ad77262cb09706a75a78ae4da4fd484e49`. The 42 unrelated paths
retained manifest SHA-256
`0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2`.
The [27 inputs](uls-cursor/inputs.sha256) reuse itsdangerous 2.2.0
under BSD-3-Clause at 096c8d42545d3b68ea21a4f890fb2b2d8979c0bd.
See [Group A](../2026-12-16/uls-a/protocol.md) for provenance and
[R303](../2026-12-16/uls-c/README.md) for scope and exclusions.
Use eight product files, test_serializer.py, the earlier observer
and R303's additional test. The complete upstream suite was outside
scope. The [kit](uls-cursor/README.md) includes the
[controller](uls-cursor/study.py), [tool hashes](uls-cursor/tools.sha256),
[Python source digest](uls-cursor/python.sha256) and
[raw archive](uls-cursor/results.tar.xz).

The frozen 2.5.1 core used the Python pack. Project tests used
CPython 3.11.2, pytest 9.1.1 and pytest-xdist 3.8.0 with two workers.
Five separate main branches preserved the original declaration and
two earlier histories. The equivalent control committed the frozen
trailing newline. The repair retained the test addition and restored
the original product bytes. The engine used separate work directories.

## What changed for callers

Serializer.load at serializer.py:347 calls loads with f.read().
The edit substitutes f.getvalue(). The BytesIO streams start at
zero. Both versions return 7 on the valid input. Both raise the same
BadSignature for three invalid bytes with the default signer. The
alternate signer's unsign returns bytes for 7 on that same invalid
input. The [profile and plain runs](uls-cursor/direct.txt) agreed.
The cursor already differed at entry to unsign, before the exception.

| Case | Direct suite | Final cursor on valid, invalid, alternate | Native step |
| --- | --- | --- | --- |
| Original 600816e | 41 passed | 29, 3, 3 | Accepted |
| Equivalent 412f7b3 | 41 passed | 29, 3, 3 | Accepted |
| Fault 79e1128 | 41 passed | 0, 0, 0 | Accepted |
| Same fault with test b6246af | 41 passed, one failed | 0, 0, 0 | Refused |
| Repair a5c836c | 42 passed | 29, 3, 3 | Accepted |

The fault also assumes a stream that provides getvalue. No inference
extends to all streams or signers. With only the invalid stream's
last cursor withheld, the [external projection](uls-cursor/project.py)
left that field absent. Comparison with the fault retained the two
other differences. The native command never received these observations.

## What the engine established

Discovery visited nine Python files. It found test_file at line 119
as an unresolved alternative. The two seeds left self.loads, f.read
and signer.unsign unresolved. The loads seed resolved want_bytes
to encoding.py:11. In a separate ten-file scope with the observer
and its unrelated namesake, loads had two candidate want_bytes edges
and four unsign edges. The edge list includes definitions from the
test and observer. Only the profiled calls establish which ran here.
The two scope receipts were byte-identical across the edit, with
185 edges. The 35 reported write sites in serializer.py were unchanged.
None named line 349.

In [ordinary checking](uls-cursor/ordinary.txt), each successful
side freshly killed its one argument swap. No state frame was declared.
The [frame check](../../../native/src/step/check.rs) can check listed
writes against an allowed frame. The pass here supplies no cursor
comparison. Both protected workers failed on the manual assertion
`0 == 3` before candidate mutations. No faulty step was recorded.

## The first unsupported step

A separate disposable base included the observer and projection
sources. Its policy requested the return or error, stream cursor
and signer selection for each of the eight files. This exercised
the existing declaration route without adding an adapter. No
external answer was submitted. The [obligation](../../../native/src/step/obligation.rs)
preserved the request and all eight unsupported entries before the
mutation run finished. The selected [Rust adapter](../../../native/src/adapters/rust/mod.rs)
was rust-trial-thresholds-v1. The effects field was null. The pinned
Z3 version check succeeded. No solver proof covered Python.

The [planner](../../../native/src/step/plan.rs) continued into
ordinary mutations. Its configuration named load in serializer.py
but omitted the other seven files from the function map. The
ordinary check explicitly gave them empty lists.
[Selection](../../../native/src/adapters/driver/functions.rs)
keeps all sites for an omitted file and none for an empty list.
Only one of the 115 completed rows was in serializer.py.

At the frozen 240-second limit the wrapper returned 124. The run
was void with 60 killed and 55 surviving rows. Both worker source
trees were restored. There was no final plan or submission. Those
partial counts establish neither protection nor a final native
verdict. The earlier coverage decision is independently available
in review-work/obligation.json. Stop here. No narrower rerun or
reviewed check followed.

## Verification and cost

The [audit](uls-cursor/audit.py) verified the Git histories, source
and test bytes, direct outcomes, structural queries, fresh native
mutations, thirteen frozen review inputs and the unsupported
obligation. [The transcript](uls-cursor/audit.txt) replayed twice
from fresh extraction. [Separate changes](uls-cursor/challenge.py)
exchanged the trace and accepted verdict and changed one coverage
claim. [Each failed](uls-cursor/challenges.txt). The
[decision log](uls-cursor/decisions.md) records inspection errors
and the replay path correction. No experiment was repeated.

The five direct suites took 8.09 seconds, ten observations 0.63
seconds and five ordinary checks 139.54 seconds. The reviewed
plan used a different mutation scope, so a speed comparison would
be misleading. Each offline container had two CPUs and 2 GiB.
Scratch including replay measured 107,636 KiB.

The controller, external projection, audit and adverse controls used
142, 20, 209 and 32 physical lines, 403 new lines total. Reused
support included the 54-line runner, 42-line observer and 12-line
test. No ordinary command combined the test outcome, cursor comparison
and dispatch uncertainty. No manual evidence was displaced. No
compression, production dependency, installed platform or adoption
claim follows.

## Decision and next gate

Keep the [provisional design](../../../.kiro/specs/unified-language-support/design.md#python-caller-state)
open. The missing capability is selection of a suitable observation
provider with a precise description of any unsupported effects.
Before changing production planning, test selection separately on
the actual Python request and the positive and negative Rust controls.
Require the same reviewed input scope and explicit handling of absent
and empty function entries. A missing provider must remain visible
without spending a full mutation budget to rediscover it. Preserve
ordinary evidence and the existing Rust obligation.
