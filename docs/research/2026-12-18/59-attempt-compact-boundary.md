# R390 · Original Python attempt at the compact receipt boundary

- Written and executed: 2026-12-18 UTC, around 15:21
- Status: partial input bridge passed; ordinary publication remains unavailable
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#attempt-to-compact-boundary)
- Hypothesis: [frozen protocol](uls-attempt-compact-bridge/protocol.md), following [R385](54-python-attempt-reader.md) and [R365](34-compact-shared-receipt.md)
- Type: preregistered

## Decision

The saved R385 original-distribution Python attempt can be carried into an explicitly partial R365-shaped **candidate** without inventing a repaired side. Four altered-record controls were refused. It cannot be passed to the ordinary R365 reader: that reader reconstructs a two-sided receipt from checked invocation observations and requires `complete` with no open obligations. The candidate is an input boundary, not a valid `step check`, `record` or `guard` receipt. The feature gate remains **revise**.

## Hypothesis and falsification

The selected compact shape should preserve real attempt identity and known gaps while refusing publication. An accepted changed attempt/source/frame or false-complete claim, or a fabricated step side, would reject the bridge. A partial candidate passing the existing R365 ordinary reader would contradict the inspected validator and require investigation.

## Frozen inputs and method

The [research-only adapter](uls-attempt-compact-bridge/bridge.py) read the archived R385 record, manifest, native and worker JSON, and decompressed test log, plus the archived R365 compact receipt. It checked the attempt ID across record/manifest/worker, artifact digests, snapshot, source/test hashes against the native inventory and worker, exact native proposals and executed calls, worker root/PID/container, one passed test, native incompleteness and open obligations. It emitted [candidate.json](uls-attempt-compact-bridge/candidate.json) with a base source identity and a null step; missing ordered effects, loaded artifact digests, test digest, repaired step and protected repair remain open. It compared the candidate's top-level and side names against the R365 archive. The first command used `python` and failed because only `python3` is installed; the `python3` run passed. One apparatus correction added exact native-proposal, target-frame and log assertions; its rerun also passed.

## Evidence and results

The adapter reported `status=partial`, six explicit open obligations and four refusals. [Decisions](uls-attempt-compact-bridge/decisions.json) record changed attempt ID, changed source digest, removed executed frame and false completion. No second side or reference digest was fabricated. The [R365 validator source](uls-compact-receipt/invocation-compact.diff) requires `obs["shared"] == made`, `made["status"] == "complete"`, empty `open`, two call references per side and resolved loaded/effect hashes. R385 has only a single current attempt and five worker frames, with no checked repaired side, no ordered effect stream and no R365 call arrays. The existing ordinary reader therefore cannot publish this candidate, independently of its schema marker. Earlier six v3 reader decisions are preserved by R365; they were not rerun here.

## Limits, cost and next gate

The 5,113-byte adapter adds research apparatus and removes no product code, caller or manual review. This run rechecked archived artifact integrity, not the original present tree; R385's prior present-tree verification is separate evidence. It did not invoke the ordinary reader or perform a fresh original-distribution test. A next integration prototype must make the native and worker observations part of one checked base/step invocation, supply independently observed ordered effects and loaded identities, retain incomplete obligations until resolved, and measure replacement cost. This boundary result does not qualify Python or the other four languages.

## COBESY check

The partial result, four negative controls, archived-input limit, exact reader refusal condition and absent replacement benefit are visible. The same schema marker is not treated as interoperability.
