# R305 · Identical verdicts covered different test files

**The TypeScript workers reported ten passes, then twenty, under
byte-identical accepted verdicts.** The extra file contained the same
test bytes at a different path. In the uuid command, changing the
handler bytes at the same path preserved the result. Withholding the
handler let Node load the launcher but prevented application evaluation.
Keep the declared inputs, files loaded and code executed separate.
The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#executed-tests-and-modules--2026-12-16)
remains **revise**.

- Written 2026-12-16 at 20:14 UTC. Setup began at 20:06 UTC.
  The recorded commands ran from 20:08:53 to 20:12:09 UTC on the
  same day. Archive checks ran at 20:13 UTC.
- H-ULS-E follows [R303](14-ordinary-checked-steps.md) and
  [R304](15-real-command-boundary.md). Completed the bounded study
  under [limits](uls-execution/limits.md) at cc02f85 and the
  [protocol](uls-execution/protocol.md) at 7c83bb9.
- [Requirements 6.1–6.3, 7 and 8.2–8.3](../../../.kiro/specs/unified-language-support/requirements.md)
  inform the checks. Only requirements are approved.

## What could disprove the claim

If an ordinary attempt identifies the executed test set, running an
additional passing test file must leave enough evidence to identify
it even when the fault counts and verdict agree. If a path identifies
the executed handler, changing its bytes must be detectable. A loader
event alone cannot establish execution if resolution fails before
evaluation. Reject these inferences on a single counterexample. Keep
any behavioural difference from R303 independent of these questions.

## What ran

The [replay kit](uls-execution/README.md) contains the
[raw evidence](uls-execution/results.tar.xz), original attempt inputs,
checks and [decisions](uls-execution/decisions.md) through linked
archives. Start at 4f3829a with native tree
97c161ad77262cb09706a75a78ae4da4fd484e49. The same 42 unrelated
paths as R304 retained the same manifest digest. The [275 inputs](uls-execution/inputs.sha256)
and [five tool artifacts](uls-execution/tools.sha256) reuse uuid 11.0.5
under MIT, Linux x64 Node 24.22.1, TypeScript 5.0.4, Node types
22.8.7, undici-types 6.19.8 and the 2.5.1 core. Use the earlier
studies for upstream pins, licences, compiler options and exclusions.

The [controller](uls-execution/study.py) checked C's original nine-file
TypeScript scope at 7cba1bf009629baa5f238beafb99e5412377fad4 with
two workers. The edit clones the caller's random array before setting
UUID bits. R303 established the observable loss. The declaration,
source, tests, work directories and original test command remained
fixed across the four runs. At the same external runner path an
experimental [wrapper](uls-execution/runner.sh) delegated the build
unchanged and added observation to the old test command. The Git
history does not contain this wrapper. The clean and stale cases
matched the corresponding earlier outcomes.

Each [observed call](uls-execution/watch.py) retained command,
working directory, time interval, status, streams and file hashes
before and after execution. The [loader hook](uls-execution/hook.mjs)
hashed module bytes on load. Node's built-in V8 reports supplied
positive top-level execution counts. The audit matched process,
path and bytes inside a single invocation. Fresh builds supplied
the reference and candidate JavaScript digests. The hook did not
rewrite the module bodies. Plain calls controlled the output.

## Four checks of the same faulty revision

The two candidate workers agreed in each row. Counts are per call
on the unmutated candidate. Both base workers passed ten tests each
time. The extra files were placed only in the candidate workers'
excluded dist directories. The shell expanded the existing test glob.

| Change to the emitted test directory | Candidate test files observed | Direct and observed result | Ordinary verdict | Candidate mutations |
| --- | --- | --- | --- | --- |
| Clean build | v4 | 10 passed | Accepted | 20 classified afresh |
| Copy v4 under retired.test.js | v4 and retired | 20 passed | Accepted | 20 reused |
| Replace retired with C's failure.test.js | v4 and failure | 10 passed, one failed | Refused | 20 reused, run void |
| Move the extra test aside | v4 | 10 passed | Accepted | 20 reused |

The hash of the stale compilation matched C. Each stale candidate
worker failed twice at the same array assertion. The reset restored
the original test population and left the faulty source untouched.
No record, override, guard or solver ran.

All three accepted verdict files had SHA-256
`c99972248bf2bd968b01c3cfe74aa8960092c9915cb5ddceb03399faa409e406`.
All four candidate run receipts agreed on pack, config, selected
source and declared test digests. The [worker manifests](../../../native/src/adapters/driver/sync.rs)
tracked synchronized inputs and excluded dist. The
[driver receipt](../../../native/src/adapters/driver/run_command.rs)
includes reuse and worker results. It lists no executed test set.
The accepted runs differed in timing and reuse. Neither difference
identifies the added test.

The [first audit](uls-execution/decisions.md#stale-and-reset--2011)
expected an empty mutation array for the failed baseline. Inspection
showed 20 reused classifications, zero new mutations and a void reason.
The [step decoder](../../../native/src/step/faults.rs) checks the void
reason. The corrected audit requires that reason and the reuse markers.
The original assertion and failure remain in the archive. It would
be wrong to count these rows as fresh tests of the mutants. This
trial does not measure whether the duplicate changed any mutant outcome.

## One path can identify different bytes

D's real JavaScript launcher imported the compiled TypeScript command
with arguments `v5 example.com DNS`. Each arm ran twice plain and twice
observed. The base, changed and repaired versions returned the Python
uuid5 prediction `cfbff0d1-9375-5685-968c-48ce8b15ae17` and exited
zero. All three evaluated the same 18 application paths. Appending
a newline to the compiled handler changed its digest from
`daa130ca926f…` to `9095c4df1922…`. Repair recovered the original
bytes. The change concerned executable identity alone.

The missing tree retained the launcher. Node supplied its bytes to
the loader, then failed to resolve uuid-bin.js with ERR_MODULE_NOT_FOUND,
empty stdout and exit 1. V8 recorded no application script evaluation
in either call. The launcher load remains visible. The required
handler execution remains unverified. These were direct Node commands
outside the native step, using D's actual distribution trees.

## Verification and cost

The [audit](uls-execution/audit.txt) reconciled 64 observed test
launches and eight observed command invocations with 80 raw V8 reports.
Thirty-two test calls used the original side's emitted v4 bytes.
The other 32 used different v4 bytes in the clean mutation runs.
The comparison identifies emitted content, without assigning an exact
mutation number to a process. Duplicate paths with identical contents
remain distinct. Withdrawing one [coverage file](uls-execution/withdrawal.txt)
or substituting the original [handler digest](uls-execution/substitution.txt)
invalidated the corresponding offline check. Restoring the records
reproduced the audit. No application run was retried to fix the audit.

The four step calls took 51.6, 16.0, 16.3 and 16.5 seconds. The
controller also made three direct builds, seven direct suite calls
and 16 CLI calls. Reuse and worker scheduling preclude an estimate
of instrumentation overhead from these times. Raw logs occupied
29,408 KiB. Active new code totals 368 physical lines including
103 for orchestration, 61 for the wrapper and observation, and 204
for audit. The unchanged 54-line runner and an archived earlier
146-line audit revision are counted separately. No production code,
callers, tests or dependencies changed. The 420-line limit held.
The audit replaced manual directory comparisons in these two cases
but required known entry points, controlled workers and external
instrumentation. No net production reduction was demonstrated.

## Decision and limits

Keep the native receipts for their existing purpose. Preserve paths
alongside digests, distinguish load from evaluation, and qualify
reused results with the evidence of their originating execution.
Here the same work path was reused, so a path alone cannot recover
the earlier receipt. File snapshots bracket a call. They cannot rule
out transient replacement. A top-level count cannot prove every
function, test assertion or effect ran. The observer and its logs
are trusted research inputs and the audit checks selected damage only.

The [provisional design](../../../.kiro/specs/unified-language-support/design.md)
still lacks ordinary execution identity and independent observation.
A smaller next question is whether a clean build or an explicit
test selection can exclude stale files while still discovering a
new legitimate regression and detecting a missing required file.
Compare that with the observer before proposing a permanent hook.
No support transfers to another runtime, installed platform or solver.
