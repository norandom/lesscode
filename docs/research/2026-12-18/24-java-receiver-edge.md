# R355 · Java receiver-specific test edge

- Written and executed: 2026-12-18 UTC
- Status: one direct edge supported, native discovery gap retained
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#java-receiver-edge)
- Hypothesis: [frozen protocol](uls-java-receiver/protocol.md), following [R352](21-java-component-selection.md) and [R354](23-java-normalized-build.md)
- Type: preregistered

## Decision

The actual Java test method `testRemoveError1` constructs a typed CircularFifoQueue local and calls its `add` method five times. The compiled method contains five `invokevirtual CircularFifoQueue.add(Object):boolean` instructions on that local. The native `analyze` command exposes all five source call sites but does not bind them to the declaration or report them as a test lead. This supports a receiver-specific edge for one reviewed method and leaves the native discovery gap open. The feature gate remains **revise**.

## Hypothesis and falsification

The test's typed `fifo` receiver should link to the target method. The adjacent setup `list.add` calls should remain separate. A missing compiled target call, changed retained class hash or indistinguishable receivers would reject the claim.

## Frozen inputs and method

The exact `CircularFifoQueueTest.java` from the R347 test jar was used. The compiled test and target classes came from the [R354 evidence](uls-java-normalized/evidence/) and matched their retained hashes. The pinned R346 native binary ran `deconvolute analyze --lang java` on the test source. The pinned JDK 8 image ran `javap -c -p` on the compiled test class. Both commands were read-only and completed within 45 seconds. No project build, execution, dependency or production edit occurred in this group.

## Evidence and results

The [native analysis](uls-java-receiver/analyze.json) contains five `fifo.add` sites at source lines 201–205 and marks them as state-write method invocations. It also exposes `list.add` at lines 118–120 and `queue.add` at line 127 in `testCircularFifoQueueCircular`. The [classification receipt](uls-java-receiver/classification.json) records the source and class hashes and the selected call counts. The [selected bytecode](uls-java-receiver/selected-bytecode.txt) constructs CircularFifoQueue, stores it in local 1 and invokes the target `add` five times. The [setup bytecode](uls-java-receiver/setup-bytecode.txt) calls `java/util/List.add` three times, then `java/util/Queue.add` once on a separate local. The latter interface call should keep dispatch uncertainty unless its constructed receiver is tracked.

The direct `testRemoveError1` edge was not present in R352's native lead result. Native analysis provides call text and locations, while the link to the target was reviewed from source and bytecode in this trial. It is not a native automatic binding claim.

## Limits and next gate

The two commands stayed within the budget. The selected direct calls exercise one method and one compiled release. The receipt does not prove all overloads, aliases, subclass dispatch, state effects or installed Java support. The practical adapter requirement is to connect typed receiver assignment and test role to the declaration while preserving interface and dynamic alternatives. No production task is authorized by this result.

## COBESY check

The target and setup calls are listed separately, with hashes and compiled instructions. The native missing lead is explicit. A bytecode call to another class or a changed class hash would have rejected the direct edge.
