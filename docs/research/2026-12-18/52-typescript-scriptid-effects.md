# R383 · Ordered emitted TypeScript Queue effects by script ID

- Written and executed: 2026-12-18 UTC
- Status: bounded original-path effect observation supported
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#typescript-scriptid-effects)
- Hypothesis: [frozen protocol](uls-ts-scriptid-effects/protocol.md)
- Type: preregistered

## Decision

The original clean compiled TypeScript Queue test passed six cases. Classifying paused frames by parsed script ID corrected R382's empty-URL failure. The worker observed six `Queue.dequeue` entries, five `LinkedList.removeElementAtIndex(0)` entries and five paired after-removal states. Each nonempty call reduced the linked-list size by one; the empty call invoked no helper. This supports ordered state behavior for one emitted method/helper path. Native receipt binding, mutation protection and other TypeScript paths remain open, so the feature gate is **revise**.

## Hypothesis and falsification

R382 had sixteen breakpoint hits but no state because `frame.url` was empty. This trial mapped each `Debugger.scriptParsed` ID and loaded SHA-256 to Queue, LinkedList or PriorityQueue, then classified `(scriptId, lineNumber)`. A missing state, unexpected pause, PriorityQueue entry, mismatched hash, wrong helper index or unchanged list size would reject the claim.

## Frozen inputs and method

The R347 archive SHA-256 `dec2a22e…` was verified. One original-lock npm install, one clean/tsc build pair and one Mocha `dist/test/queueTest.js` run used an external [Inspector preload](uls-ts-scriptid-effects/observer.cjs). It set Queue entry and after-removal, LinkedList helper and PriorityQueue entry breakpoints by exact emitted URL. Paused-frame expressions read only `nElements`, `firstNode.element` and helper `index`; no target source or test was edited. Authored and emitted [hashes](uls-ts-scriptid-effects/hashes.txt), [events](uls-ts-scriptid-effects/events.jsonl), [test log](uls-ts-scriptid-effects/test.log.gz), [build log](uls-ts-scriptid-effects/build.log.gz) and independently checked [summary](uls-ts-scriptid-effects/summary.json) are retained.

## Evidence and results

All six tests passed. Inspector parsed emitted Queue, LinkedList and PriorityQueue at the clean-build hashes. Six Queue entry states had list sizes 4, 3, 2, 1, 0 and 3. The five nonempty calls had a helper entry with the same size and head, index zero, then a Queue after state with sizes 3, 2, 1, 0 and 2. Their heads changed `a→b`, `a→b`, `b→c`, `c→null` and `a→b`. The size-zero entry had no helper or after event. All sixteen classified pauses came from one Mocha worker and had non-null state; no PriorityQueue or unexpected pause occurred.

## Limits and cost

The state read depends on this emitted layout and the selected original test. It does not show behavior under a fault, all linked-list aliases, concurrency or exceptions. The helper is research apparatus, not an installed adapter or ordinary receipt. It adds 3,557 bytes of preload code and removes no product code, prior code or manual review; no product caller changed. Scratch peaked at 91,636 KiB and was removed. No production edit or push.

## Tool/spec consequence and next gate

The B-group can carry this ordered emitted-path observation as partial evidence. A native scope/worker reader still must join exact authored, emitted and loaded bytes, and a fault control must test the public consequence. The five-language gate remains **revise**.

## COBESY check

R382's stopped result remains visible, and this trial's changed mechanism, exact hashes, ordered states, empty path and limits are separately recorded. No wider TypeScript qualification is inferred.
