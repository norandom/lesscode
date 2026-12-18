# R362 · JavaScript empty versus undefined queue state

- Written and executed: 2026-12-18 UTC
- Status: bounded public-state observation passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#javascript-undefined-state)
- Hypothesis: [frozen protocol](uls-js-undefined/protocol.md)
- Type: preregistered

## Decision

On the pinned original yocto-queue source, `peek()` and `dequeue()` return `undefined` for both an empty queue and one containing `undefined`. Size and iteration distinguish the states before dequeue: zero and `[]` versus one and a single tagged `undefined`. A control that drops `enqueue(undefined)` erases the distinction. An observation contract that records only returned values would miss this public effect. This is a manual observer, so the native effect model and feature gate remain **revise**.

## Hypothesis and falsification

The two baseline `peek()` results should agree, while size or iteration differs. The changed enqueue should erase the state distinction. A failed command, source identity mismatch, differing peeks, missing baseline difference or unchanged control would stop the claim.

## Frozen inputs and method

The complete SHA-verified R347 yocto-queue distribution supplied `index.js` and `test.js`. The [observer](uls-js-undefined/observe.mjs) imported the source through Node ESM and recorded the loaded path and hash, tagged values, size, iteration and dequeue for both states. The control changed only `enqueue` to return early on `undefined`. Both copies used the pinned Node 16 container from R357, without dependency install. The [hash receipt](uls-js-undefined/input-hashes.txt) records both source variants and unchanged tests.

## Evidence and results

[Baseline](uls-js-undefined/baseline.json): empty and occupied `peek()` are both tagged `undefined`. Empty size is 0 and iteration is empty; occupied size is 1 and iteration has one tagged `undefined`. After dequeue both sizes are 0. [Control](uls-js-undefined/control.json): the attempted enqueue leaves size 0 and iteration empty. Both commands exited zero within the frozen two-command limit. This observer is independent of the actual AVA test in [R357](26-javascript-original-queue.md); it is not a project test.

## Limits and next gate

The trial used 148 KiB scratch, one mutation, two Node commands and no dependency install. It added 16 lines of observer code and removed no existing product code. Native discovery, binding, effect extraction, comparison and publication still have no integrated proof for this state distinction. The versioned shared receipt prototype must retain size and iteration obligations when return values agree. No production edit, new production dependency or push.

## COBESY check

The conflicting equal return values and state difference are visible in the original record. The control shows that dropping the write removes the observed distinction. The claim is limited to this source and observer.
