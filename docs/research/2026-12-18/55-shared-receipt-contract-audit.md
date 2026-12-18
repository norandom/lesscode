# R386 · Same-marker shared receipt incompatibility

- Written and executed: 2026-12-18 UTC
- Status: contract conflict confirmed; canonical wire shape open
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#shared-receipt-contract-audit)
- Hypothesis: [frozen protocol](uls-contract-audit/protocol.md)
- Type: preregistered

## Decision

Six archived objects identify themselves as `uls-shared-v2`, but only R365's compact invocation has the wire shape accepted by its ordinary validator. R364's full object uses embedded call arrays where R365 requires pointers and reference digests; R373, R378, R380 and R385 lack other required fields. The shared label therefore does not establish one interoperable format. Treat the latter research records as evidence models, not as v2 inputs to ordinary `step record` or `guard`. The feature gate remains **revise**.

## Hypothesis and falsification

R385's process-bound record and R365's ordinary compact object both used the same schema marker. The audit required exact archived bytes and checked whether each had the R365 reader's `run`, `sides.base`, `sides.step`, compact call pointer and reference entries. If every record matched, the incompatibility hypothesis would fail. Missing data was not synthesized.

## Frozen inputs and method

The read-only [audit](uls-contract-audit/audit.py) extracted `uls-shared-v2` from R364 and R365 ordinary evidence and R373, R378, R380 and R385 research records. It recorded each artifact SHA-256, top-level keys, status, open count and missing compact fields in the [result](uls-contract-audit/result.json). The R365 [native diff](uls-compact-receipt/invocation-compact.diff) requires equality with its generated shared object and `complete` with empty obligations for publication. The archived [v3 matrix](uls-compact-receipt/v3-matrix.json) and [adverse controls](uls-compact-receipt/controls/results.json) were checked before recommending a layout. One audit command ran; no dependency, build, target test or production edit.

## Evidence and results

R365 alone has all compact fields. R364 has `sides.base` and `sides.step`, but embeds calls and lacks the R365 pointers and reference digests. R378 has a `sides` object but lacks `run` and one side; R373, R380 and R385 lack `run` and `sides`. All five were flagged with concrete missing or wrong-type fields. R365's six archived v3 reader decisions agree exactly with the legacy binary, and its four altered-record controls were refused without a ledger write. Those results support R365 as the strongest reader-tested candidate, not as a five-language contract.

## Limits and cost

This is a structural audit of archived evidence, not a replay of every record through R365's native command. The R365 validator's equality check would reject these different objects in the same invocation context, but no cross-format migration was attempted. The audit adds 3,524 bytes of research code and a 3,552-byte result; it removes no product code or manual review. A canonical v2 layout needs a new adapter from R385's single attempt to the checked base/step observation, explicit partial-obligation semantics and a measured migration cost. No push.

## Tool/spec consequence and next gate

Recommend keeping **R365's compact object nested in the existing invocation receipt** as the candidate shared v2 output because it alone passed ordinary record/guard and legacy reader controls. Treat the R385 object as a process-bound input witness with a distinct research format, then test a bounded adapter into R365's checked base/step structure. The alternative is an attempt-first v2 envelope with a new ordinary reader and migration tests. This wire-shape choice is material and needs owner direction before production design approval. The feature gate remains **revise**.

## COBESY check

The incompatible objects, exact field counterexamples, R365 reader evidence, static-audit limit and unresolved architecture decision are visible. A shared schema string is not counted as shared reader coverage.
