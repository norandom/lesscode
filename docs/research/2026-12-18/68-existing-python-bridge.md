# R399 · Retained Python witness stops at compact reader input

- Written and executed: 2026-12-18 UTC, around 16:59
- Status: bounded compatibility preflight stopped at missing inputs
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#existing-python-bridge)
- Hypothesis: [frozen protocol](uls-existing-python-bridge/protocol.md), following [R398](67-collective-uls-gate-review.md)
- Type: preregistered read-only preflight

## Decision

The retained R393 original-distribution Python pair is valid **partial input evidence**, but it cannot directly enter R365's ordinary compact reader. The schema marker and language match; the reviewed test bytes and attempt IDs do not. More decisively, both R393 candidate sides have `test=null`, `calls=null` and no compact references. R365's accepted sides have an ordinary checked test digest, invocation call pointers and two references with loaded and ordered effect hashes. The R393 worker frames contain entry/return state but no R365 loaded or ordered effect stream. This rejects direct reuse as an ordinary compact receipt. It does **not** show that all Python must be rerun: the pinned source/test identities, native proposals, worker frames and attempt identity remain reusable for a partial check producer.

## Hypothesis, inputs and method

The hypothesis was that frozen R393 artifacts might already supply every mandatory input for a truthful partial compact check receipt. The [protocol](uls-existing-python-bridge/protocol.md) froze seven SHA-256 identities, field comparisons, stop rule and limits before execution. The [read-only comparator](uls-existing-python-bridge/compare.py) verified all seven bytes, matched R393's candidate, manifest and both worker source/test hashes and attempt IDs, then compared the R365 accepted shared object and invocation observations. It wrote the [result](uls-existing-python-bridge/result.json). No container, build, test or ordinary reader ran. The archived R393 four altered-input refusals and R365 four ordinary-reader refusals remain separate controls, not new executions.

## Evidence and limits

R393 has five executed frames on base and one on the failing step; both native receipts say `complete=false`. Both R365 sides point to checked invocation calls and have two compact loaded/effect references. R393 has 11 explicit open obligations. The original test source hash differs from R365's adapted reviewed test. There is no exact original-test active review or protected repair in these seven compared artifacts. The comparison stops before ordinary reader replay because manufacturing R365 call references or empty obligations would misstate evidence. It does not inspect every earlier archive for a possible independent observer, and it does not prove that a new Python execution is necessary. A further trial needs a changed hypothesis about producing inspectable ordinary **partial** evidence from the preserved witness, including exact review and tamper binding. Its replacement cost is unmeasured.

## Gate consequence and COBESY check

The C-group remains open under [owner choice A](../../../.kiro/specs/unified-language-support/partial-publication-decision.md#owner-decision--2026-12-18): partial check evidence, complete-only publication. This result identifies the missing contract inputs and preserves the useful original attempt. It does not close a Kiro implementation task or change the full five-language release scope. No product edit, dependency or push.
