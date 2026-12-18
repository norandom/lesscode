# R359 · Java syntax-tree receiver lead

- Written and executed: 2026-12-18 UTC
- Status: bounded receiver prototype passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#java-ast-receiver)
- Hypothesis: [frozen protocol](uls-java-ast-receiver/protocol.md), following [R352](21-java-component-selection.md) and [R355](24-java-receiver-edge.md)
- Type: preregistered

## Decision

A read-only ast-grep/Tree-sitter Java prototype extracted the typed local, constructor and `add` invocation sites from the actual CircularFifoQueueTest. Its conservative classifier proposed five direct target edges in `testRemoveError1`, kept three setup List calls separate and left one interface-typed Queue call unresolved. Changing only the selected local's type to Queue removed all five direct proposals. This supports a possible native receiver-aware test-lead rule, while the current native command still misses the test and the feature gate remains **revise**.

## Hypothesis and falsification

AST evidence for a directly typed and constructed local should distinguish the target call from same-named setup calls. An interface type should remain uncertain. A parser error, false List edge, resolved interface call or unchanged direct proposal count after changing the local type would reject the rule.

## Frozen inputs and method

The exact R347 `CircularFifoQueueTest.java` source jar supplied the original. The control changed only `final CircularFifoQueue<E> fifo` to `final Queue<E> fifo` in `testRemoveError1`; its constructor and five calls stayed the same. The scratch Rust [parser](uls-java-ast-receiver/main.rs) used the same pinned `ast-grep-core` and Java-enabled `ast-grep-language` 0.51.0 dependencies as the native driver. It recorded method, local type, constructor and call sites from the syntax tree. The [classifier](uls-java-ast-receiver/classify.py) mapped those AST facts to direct target proposals, other List calls or unresolved interface calls. Source and binary hashes, lockfile, build output and both raw AST outputs are retained in the [kit](uls-java-ast-receiver/).

## Evidence and results

The [original classification](uls-java-ast-receiver/original.json) has five direct proposals at lines 201–205, three `other_list` calls at lines 118–120 and one unresolved interface call at line 127. The [control classification](uls-java-ast-receiver/control.json) has zero direct proposals, three List calls and six unresolved interface calls. Both parses exited zero. The [raw original](uls-java-ast-receiver/original.tsv) and [control](uls-java-ast-receiver/control.tsv) show the exact AST fields used. R355's compiled `testRemoveError1` independently contains five direct `CircularFifoQueue.add` invocations, agreeing with the original proposal.

## Limits and next gate

One dependency build and two analyses stayed inside the five-minute budget. Scratch reached 244,768 KiB. The prototype added 44 Rust lines and 33 Python lines plus a small manifest. It did not automate proof that a local is final, unreassigned or unaliased, nor did it model overload resolution, subclass dispatch, executable test roles or cross-file identity. The changed type is a parser control and was not compiled. The prototype output is not fed into the ordinary native lead command or comparison workflow. Integrating such evidence while retaining uncertainty and invalidation is an implementation cost, not a result of this trial. No production edit, new production dependency or push.

## COBESY check

Both source variants, parsed fields and classified edges are retained. The control removes the proposed binding and preserves uncertainty. The missing native test lead and unfinished general rule remain explicit.
