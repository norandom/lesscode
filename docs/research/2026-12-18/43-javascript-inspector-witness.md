# R374 · JavaScript Inspector witness on original queue

- Written and executed: 2026-12-18 UTC
- Status: bounded unmodified-source runtime witness passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#javascript-inspector-witness)
- Hypothesis: [frozen protocol](uls-js-inspector/protocol.md)
- Type: preregistered

## Decision

Node's built-in Inspector paused once inside `enqueue` when the original yocto-queue source enqueued `undefined`, and did not pause for a fresh empty queue. Inspector-reported ESM source bytes hashed identically to the pinned file. `peek` returned `undefined` in both states, while size and iteration distinguished them. This supports an unmodified-source JavaScript runtime witness for one direct scenario. It does not bind the AVA test or install a native observer; the feature gate remains **revise**.

## Hypothesis and falsification

A breakpoint on the original ESM method should expose one real method frame for one enqueue and none for the no-enqueue control. The inspected script digest must equal the file digest, and public size and iteration must distinguish the two states. A false pause, different URL or digest, or equivalent public states would reject the claim.

## Frozen inputs and method

The R347 yocto-queue 1.1.1 tarball matched its pinned SHA-256 before extraction. A 38-line external [observer](uls-js-inspector/observer.mjs) used `node:inspector` in the pinned Node 16 container. It registered a breakpoint by the exact `index.js` file URL and source line before ESM import, recorded the parsed script ID, read its source through Inspector, then created separate empty and `enqueue(undefined)` queues. The original source and tests were not edited; there was no package install or project test. The [raw result](uls-js-inspector/result.json) and [run log](uls-js-inspector/run.log) preserve the observations.

## Evidence and results

The file and Inspector script hashes both equal `e2b3e45b…`; the one pause named `enqueue`, had the same script ID and occurred on zero-based line 24 of the pinned module. The empty queue had size 0 and no iterated values. The queue after one `enqueue(undefined)` had size 1 and one tagged `undefined` value. Both `peek` values were tagged `undefined`. All frozen checks passed in one observer run.

## Limits and cost

The Inspector observer is 2,349 bytes and the result/log total 1,489 bytes; it replaces no product code or manual review. Scratch peaked at 80 KiB and was removed after evidence copying. The Node image was already present from R357 and was reused. The direct script is not the actual AVA test worker, and the breakpoint only samples the method entry, not every ordered write or asynchronous dispatch. A native or test-worker integration must bind these frames to the checked attempt and static alternatives. No production edit, new dependency or push.

## COBESY check

The source identity, actual method pause, no-enqueue control, tagged public states, cost and transfer limit are explicit. The claim is restricted to this original direct JavaScript scenario.
