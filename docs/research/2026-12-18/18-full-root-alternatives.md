# R349 · Full-root alternatives

- Report and execution date: 2026-12-18 UTC
- Status: completed with a Java coverage stop
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#full-root-alternatives)
- Hypothesis: [frozen protocol](uls-alternatives/protocol.md), following [R348](17-full-distribution-bindings.md)
- Type: preregistered with one dated apparatus correction

## Decision

**Revise.** TypeScript's actual Queue test and barrel export identify a reviewed `Queue.dequeue` proposal while the native full-root result retains both Queue and PriorityQueue declarations. Full-root Java analysis stopped at the native 256-file inventory limit. This evidence does not qualify source binding, runtime dispatch or ordered effects in either language.

## Hypothesis and method

The protocol predicted that full-distribution leads would preserve competing declarations and that changes to reviewed source and actual test would invalidate prior snapshots. The six [R347 SHA-verified archives](uls-inventory/dist/SHA256SUMS) supplied complete source distributions. The Java source and test jars contained one `overview.html` path with differing bytes. The single allowed setup correction retained both original jars, recorded the [conflict](uls-alternatives/merge-conflicts.json), and used the source copy in the merged read-only root. The Java root had 728 files. The pinned R346 native binary ran with an absent PATH in an offline container. No target project code ran. The baseline checkout had unrelated edits and remained untouched.

## Results

The [TypeScript result](uls-alternatives/ts-leads.json) took 0.424 seconds. It reported `ambiguous`, `complete=false`, two `dequeue` declarations, two test leads and no reported parser gaps. The test in `src/test/queueTest.ts` imports `../lib/index` and constructs `collections.Queue`. That barrel exports `Queue` from `./Queue` and `PriorityQueue` from `./PriorityQueue` separately. The Queue method removes the first LinkedList element. The PriorityQueue method removes the Heap root. These distinct state operations remain separate alternatives. Static inspection favors `Queue.dequeue` for this test, while native binding and emitted CommonJS identity remain unproven.

The [Java result](uls-alternatives/java-leads.json) exited before parsing in 0.004 seconds with `error: inventory exceeds 256 files`. The source and test roots together contain 728 files. The `CircularFifoQueueTest` source constructs `CircularFifoQueue`, and that source has `add(E)` at line 237, but this inspection is not a full native lead. The jar distributions also lack the project build root. No Java source or test mutation control was attempted after the coverage stop.

Two [TypeScript controls](uls-alternatives/controls.json) changed `src/lib/Queue.ts` and the actual `src/test/queueTest.ts` separately in disposable copies. Each prior snapshot returned exit 3 with `stale input`. Neither control establishes which declaration the runtime loaded.

## Limits and next gate

The two native lead attempts and two controls stayed within the command and time budget. Disposable scratch reached 55,884 KiB before cleanup. The added scripts are 31 Python lines. Full Java scope requires an explicit inventory strategy that preserves the source and test population and build-root absence. TypeScript requires module and runtime binding evidence while retaining the competing PriorityQueue method. These are B-group feasibility gaps. No production task is authorized by this result.

## COBESY check

The failed Java command and both TypeScript alternatives are linked as raw evidence. The stop condition is visible. The static proposal is labeled as an interpretation. A future result can disprove it through resolved module or runtime evidence.
