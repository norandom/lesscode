# R384 · TypeScript removal-to-read fault

- Written and executed: 2026-12-18 UTC
- Status: bounded public fault control supported
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#typescript-removal-fault)
- Hypothesis: [frozen protocol](uls-ts-removal-fault/protocol.md)
- Type: preregistered

## Decision

Replacing the authored `Queue.dequeue` removal call with `elementAtIndex(0)` in a disposable copy left the first returned element but kept the queue size at four. The original project's selected size test failed, expecting three. Inspector observed one Queue entry and one after state, both with size four and head `a`, and no LinkedList removal call. This supports one public fault consequence on the same path as R383's original ordered trace. It does not show ordinary Lesscode step refusal or broad fault coverage; the feature gate remains **revise**.

## Hypothesis and falsification

R383 showed the original call reduced size from four to three. This control changed only `this.list.removeElementAtIndex(0);` to `this.list.elementAtIndex(0);`. The claim required a clean mutant build, unchanged test/other classes, changed Queue source and emitted hashes, equal before/after size and head, no removal helper, and a failure of the original project test at its size assertion. Any missing or contrary result would reject the claim.

## Frozen inputs and method

The R347 TypeScript archive SHA-256 `dec2a22e…` was verified and extracted once. One original-lock npm install and one clean/tsc build pair followed the sole source edit in scratch. One Mocha command ran the original `Gives the right size` test with the R383 external Inspector preload. The authored and emitted [hashes](uls-ts-removal-fault/hashes.txt), [events](uls-ts-removal-fault/events.jsonl), [test failure](uls-ts-removal-fault/test.log.gz), [build log](uls-ts-removal-fault/build.log.gz) and [checked summary](uls-ts-removal-fault/summary.json) are retained. The R383 original hashes and trace are the frozen reference.

## Evidence and results

Only `src/lib/Queue.ts` and emitted `dist/lib/Queue.js` changed hashes from R383. The loaded Queue script matched the changed emitted hash `bfc16e55…`; LinkedList and PriorityQueue loaded hashes remained equal to R383. The selected Mocha run exited 1 with zero passes and one failure: `expected 4 to equal 3` at `dist/test/queueTest.js:22`. The worker paused at Queue entry and after the read with `{n:4,head:"a"}` both times. No LinkedList helper or PriorityQueue entry pause occurred.

## Limits and cost

The original six-test R383 worker and this selected mutant test are distinct attempts with explicitly compared hashes. The mutant test failure checks one consequence, not the repair or an installed `step check`, `record` or `guard` refusal. The Inspector preload is reused research apparatus. No product code was moved, removed or added; no product caller changed. Scratch peaked at 91,636 KiB and was removed. No production edit or push.

## Tool/spec consequence and next gate

The B/C evidence now has an original emitted ordered effect and one direct public fault control. An ordinary native scope and current-attempt reader must carry both attempts and refuse the mutant through the requested workflow. The feature gate remains **revise**.

## COBESY check

The exact mutation, loaded bytes, unchanged test, failed assertion, before/after state and open publication obligation are separately visible. No broad mutation efficacy is inferred.
