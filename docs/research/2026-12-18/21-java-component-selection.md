# R352 · Java queue component selection

- Written and executed: 2026-12-18 UTC
- Status: component inventory succeeded, test binding failed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#java-component-selection)
- Hypothesis: [frozen protocol](uls-java-component/protocol.md), following [R349](18-full-root-alternatives.md)
- Type: preregistered with one apparatus correction

## Decision

**Revise.** A reviewed 114-file Java queue component fit the native 256-file cap while retaining the complete 728-file archive inventory and 429 excluded Java files. The native lead result preserved 30 competing `add` declarations and the target method, but named an unrelated `CollectionUtilsTest` as its sole test lead. The included `CircularFifoQueueTest` directly constructs the target and calls `add`. The prototype did not bind that actual test, so this component result does not qualify Java binding or effect coverage.

## Hypothesis and falsification

The changed hypothesis after R349 was that a whole-archive inventory plus an explicit component closure could supply all directly related queue source, tests, parents and imports within the native limit. A missing target test lead, omitted caller, false unique declaration or stale input accepted as current would reject the relevant claim.

## Frozen inputs and method

The SHA-verified R347 Maven source and test jars were extracted to disposable roots. The jars contained 543 Java files and 185 other files. The [selection rule](uls-java-component/select.py) included every queue-package Java file, every file mentioning CircularFifoQueue, and recursively imported or named parent source and test files. The [selection receipt](uls-java-component/selection.json) lists all 114 selected entries, 429 excluded Java entries, their reasons, and no omitted target mention. The merged component had 114 paths and no duplicate path. The source and test jars still lack the project build root. The frozen R346 native binary ran read-only in an offline container. No project code ran.

## Results and controls

The [native lead result](uls-java-component/leads.json) reported `ambiguous`, `complete=false`, 30 `add` declarations, one test lead and four signature gaps. The target `CircularFifoQueue.add(E)` was among the declarations. The sole reported test lead was `CollectionUtilsTest.java`, while the included `CircularFifoQueueTest.java` constructs the target at several sites and directly calls `add`. Static inspection proposes the target receiver for those calls, but the native result does not establish that edge.

The [controls](uls-java-component/controls.json) omitted the test jar and produced no test leads. Separate changes to the target source and actual test each made the prior snapshot return `stale input`. These controls validate omission and snapshot handling, not the missing test binding. An initial wrapper placed `timeout` after setting an absent PATH and exited before the native command. Moving `timeout` outside that environment was the one apparatus correction; its failed wrapper is retained in the [setup error receipt](uls-java-component/setup-error.txt) as a corrected setup error.

## Limits and next gate

The baseline and three controls stayed within the command, time, CPU and scratch budgets. Scratch reached 48,456 KiB. Selection used 54 Python lines and control execution used 39. The component result is narrower than the 728-file full root and cannot infer omitted dynamic callers. The actual test lead and build root remain missing. Next Java evidence needs receiver-aware test selection or a real build-root execution with explicit source identity. The feature gate remains revise and no production task is authorized.

## COBESY check

The complete inventory, selected paths, alternative declarations, unrelated native lead and actual test calls are distinguishable. The missing target test is a negative result. Future receiver-aware evidence can confirm or disprove the static proposal.
