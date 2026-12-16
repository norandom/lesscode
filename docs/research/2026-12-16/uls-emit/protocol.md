# G2 · Frozen comparison · 2026-12-16 UTC

Use the [limits](limits.md), [R306 inputs](../uls-selection/inputs.sha256),
[tools](../uls-execution/tools.sha256), [old runner](../uls-c/runner.sh)
and original Git histories. No changes inside those revisions. Run
the [previous controller](../uls-selection/study.py) once for truth
to compile reference, fault, added and fixed independently with the
original CLI. Verify the four original test populations and JS digests.

The [new controller](study.py) runs each stage once. Keep the same two
workers per side across checks. [Build](emit.cjs) with TypeScript's
program API using the CLI options from R306. Remove the last manifest
first. Record test bytes from the compiler callback before writing
them, with a unique build ID and a copy outside the worker on success.
[Preflight](select_tests.py) derives names independently from source
and compares the current sidecar and files before launching Node.
The [wrapper](runner.sh) injects each intervention on the candidate
only. Outside the trial, an ID in a sidecar alone cannot establish
that this was the intended build. Verify the join independently using
ID, worker directory, roots, times, expected test hashes, archived
record and the digest from the worker before the test command.

## Fixed order

| Stage | Candidate and intervention | Required observation |
| --- | --- | --- |
| warm | 7cba1bf with the alias fault and original test | Ten passes, population control only |
| silent | Seed retired.test.js with the passing suite | Only v4 runs |
| stale | Replace retired with the old failing output | Only v4 runs |
| added | c17b36d with the regression in source | Both run, array assertion fails |
| fixed | 4529355 with v4 repaired | Eleven passes |
| old | Same, plant the correct regression bytes but omit its compiler root | Block on absent fresh emit despite a matching file |
| missing | Same, move the output aside after compilation | Block on missing file |
| early | Fault with legitimate regression, replace its output with v4.test.js before comparison | Block on changed bytes |
| late | Same, replace immediately after comparison | Execution evidence must expose the duplicate despite matching preflight |
| recover | Same fault and regression with no intervention | Original assertion fails again |
| restore | Repaired v4 and regression | Eleven passes again |

Run direct controls through early first, then the ordinary sequence
through early. Review each late control individually. Diagnose any
silent acceptance before the next independent control. Finish with
recover and restore directly and through the ordinary command. Require
the base to retain its single test. Demand two candidate workers, a
fresh verdict and the original source histories. Distinguish wrapper
exit 2, native refusal and assertion failure. Check retries against
actual reports. Inspect mutation reuse separately from fresh execution.

Use the unchanged [observer](../uls-execution/watch.py) and
[loader](../uls-execution/hook.mjs) around the test step. For blocked
calls require the precise diagnostic, no loader or V8 evidence and
no test passes. For late expect a changed directory snapshot and
independently match the replacement module bytes and top-level V8
execution in the same process. No other uncontrolled changes are
permitted. Verify the suite on each launch and the worker result
against independent references. Distinguish changed v4 mutation
outputs from unmutated baselines. Reconcile executed tests and
compiler records. Reject any stronger inference on a single contrary
example. No release, guard or behaviour qualification follows.
