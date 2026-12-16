# E2 · Can one attempt identify what ran?

Follow the [limits](limits.md) and [gate](../../../../.kiro/specs/unified-language-support/prototype-gate.md#transfer-and-integration--2026-12-16).
Freeze before the first execution. Use [C](../uls-c/README.md)
and [D](../uls-d/README.md) unchanged at the [input](inputs.sha256)
and [tool](tools.sha256) hashes. The ordinary step checks C's same
unprotected Git commit, declaration, native binary and work paths.
The path /kit/runner.sh now wraps the old test command for observation.
Builds delegate unchanged. That external wrapper change is explicit.
It is not covered by the original Git history. Use the same wrapper
in all four checks. Reuse workers and keep native reuse markers.

## Schedule and predictions

1. Run [direct](study.py) to compile the reference, faulty candidate
   and protected reference from clean sources. Require all three
   original suites to pass. In four independent candidate copies run
   the original test command without observation. Expect 10 passes
   clean, 20 with an extra copy under retired.test.js, one failure
   from the old failure.test.js, then ten passes in a fresh copy.
   Require the stale file hash to match C.
2. Run ordinary clean, silent, stale and reset on the same faulty
   commit. Stop and diagnose the first missing distinction before
   further controls. Seed both candidate workers after clean with the
   duplicate under the retired name. Replace just that extra test
   with the exact stale regression, then move it out for reset.
   Preserve the old verdict identities, tests and native outcomes.
   Expect accept, accept, refuse, accept. No record, guard or inference
   of behavioural preservation. The scope remains C's nine TS files.
   Two workers, 15–45 second native limits, no solver. Require the
   direct and observed unmutated test outcomes to agree. Identify
   mutation executions separately by the actual v4 module digest.
3. Run modules on D's real unchanged, newline-appended, missing
   and restored handler. Invoke the original entry with the fixed
   v5 example.com DNS request twice plain and twice observed per tree.
   Require the Python uuid5 DNS prediction and exit zero except for
   missing, which must report ERR_MODULE_NOT_FOUND, no UUID and exit 1.
   Only the handler changes. A different byte identity may preserve
   the response. A missing handler stays unverified.
4. Use [Node's loader](hook.mjs) to hash bytes actually supplied to
   the loader. Collect raw built-in V8 coverage in a unique directory
   per [call](watch.py). Require process and path agreement between
   load and positive top-level execution count for each relevant
   observed file. Require source and emit digests for the expected
   baseline test set from fresh builds, full relative paths, matching
   attempt, working directory, timestamps and status, stable output
   tree during the call, and matching unobserved public behaviour.
   Compare each worker's baseline separately. Do not equate reuse
   with fresh execution. Never use existence alone as proof of a call.
   Keep the first unsupported or contradictory fact open.
5. Check native identity fields and worker manifests before consulting
   external evidence. Look for an actual executed file list even when
   the status and counts agree. Reject sufficiency on any missed extra
   test, unobserved module or wrong byte identity. Require offline
   withdrawal of a required execution record and substitution of a
   different handler observation to invalidate the corresponding claim.
   Keep the intervention and the native result separate.

Run one stage at a time in the pinned offline image. Use only disposable
copies. A probe setup failure is not a semantic outcome. Do not change
the contract to make a run pass. No other languages or platforms are
qualified by these controls.
