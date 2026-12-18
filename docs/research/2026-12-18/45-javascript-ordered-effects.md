# R376 · Ordered JavaScript private state in the AVA worker

- Written and executed: 2026-12-18 UTC
- Status: bounded ordered state witness passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#javascript-ordered-effects)
- Hypothesis: [frozen protocol](uls-js-ordered-effects/protocol.md)
- Type: preregistered

## Decision

The original six yocto-queue AVA tests passed while Node Inspector captured 56 private-state samples in fourteen `enqueue` calls on unchanged source bytes. Seven empty-branch calls showed head absent before its write, head present before the tail write, and both present before the size increment. The Inspector script hash matched the pinned file. This supports a bounded ordered-write witness in the actual AVA worker. The suite supplied only string and number inputs, so its trace does not cover `undefined` occupancy; the full feature gate remains **revise**.

## Hypothesis and falsification

Breakpoints on the original method's entry and branch/write lines should expose a stable within-call private-state order without editing source or tests. A missing state evaluation, wrong script bytes, inconsistent empty-branch sequence or failing AVA suite would reject the claim.

## Frozen inputs and method

The SHA-pinned R347 yocto-queue 1.1.1 source used R357's generated lock and one `npm ci --ignore-scripts --no-audit --no-fund` install in the pinned Node 16 container. The external 39-line [Inspector preload](uls-js-ordered-effects/observer.cjs) was inherited through `NODE_OPTIONS`. It set six breakpoints by exact `index.js` URL at zero-based lines 24, 27, 28, 30, 31 and 34. On each pause it evaluated `#size`, head/tail presence and input type in the method frame before resuming. The one project command was `./node_modules/.bin/ava test.js`; source and tests were unchanged. [Input hashes](uls-js-ordered-effects/input-hashes.txt) identify source, test, manifest and generated lock.

## Evidence and results

The [AVA log](uls-js-ordered-effects/ava.log) reports six passes. The [event log](uls-js-ordered-effects/events.jsonl) records one worker parsing the target script at SHA-256 `e2b3e45b…`, then fourteen method entries and 56 state events with no unavailable evaluation or other-script frame. The [summary](uls-js-ordered-effects/summary.json) identifies seven exact empty-branch sequences. In each, state progressed at source lines 25, 31, 32 and 35 from `(head=false, tail=false, size=0)` to the same pre-head state, then `(true, false, 0)`, then `(true, true, 0)`. This is pre-statement evidence; the size increment itself is supported by the passing AVA assertions, not a post-increment Inspector sample. The inputs at method entry were ten strings and four numbers; none were `undefined`. The [install log](uls-js-ordered-effects/install.log.gz) preserves the dependency setup.

## Limits and cost

The preload is 2,104 bytes; event, summary and AVA outputs total 12,918 bytes. Scratch peaked at 277,872 KiB and was removed after evidence copying. There was one install and one AVA command inside budget; the validation summary script initially assumed an omitted optional `error` field and was corrected without rerunning the observer. The paused states show only the selected lines and cannot prove every private effect, asynchronous order or a fault missed by the suite. R374's direct `undefined` scenario remains separate from this AVA worker. No native receipt, current-attempt guard, new production dependency, source edit or push.

## COBESY check

Exact loaded bytes, 56 ordered states, seven qualifying branch sequences, input-type gap, setup cost and unobserved transitions are explicit. The claim is restricted to this original AVA worker and inspected lines.
