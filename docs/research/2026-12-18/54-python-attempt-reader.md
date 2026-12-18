# R385 · Process-bound Python partial receipt

- Written and executed: 2026-12-18 UTC
- Status: bounded integrated capture and verification supported
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#python-attempt-reader)
- Hypothesis: [frozen protocol](uls-python-attempt-reader/protocol.md)
- Type: preregistered

## Decision

One disposable foreground command created an attempt ID, ran native discovery and the selected pytest-xdist worker against one newly extracted more-itertools tree, and verified the worker's ID, exact artifact bytes and present source/test before issuing a `uls-shared-v2` **partial** record. It retained five static proposals and five executed frames and kept `native-incomplete` and `observer-scope-incomplete` open. Five altered controls were refused. This demonstrates bounded integrated capture for one Python responsibility, not installed `step check`, `record` or `guard`, general process security or the five-language feature gate. The disposition remains **revise**.

## Hypothesis and falsification

R381 had fresh native and worker receipts but its reader could not attest that they came from the same attempt. R385 required a single runner to create the attempt ID and invoke both producers, then to verify the worker ID, process results, artifact digests, mounted root and current source/test bytes. A stale source, changed worker ID, missing frame, changed artifact digest or falsely complete record had to be refused.

## Frozen inputs and method

The R347 more-itertools archive and frozen R370 binary matched the [input hashes](uls-python-attempt-reader/inputs.json). The research-only [runner/verifier](uls-python-attempt-reader/run.py) invoked native discovery once, then one pinned `python:3.12-slim` container with one pytest/xdist installation and one `-n 2` selected test. The R372 [worker plugin](uls-python-attempt-reader/witness_plugin.py) added only attempt ID and PID fields. The runner saved exact commands, mounted path, image ID, exits and artifact hashes in the [manifest](uls-python-attempt-reader/manifest.json), then called the R380 present-tree reader for source/test/receiver checks. The [native result](uls-python-attempt-reader/native.json), [worker witness](uls-python-attempt-reader/worker.json), [test log](uls-python-attempt-reader/install-test.log.gz) and [record](uls-python-attempt-reader/record.json) are retained. The [control driver](uls-python-attempt-reader/controls.py) made five read-only verification attempts after reversible local changes; the [decisions](uls-python-attempt-reader/controls.json) preserve their reasons.

## Evidence and results

Native and worker processes exited zero; the selected original test passed. The native result retained five receiver proposals and `complete=false`. The worker witness carried attempt ID `cdfa8cba…`, its process ID, loaded source/test hashes and five selected frames. The verifier matched all inventoried present files, attempt ID, artifact digests, worker path and test result, then issued `status=partial` with five static and five executed calls. Changed present source was refused as a file mismatch; changed worker ID (even with its artifact digest updated) as an attempt mismatch; removed frame (with updated digest) as a frame mismatch; changed manifest digest as an artifact mismatch; and false completion as a record mismatch. All five controls exited 3. Original files were restored byte-for-byte after each control.

## Limits and cost

The runner is 6,328 bytes, adapted plugin 2,140 bytes, reused R380 reader 3,291 bytes and control driver 2,448 bytes. The capture/reader path therefore uses 11,759 bytes of research code, about 6,442 more than the earlier R380 reader plus R372 worker plugin; the controls add further verification apparatus. It removes no product code, prior reader or manual review and changes no product caller. The local attempt ID and trusted runner bind this trial's producer outputs; they do not prevent an adversary from rewriting every local artifact and manifest. Native scope remains incomplete, the frozen native overlay's focused nextest gate remains stopped from R370, and no `step` publication chain or five-language transfer ran. Scratch peaked at 7,052 KiB and was removed. No production edit or push.

## Tool/spec consequence and next gate

The selected versioned shared receipt can carry one integrated current Python attempt with explicit open obligations. Its added code and absent product replacement prevent a compression/usefulness claim. A design review must bound native integration, ordinary publication, cross-language reuse and the complete replacement cost before the gate can proceed. The feature gate remains **revise**.

## COBESY check

The exact commands, hashes, process results, partial status, five refusals, added-code cost and unproved security/publication boundaries are visible. Current-attempt capture is kept separate from full feature adoption.
