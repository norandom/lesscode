# R306 · A clean build passed with a required test missing

**The TypeScript workers accepted ten passes with exactly the verdict
they issued for eleven.** Selecting tests from source caught the missing
output and refused the check. Both approaches excluded stale files and
caught a legitimate regression. In a separate direct control, both ran
a duplicate suite at the expected path and passed twenty tests on the
faulty revision. Keep the [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#test-selection--2026-12-16)
at **revise**. A list can check which files should exist. It cannot
establish which bytes ran.

- Written 2026-12-16 at 20:30 UTC. Setup began at 20:17 UTC. The
  recorded commands ran from 20:20:12 to 20:28:08 UTC that day.
  Archived replay and negative checks finished at 20:29 UTC.
- H-ULS-F follows [R305](16-executed-tests-and-modules.md) and
  [R303](14-ordinary-checked-steps.md). Completed the preregistered
  comparison under [limits](uls-selection/limits.md) at 4c5c1f6 and
  the [protocol](uls-selection/protocol.md) at bf396cf.
- [Requirements 4.4, 6.1–6.3 and 8.2–8.3](../../../.kiro/specs/unified-language-support/requirements.md)
  inform the study. Only requirements are approved.

## What would rule out each approach

A sufficient runner must exclude both stale tests, run a new source
test, stop for a missing output and reproduce the full set after
restoration. One silent omission defeats completeness. Replacing a
required output with a passing duplicate challenges content identity
separately. The fault already passes the original suite. Those ten
passes control the test population and cannot qualify the edit.

## Inputs and comparison

Start at 8ddd4d3 with native tree
`97c161ad77262cb09706a75a78ae4da4fd484e49`. The 42 unrelated paths
retained manifest SHA-256
`0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2`.
The [24 pinned inputs](uls-selection/inputs.sha256) reuse the
[TypeScript histories](uls-c/receipts.tar.xz), [sources](uls-c/inputs.tar.xz)
and [compiler command](uls-c/runner.sh) from R303. Use its uuid 11.0.5
MIT slice of nine production files around v4, original v4.test.ts and
the added failure.test.ts. R305 supplies the [tool pins](uls-execution/tools.sha256)
for core 2.5.1, Linux x64 Node 24.22.1, TypeScript 5.0.4, Node types
22.8.7 and undici-types 6.19.8. The lock, options, omissions and
upstream provenance remain as in those studies.

The [controller](uls-selection/study.py) compiled four independent
references using the old command. They cover original v4, the change
that clones the caller's random array, that change with the regression
and restored v4 with the regression. The last three correspond to
7cba1bf, c17b36d and 4529355. The Git histories include a previous
refusal at the restored revision. Require a fresh verdict for the
actual revision. The external [wrapper](uls-selection/runner.sh)
at the declared path changed outside those histories.

[Clean](uls-selection/clean.sh) moved the worker's old dist aside,
compiled into an empty directory and retained the output glob.
[List](uls-selection/list.sh) compiled in place, derived the expected
names from src/test/*.test.ts and passed each file explicitly to Node.
Both used separate reusable worker directories, two workers per side,
the same original base and the same intervention order. The base ran
ten tests on every unmutated call. Plain commands ran independently
without the observer. The old glob results below come from R305.

## What the candidate workers ran

Counts are per unmutated candidate launch. Both workers agreed in
every row. The [receipts](uls-selection/results.tar.xz) include the
direct commands, worker results, interventions and observations.
The [audit output](uls-selection/audit.txt) gives counts and timings.

| Intervention | Clean | List |
| --- | --- | --- |
| Fault with original suite | 10 passed, accepted | 10 passed, accepted |
| Seed a passing retired.test.js | 10 passed, accepted | 10 passed, accepted |
| Seed the old failing failure.test.js | 10 passed, accepted | 10 passed, accepted |
| Add failure.test.ts in source | 10 passed, one failed, refused | 10 passed, one failed, refused |
| Restore v4 and retain the new test | 11 passed, accepted | 11 passed, accepted |
| Withhold the new output after each build | 10 passed, accepted | No tests launched, refused |
| Allow both outputs again | 11 passed, accepted | 11 passed, accepted |

The old glob ran twenty tests with the passing duplicate and refused
with the stale regression. Clean removed the extras. List left them
on disk and excluded them from execution. Once the same regression
was required by source, both policies exposed the caller's array
as `[0, 0]` where the test expected `[64, 128]`.

All four candidate baseline calls under clean missed the withheld
test. The accepted verdict SHA-256 was
`bfcd612e08081c9bbd8e4e6127745abe0e364d256fd702005722f8701c42b368`
before, during and after omission. List exited 2 naming the missing
path on three candidate calls. No Node process was observed on those
calls. The native command returned 1 and reported a void candidate
run. Both omission receipts still had twenty reused classifications.
Neither worker performed fresh mutations during omission.

**Direct substitution only.** On the faulty revision with the
regression, overwrite its successful compilation with v4.test.js.
Both paths then held bytes starting with SHA-256 `09cd9bf7` where the
regression required `397872ef`. Both plain runners reported twenty
passes. This intervention establishes a runner limitation. There is
no native verdict or loader observation for substitution.

## Verification and cost

The [replay kit](uls-selection/README.md) includes the
[audit](uls-selection/audit.py) and [decisions](uls-selection/decisions.md).
Of 206 wrapped calls, 203 launched Node. For each launch the audit
matched loader bytes and V8 top-level execution by process and path
within the call. It checked the test set against independent builds.
It separated 96 calls with changed v4 bytes and compared their exit
counts with fresh killed and surviving classifications by worker.
This does not identify each mutation by digest. Four invalid builds
per fresh set of twenty did not run tests.

The first offline audit assumed two calls on every failing worker.
A pending retry can be cancelled. A second audit assumed the retry
field was always present. Both failures are archived. The final audit
requires the call count implied by each receipt. No experimental
arm was repeated. Fresh extraction reproduced the audit. Withholding
one V8 report and changing the duplicate test contents independently
[failed the audit](uls-selection/challenges.txt). Restoring the files
reproduced the original result.

There were 14 ordinary checks, 20 independent builds and 20 direct
test commands including the four references. The seven checks took
166.54 seconds for clean and 166.48 for list in total. The eight plain
build and test pairs took 13.35 and 12.83 seconds respectively.
These single sequences include different failures and retry counts.
They cannot rank performance. The offline containers had six CPUs
and 6 GiB each. Clean set aside 107 output directories using 6,140 KiB.
The disposable tree including replay measured 479,072 KiB.

The two runners used 10 and 18 physical lines. The wrapper, controller
and audit added 15, 113 and 246, totalling 402 new lines with both
runners. The prior 54-line runner, 34-line watcher and 22-line hook
were reused. No product caller changed. No compression, solver,
record, guard, language qualification or adoption claim follows.

## Decision and next question

Reject the clean glob for completeness. Retain the source list as a
bounded preflight for this one-level compiler layout. Its success
depends on the source mapping. Nested tests, generated inputs, other
loaders and concurrent changes remain open. No result licenses
removing independent execution evidence. The [provisional design](../../../.kiro/specs/unified-language-support/design.md#executed-files)
keeps expected outputs, observed bytes and execution distinct.

Can an inventory from the current build detect substituted bytes
before launch while preserving an explicit gap about execution?
Compare it with independent observations under the same controls,
including an old file at a required path. Stop if the inventory
merely describes whatever was already on disk. Keep all five target
qualifications and production task generation open.
