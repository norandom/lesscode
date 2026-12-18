# R382 · Stopped TypeScript ordered-effect observation

- Written and executed: 2026-12-18 UTC
- Status: stopped by observer apparatus; no state-effect claim
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#typescript-ordered-effects-stop)
- Hypothesis: [frozen protocol](uls-ts-ordered-effects/protocol.md)
- Type: preregistered

## Decision

The original clean compiled Queue test passed six cases, and breakpoints fired six times at `Queue.dequeue` entry, five times at emitted `LinkedList.removeElementAtIndex` entry and five times after the removal call. The observer did not read any state: Node's paused frame supplied an empty `url`, while the preload required a URL to classify the breakpoint. All sixteen pauses were classified as unexpected. The frozen protocol required state on each pause and stopped on an unexpected pause, so no ordered-effect claim passes. The feature gate remains **revise**.

## Hypothesis and falsification

R379 observed method entry only. This trial asked whether the original worker showed list size and first element before and after the helper call, including an empty path. A missing state or unexpected pause rejected that effect claim. The first unexpected frame met that stop condition; the test was not rerun under this protocol.

## Frozen inputs and method

The R347 TypeScript archive SHA-256 `dec2a22e…` was verified. One original-lock `npm ci`, one clean/tsc pair and one Mocha `dist/test/queueTest.js` command ran. The external [preload](uls-ts-ordered-effects/observer.cjs) located the emitted Queue entry, Queue after-removal line, LinkedList helper entry and PriorityQueue namesake before the test loaded. The [hashes](uls-ts-ordered-effects/hashes.txt), [events](uls-ts-ordered-effects/events.jsonl), [test log](uls-ts-ordered-effects/test.log.gz), [build log](uls-ts-ordered-effects/build.log.gz) and [summary](uls-ts-ordered-effects/summary.json) are retained. The preload compared `frame.url` with file URLs; this was the faulty apparatus assumption.

## Evidence and results

Six Mocha tests passed. Inspector parsed emitted Queue, LinkedList and PriorityQueue scripts at the clean-build hashes. Six paused frames named `Queue.dequeue` at line 35 (zero-based), five named `LinkedList.removeElementAtIndex` at line 259 and five named `Queue.dequeue` at line 38. All had `url=""`; none was classified, evaluated or recorded with list state. No PriorityQueue pause appeared in the event file. The event counts show breakpoint placement, not state transitions.

## Limits and cost

The first summary-writing script also failed after evidence copying because it used tuple keys in JSON. A metadata-only correction wrote the summary from the same raw events; no target test or observer reran. The observer's path mismatch is a concrete apparatus failure; no queue effect is established. The preload adds research code and removes no product code, prior code or manual review. Scratch peaked at 91,636 KiB and was removed. No production edit or push.

## Tool/spec consequence and next gate

A future separately bounded trial can classify paused frames by parsed `scriptId` and then observe state. This stopped trial supplies only exact emitted-path breakpoint evidence. The feature gate remains **revise**.

## COBESY check

The raw events, test success, missing state, apparatus failure and unrerun stop are all preserved. A passing test alone is not reported as the ordered-effect result.
