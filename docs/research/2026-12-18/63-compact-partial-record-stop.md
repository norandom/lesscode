# R394 · Compact partial record replay stopped at missing review state

- Written and executed: 2026-12-18 UTC, around 15:39–15:40
- Status: stopped before partial controls
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#compact-partial-record-replay)
- Hypothesis: [frozen protocol](uls-compact-partial-record/protocol.md), following [R365](34-compact-shared-receipt.md) and [R393](62-python-fail-prefix-pair.md)
- Type: preregistered

## Decision

The frozen R365 ordinary reader refused the reconstructed **complete baseline** with `missing active review, restore the reviewed policy and run step check`. The session Git bundle and private observation archive restored the committed repair revision, evidence, verdict and expected selection, but did not restore the active review state needed by `step record`. The predeclared stop condition fired. No partial observation, R393 candidate insertion, ledger-refusal control or v3 replay ran. The selected owner contract remains unverified in ordinary commands; the feature gate remains **revise**.

## Hypothesis and falsification

The selected complete-publication contract predicts a complete R365 fixture records and a consistently recomputed partial compact receipt does not. A baseline refusal makes the reader controls uninterpretable, regardless of the partial receipt shape. That happened before mutation.

## Frozen inputs and method

The [protocol](uls-compact-partial-record/protocol.md) pinned the R365 session bundle, private observation archive, evidence/verdict/expected files and frozen binary. The binary SHA-256 matched `3fa2a4024f6d4e35ab99f2da7bbc43beeb160c6c9f1595a35ec77e4919287bb4`. A disposable clone was reset to the archived publication revision `e681c57`; the private observation archive was extracted under `.git/lesscode`, and archived repair evidence and verdict were copied into the declared paths. The accepted ledger was removed from the disposable copy before the one ordinary `step record` baseline call. The [reconstruction record](uls-compact-partial-record/reconstruction.json) preserves input hashes, command result and unexecuted controls.

## Evidence and results

The baseline command exited 1 with `step trial: not recorded: missing active review, restore the reviewed policy and run step check`. The cloned committed tree and private archive contain the observation result but no restored active review record. R365's original control run used a broader live kit; the smaller archived session/private pair is insufficient for this replay. No `step check` ran, so the owner-selected partial check evidence behavior remains untested. The one correction allowance was not spent because the frozen protocol stopped on inability to reconstruct exact private state.

## Limits, cost and next gate

The trial added no product code and no adapter; no old code, caller or manual review was replaced. The inactive 836 KiB disposable copy was removed after validated location, owner, mount and process checks. Home had 232 GiB free; lesscode disposable cache and shared target were unchanged. A new protocol may include the active review artifact from an earlier archived kit and prove its identity before retrying the complete baseline; only then would partial controls be meaningful. Preserve the refusal and do not infer R365 reader behavior from its source alone. No production edit or push.

## COBESY check

The baseline failure and skipped controls are explicit. The positive R365 publication from its original live trial is not silently replayed by this smaller reconstruction.
