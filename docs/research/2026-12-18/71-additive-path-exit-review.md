# R402 · Stop the additive receipt prototype path

- Written: 2026-12-18 UTC
- Execution interval: not run; retrospective synthesis of R365, R397, R399–R401
- Status: stop the additive overlay chain; full feature gate remains revise
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#current-disposition)
- Type: retrospective gate review

## Decision

The successive compact-receipt overlays have not converged on the prototype gate. Stop adding another overlay to this chain. The feature requirements remain approved and the full five-language release scope remains unchanged, but this implementation direction has no demonstrated whole-replacement benefit or representative original-distribution end-to-end path. A revised design must identify the existing implementation it will replace before another producer/reader build. This is a gate disposition for the **additive candidate**, not a claim that unified language support is impossible.

## Evidence and cost

[R365](34-compact-shared-receipt.md) passed adapted Python check, record and committed guard and refused four altered records. Its compact evidence was 2,596 bytes larger than v3 and its scratch Rust delta added 50 lines and replaced 4; no existing product path was removed. [R397](66-native-partial-overlay.md) added 35 lines and removed 1 beyond R365 to keep a private partial on a refused check. [R401](70-public-partial-check-stop.md) added 6 more lines to expose it in declared check evidence. The sequential scratch deltas total 91 added and 5 removed Rust source lines, **net +86**, with no demonstrated deletion of a prior responsibility. This is line accounting for one prototype chain, not a measured five-language production replacement or a maintenance-effort estimate. R401's 1,753-byte refused-check evidence is a different outcome from R365's accepted evidence and is not added to that byte comparison.

[R399](68-existing-python-bridge.md) found the retained original-distribution Python pair lacks ordinary checked test digests, invocation call pointers and loaded/ordered effect references. [R400](69-wide-compact-reader-replay.md) preserved 312 paired historical reader decisions and outputs across 30 publications; that is compatibility evidence, not a new complete path. R401 made partial check evidence inspectable, but record stopped at absent ordinary verdict before checking partial status. The original-distribution protected repair, independent effect observation and second-target reuse remain unproven.

## Gate consequence

The [proceed rule](../../../.kiro/specs/unified-language-support/prototype-gate.md#decision-rules) requires a representative complete real-code path, stale refusal, protected repair, distinct-target reuse and a declared usefulness/cost result. The current chain supplies none as one combined candidate. Repeating the same additive pattern has no stated code removal or changed hypothesis that could satisfy the cost condition. Stop that pattern now. Preserve the positive adapted Python and legacy-reader controls for a revised candidate. A bounded successor is eligible only after its design names the code and manual work to remove, the new support and callers, a real original-distribution path, independent observations and a second target. Freeze a numeric budget and one stop/go result before execution. If that successor fails its declared gate, report `stop` for that candidate and return the architecture to owner review rather than opening another small overlay.

## Limits and COBESY check

No new command, build or source edit ran for this review. A full replacement could still remove more code than these overlays add; that has not been demonstrated. Historical trials are not reclassified. The owner selected R365's compact wire shape for feasibility, not production approval. Retaining or changing that shape in a revised production design is a material owner decision. This review does not alter approved requirements or authorize tasks.
