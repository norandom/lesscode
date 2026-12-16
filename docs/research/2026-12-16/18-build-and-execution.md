# R307 · A checked test file changed before Node loaded it

**Both TypeScript workers verified the correct test bytes, ran a
different suite and accepted the faulty revision.** Moving the same
replacement before the check stopped both workers. The compiler
record also distinguished a byte-identical old file from a fresh
output. Keep the preflight result limited to the time of comparison.
The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#build-and-execution--2026-12-16)
remains **revise**.

- Written 2026-12-16 at 20:42 UTC. Setup began at 20:33 UTC.
  Recorded commands ran from 20:34:48 to 20:40:48 UTC that day.
  Archived replay and negative checks finished at 20:41 UTC.
- H-ULS-G follows [R306](17-test-selection.md) and
  [R305](16-executed-tests-and-modules.md). Completed the bounded,
  preregistered comparison under [limits](uls-emit/limits.md) at
  7b468ab and the [protocol](uls-emit/protocol.md) at c90d204.
- [Requirements 4.4, 6.1–6.3 and 8.2–8.3](../../../.kiro/specs/unified-language-support/requirements.md)
  inform the study. Only requirements are approved.

## What could disprove the claims

If compiler evidence distinguishes fresh output, leave the correct
regression bytes on disk but omit its root from compilation. A pass
would defeat the claim. A missing output or a replacement before
preflight must also stop the test. Conversely, if comparing the files
before launch establishes what ran, replacement after comparison must
either stop execution or leave the original suite in use. One observed
duplicate at the required path defeats that inference.

## What ran

Start at 8afa935 with native tree
`97c161ad77262cb09706a75a78ae4da4fd484e49`. The 42 unrelated paths
retained manifest SHA-256
`0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2`.
The [24 pinned inputs](uls-selection/inputs.sha256) reuse R303's
[histories](uls-c/receipts.tar.xz) and [source slice](uls-c/inputs.tar.xz)
of uuid 11.0.5 under MIT. The nine TypeScript production files around
v4, v4.test.ts, added failure.test.ts, options, lock and exclusions
are the same as in R306. [Tool pins](uls-execution/tools.sha256)
cover core 2.5.1, Linux x64 Node 24.22.1, TypeScript 5.0.4, Node types
22.8.7 and undici-types 6.19.8. The [replay kit](uls-emit/README.md)
links the original commands, [archive](uls-emit/results.tar.xz),
[decisions](uls-emit/decisions.md) and [audit](uls-emit/audit.txt).

The [original CLI](uls-c/runner.sh) compiled four independent
references. The [new compiler invocation](uls-emit/emit.cjs) used
the same options with the TypeScript program API. It removed the
previous manifest, hashed each test's bytes in the compiler write
callback and wrote the record on success. A separate copy preserved
the build ID, roots, worker directory, times and test digests.
[Preflight](uls-emit/select_tests.py) derived the expected paths from
src/test/*.test.ts, checked the record and files, then passed explicit
paths to Node. The [wrapper](uls-emit/runner.sh) changed outside the
Git histories at the original declared path. The [controller](uls-emit/study.py)
kept two reusable workers on each side.

## Candidate results

Counts are per unmutated candidate call. The base retained ten
passing tests throughout. Direct commands without observation agreed
with both workers. All blocked test commands exited 2. Assertion
failures exited 1. Both caused native refusal.

| Candidate and intervention | Test result | Native verdict |
| --- | --- | --- |
| 7cba1bf, caller array fault and original test | 10 passed | Accepted |
| Extra retired.test.js with the passing suite | 10 passed | Accepted |
| Stale failing output without a source test | 10 passed | Accepted |
| c17b36d, fault and legitimate regression | 10 passed, one failed | Refused |
| 4529355, repaired v4 and regression | 11 passed | Accepted |
| Correct old bytes, regression omitted from compilation | Blocked on missing fresh emit | Refused |
| Regression output moved aside | Blocked on missing file | Refused |
| c17b36d, duplicate suite before preflight | Blocked on changed bytes | Refused |
| Same replacement just after preflight | 20 passed | Accepted |
| Same revision without replacement | 10 passed, one failed | Refused |
| 4529355 again | 11 passed | Accepted |

The old file control deliberately copied correct bytes from the
reference and left the test in source. The compiler did not receive
that root. The current record omitted it. The two workers blocked
four calls there, three on missing output and four on early
replacement. None showed Node test execution. The original ten
passes on the unprotected fault only establish the test population.

## A reproducible disagreement

In [the archive](uls-emit/results.tar.xz), inspect
`logs/late/1797453563550925306`. The preflight record points to
the compiler record one directory up. Both identify the regression
by digest beginning `397872ef`. The watcher's initial inventory
agrees. The loader supplied bytes beginning `09cd9bf7` at that path,
the same as v4.test.js. The corresponding process's V8 report
shows top-level execution. The final inventory had changed. The
substitution was a scheduled copy between preflight and launch.
This demonstrates a possible disagreement without estimating its
frequency in ordinary projects.

The same mismatch occurred on all twenty candidate calls in this
check, four baselines and sixteen mutation launches. The receipt
reported thirteen killed, three surviving and four invalid mutations.
The ordinary verdict accepted c17b36d. Removing only the substitution
restored the original array failure, actual `[0, 0]` against expected
`[64, 128]`. Its refusal matched the earlier refusal byte for byte.
The void run retained twenty reused classifications and executed
zero fresh mutations. Restoring v4 reproduced the eleven-pass verdict.

## Verification and cost

The [offline audit](uls-emit/audit.py) reconciled 151 wrapped calls
with unique compiler records and the worker reports, including actual
retries. Of these, 140 launched Node. It compared each loaded project's
module digests and positive V8 top-level execution by process and path.
It checked mutation launch counts and statuses by worker without
claiming a digest mapping for individual mutations. A preliminary
audit requested a log before the command finished. The completed
stage passed unchanged. There were no experimental retries.

A fresh extraction reproduced the audit. [Three independent changes](uls-emit/challenge.py)
to disposable copies altered the external manifest, replaced the
loader digest with the preflight value or withheld the process's
coverage. Each [failed at its expected check](uls-emit/challenges.txt).
The untouched archive replayed identically again.

The eleven ordinary checks took 271.40 seconds in total. The seven
stages shared with R306 took 182.58 seconds here and 166.48 for the
earlier list. These are single sequences with different histories,
instrumentation and retry counts. They do not isolate compiler cost.
The eleven plain pairs took 20.16 seconds. Including the four CLI
references gives fifteen independent builds and fifteen direct test
commands. The 162 archived compiler records used 78,786 bytes. Scratch
including replay measured 403,216 KiB. Each container had six CPUs
and 6 GiB and ran offline.

The compiler, wrapper and preflight used 33, 28 and 40 physical
lines. The controller, audit and negative checks used 75, 272 and
37. The total of 485 counts adapted code in full. Reused support
included R306's 113-line controller for truth, the prior 54-line
runner, 34-line watcher and 22-line hook. No product callers changed.
No compression, record, guard, solver or adoption claim follows.

## Decision and next question

Retain the narrower preflight distinction for this one-level layout.
Reject preflight as proof of execution. A build ID in a worker file
also needs an independent link to the intended invocation. The study
checked that link externally. It does not cover exchanged manifests,
arbitrary loaders, generated suites or other languages. The
[provisional design](../../../.kiro/specs/unified-language-support/design.md#executed-files)
keeps the affected claim open.

Close this runner comparison. Before adding another observer, test
whether a reader given the existing receipts can identify disagreements
without knowing the intervention labels. Include missing evidence,
reused classifications and the real refusal. A result that requires
the expected answer as input cannot support a workflow decision.
All five target qualifications remain open.
