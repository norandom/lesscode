# R387 · Java original add-state fault

- Written and executed: 2026-12-18 UTC
- Status: bounded public effect control supported
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#java-add-fault)
- Hypothesis: [frozen protocol](uls-java-add-fault/protocol.md)
- Type: preregistered

## Decision

The original Apache Commons Collections `CircularFifoQueueTest#testRemoveError1` passed. Changing only `CircularFifoQueue.add`'s stored element to `null` in a disposable release tree rebuilt the target class and made the same test fail: expected `[1, 2, 3, 4, 5]`, actual `[null, null, null, null, null]`. This supports one public state effect of the five direct calls previously bound in R355. Native test-lead discovery, ordinary step refusal and wider Java behavior remain open; the feature gate is **revise**.

## Hypothesis and falsification

R355 identified five compiled direct `add` calls from the selected test. The changed hypothesis was that retaining `add`'s return and end-index increment while writing `null` would alter visible queue contents. The trial required baseline pass, changed target source/class hashes, unchanged test source/class hashes and mutant failure on the public text assertion. Baseline failure, mutant pass or changed test identity would reject the claim.

## Frozen inputs and method

The R353 Apache Commons Collections 4.4 release archive SHA-256 `2c62459e…` was verified and extracted once. The pinned Maven 3.9.9/JDK 8 image `sha256:e20e4fc…` used one scratch-local dependency cache. `mvn -q -Dmaven.repo.local=/trial/m2 -Dtest=CircularFifoQueueTest#testRemoveError1 test` ran once on the baseline and once after changing only `elements[end++] = element;` to `elements[end++] = null;` in the target source. The [baseline](uls-java-add-fault/base-report.txt) and [mutant](uls-java-add-fault/mutant-report.txt.gz) Surefire reports, [source/class hashes](uls-java-add-fault/base-hashes.txt), [mutant hashes](uls-java-add-fault/mutant-hashes.txt), compiled target classes, logs and [summary](uls-java-add-fault/summary.json) are retained.

## Evidence and results

The selected baseline ran one test with zero failures. The mutant ran the same one test with one assertion failure at `CircularFifoQueueTest.java:207`, comparing the expected sequence of five strings with five null entries. Only the target source and compiled target class hashes changed; test source and compiled test class hashes remained exactly equal. The baseline target class SHA-256 was `ff4bd6ce…`, mutant `1c90b759…`. The capacity logic and null-input guard remained in the source. Maven printed a container-entrypoint warning about `/root/.m2` permissions but ran both tests using `/trial/m2`; the warning did not change either test result.

## Limits and cost

The fault is caught by an existing project test; it is not the required missed-test then protected-refusal chain. No in-method state trace or native automatic binding was captured in this group. R355's reviewed source/bytecode edge and R354's class loading remain separate evidence. The scratch mutation replaces one statement and adds no helper; no product checkout code or caller changed. Scratch peaked at 71,124 KiB including the local Maven cache, then was removed. No production edit or push.

## Tool/spec consequence and next gate

The B/C evidence now has a real Java public consequence for a target state write, with independently pinned target and test classes. A native receiver-aware lead and ordinary current-attempt refusal must still connect this path. The five-language gate remains **revise**.

## COBESY check

The exact mutation, baseline pass, changed compiled target, unchanged test, public failure and missing native path are visible. One caught fault is not reported as general Java coverage.
