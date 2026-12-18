# R351 · Clean TypeScript export control

- Written and executed: 2026-12-18 UTC
- Status: bounded binding check passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#typescript-clean-binding)
- Hypothesis: [frozen protocol](uls-ts-clean/protocol.md), following [R350](19-typescript-emitted-binding.md)
- Type: preregistered

## Decision

The pinned TypeScript CommonJS specimen passed a clean binding control. Its actual Queue test used the emitted Queue export and passed six cases. Changing only that source barrel export to PriorityQueue, then cleaning and compiling successfully, changed the loaded constructor and failed four of the same cases. This resolves the Queue versus PriorityQueue binding for this one tested path. The full five-language gate remains **revise**.

## Hypothesis and falsification

The original full distribution has two `dequeue` declarations. The Queue test should load the Queue declaration through the emitted barrel. A changed barrel should load PriorityQueue and change behavior. A failed build, unchanged constructor or unchanged tests would reject the claim.

## Frozen inputs and method

The SHA-verified R347 TypeScript source tarball was extracted into a disposable copy. The lockfile installed 445 packages with `npm ci --ignore-scripts --legacy-peer-deps`. Node was v26.13.1 and npm v11.20.0. The project's own `clean` and `tsc` scripts ran before each actual Queue test. A read-only require hook recorded emitted module paths, SHA-256 values and constructor identity. The control changed one export in `src/lib/index.ts`; all other source and test files stayed the same. No main checkout production file was edited.

## Evidence and results

The [baseline clean and compile](uls-ts-clean/evidence/baseline-build.log) exited zero. The [baseline test](uls-ts-clean/evidence/baseline-test.log) logged `queue=true priority=false` and six passes. The [control clean and compile](uls-ts-clean/evidence/control-build.log) also exited zero. The [control test](uls-ts-clean/evidence/control-test.log) logged `queue=false priority=true`, two passes and four failures. Two failures changed dequeued or peeked `a` to `c`; the other two changed traversal order. The [emitted hashes](uls-ts-clean/evidence/baseline-hashes.txt) and [control hashes](uls-ts-clean/evidence/control-hashes.txt) show that only `dist/lib/index.js` changed. The Queue, PriorityQueue and test emitted files retained their hashes. Both modules load through the barrel in both cases; the constructor identity check distinguishes the exported binding.

## Limits and next gate

The lockfile install, two clean-builds and two tests completed inside the eight-minute budget. Scratch reached 144,268 KiB before cleanup. This one CommonJS path does not establish TypeScript aliases, other exports, dynamic dispatch, complete state effects or installed workflow qualification. Java still exceeds the native full-root inventory limit and lacks the build root. Continue B and A–D evidence under the gate without generalizing this binding to every TypeScript call.

## COBESY check

The two zero-exit builds, constructor identities, hashes and failed control cases are preserved. The claim names one tested path and the competing declaration. A different loaded identity or unchanged test response would have rejected it.
