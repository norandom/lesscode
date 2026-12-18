# R377 · Undefined occupancy regression in the AVA worker

- Written and executed: 2026-12-18 UTC
- Status: bounded regression and worker effect check passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#javascript-undefined-regression)
- Hypothesis: [frozen protocol](uls-js-undefined-regression/protocol.md)
- Type: preregistered

## Decision

One added AVA regression distinguished an empty queue from one containing `undefined` in the actual worker. The original source passed seven tests; the known missing-head-write mutant failed that new test at the public iteration assertion. Inspector observed the `undefined` input and different head/tail states on the exact loaded source bytes in both workers. This closes the missing AVA input from R376 for one fault, but native receipts, current-attempt publication and the five-language feature gate remain open. The disposition is **revise**.

## Hypothesis and falsification

The original should preserve one occupied element even when `peek` returns `undefined`; the head-write fault should erase iteration while size still reports one. Both executions must load their own expected source bytes and show the altered head transition. A baseline failure, absent `undefined` worker frame, unchanged source hash or passing mutant would reject the claim.

## Frozen inputs and method

The SHA-pinned R347 yocto-queue 1.1.1 archive supplied two disposable copies. The [added test](uls-js-undefined-regression/added-test.js) was identical in both, comparing `peek`, size and iteration on empty and occupied queues. The only source mutation was [one head assignment](uls-js-undefined-regression/mutation.txt) in the control. [Input hashes](uls-js-undefined-regression/inputs.json) show identical tests, manifest and generated R357 lock, with original source SHA-256 `e2b3e45b…` and mutant `d72204b6…`. One pinned Node 16 `npm ci` install was shared via a disposable link. The inherited [Inspector preload](uls-js-undefined-regression/observer.cjs) observed the exact method lines in each AVA worker. Baseline ran the full suite; the mutant ran only the added test.

## Evidence and results

The [baseline log](uls-js-undefined-regression/base.log) reports seven passes. The [mutant log](uls-js-undefined-regression/mutant.log.gz) reports one failure: iteration returned `[]` where `[undefined]` was expected. The [run record](uls-js-undefined-regression/mutant-run.json) has exit 1. The [summary](uls-js-undefined-regression/summary.json) validates one `undefined` call per side, exact worker loaded source hashes and ordered state changes from the [baseline events](uls-js-undefined-regression/base-events.jsonl) and [mutant events](uls-js-undefined-regression/mutant-events.jsonl). At the source line before tail assignment, the original had `head=true`; the mutant still had `head=false`. Before size increment, the original had head and tail present, while the mutant had tail present without a head. The unchanged original test suite supplied the other fourteen calls. The [install log](uls-js-undefined-regression/install.log.gz) preserves dependency setup.

## Limits and cost

The added test is 349 bytes. The reused observer is 2,104 bytes; indexed logs and events add about 19 KiB. Scratch peaked at 278,488 KiB and was removed after evidence copying. There was one install, two AVA commands and one mutation inside budget. The new test changes the reviewed test set and is research apparatus, not an installed regression. The trace samples pre-statement private state and the public assertion; it does not cover every JavaScript property, coercion or asynchronous order. No native evidence reader, ordinary record/guard, production dependency, source edit in this checkout or push.

## COBESY check

Both loaded source hashes, the identical changed-test hash, public failure and ordered private states are explicit. The claim is restricted to this real AVA worker and one head-write fault.
