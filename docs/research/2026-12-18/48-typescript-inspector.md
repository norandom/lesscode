# R379 · Emitted TypeScript Queue binding in the real test

- Written and executed: 2026-12-18 UTC
- Status: bounded binding supported; feature gate revise
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#typescript-inspector-binding)
- Hypothesis: [frozen protocol](uls-ts-inspector/protocol.md)
- Type: preregistered

## Decision

The original compiled TypeScript Queue test passed six cases. Node Inspector paused six times in emitted `Queue.dequeue` and never in the same-named `PriorityQueue.dequeue`. The CommonJS barrel's `Queue` export was the emitted Queue constructor and not the PriorityQueue constructor. This resolves the actual receiver for one tested emitted path. It does not establish ordered effects, native reader integration, other TypeScript paths or the five-language feature gate.

## Hypothesis and falsification

R351 established a clean compiled test path but did not observe the emitted method frames. This trial required a clean build, six passing tests, exact loaded-script hashes, at least one Queue pause, zero PriorityQueue pauses and exact constructor identity. A failed or ambiguous check would reject the binding claim.

## Frozen inputs and method

The R347 SHA-pinned `typescript-collections` archive (`dec2a22e…`) was verified against its manifest. Host Node 26.13.1 and npm 11.20.0 installed the original lockfile once with `npm ci --ignore-scripts --legacy-peer-deps --no-audit --no-fund`. `npm run clean` and `npm run tsc` ran once. The external [Inspector preload](uls-ts-inspector/observer.cjs) located each emitted `dequeue` method, set exact file-URL breakpoints and recorded parsed script bytes and pauses during one Mocha `dist/test/queueTest.js` command. The source, test and emitted [hashes](uls-ts-inspector/hashes.txt), [events](uls-ts-inspector/events.jsonl), [test log](uls-ts-inspector/test.log.gz), [build logs](uls-ts-inspector/build.log.gz) and [summary](uls-ts-inspector/summary.json) are retained.

## Evidence and results

Six tests passed. The worker parsed both emitted files at the clean-build hashes: Queue `62c73b08…`, PriorityQueue `f4ef4dfd…`. All six pauses were `Queue.dequeue` at the emitted Queue entry; none was PriorityQueue. The barrel hash was `b561c211…` and its Queue export matched Queue only. The preload also armed breakpoints in Mocha's parent process; only the test worker produced parsed-script and pause evidence. No authored or emitted source was edited.

## Limits and cost

The authored Queue, PriorityQueue and test hashes differ from emitted hashes and remain separately recorded. This observes one CommonJS test path, not TypeScript dispatch in general. No actual effect order, mutant, native adapter reader, five-language transfer or whole replacement cost was tested. Scratch peaked at 91,632 KiB and was removed. The preload is 2,862 bytes; no product code was moved or added.

## Tool/spec consequence and next gate

The B-group can carry this exact emitted method binding as a partial observation. A current-attempt reader must still tie native scope and runtime worker bytes, and later controls must test effect order. The feature gate remains **revise**.

## COBESY check

The actual test and loaded code are pinned independently. A PriorityQueue pause, missing Queue pause, mismatched hash, wrong export or failed test would have refuted the claim. The scope of the passing claim remains one emitted path.
