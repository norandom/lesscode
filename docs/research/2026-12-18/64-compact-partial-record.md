# R395 · Ordinary compact record withheld partial evidence

- Written and executed: 2026-12-18 UTC, around 15:41–15:43
- Status: bounded reader publication controls passed; partial check emission open
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#compact-partial-record-control)
- Hypothesis: [frozen protocol](uls-compact-partial-container/protocol.md), following [R394](63-compact-partial-record-stop.md)
- Type: preregistered

## Decision

Restoring R339's archived active review in the pinned container repaired R394's complete baseline replay. The frozen R365 ordinary `step record` accepted that complete fixture, refused a partial compact observation with no ledger, refused direct insertion of R393's separate partial candidate with no ledger, and accepted the restored complete fixture. This supports the owner-selected **complete publication** rule on one adapted Python reader fixture. It does not show `step check` emitting partial evidence, an original-distribution ordinary check, guard behavior in this run or a protected repair. The feature gate remains **revise**.

## Hypothesis and falsification

R394's missing review state arose from invoking a reader whose policy lives at `/kit/review.json` without the archived kit mount. With the reviewed policy restored, complete record acceptance must precede any partial-control interpretation. A baseline refusal, accepted partial or written ledger on a partial control would reject the claim.

## Frozen inputs and method

The [reconstruction record](uls-compact-partial-container/reconstruction.json) pins the R365 bundle, private observations and binary, the R339 `runlogs/current.json` review and its matching Python policy, publication revision `e681c57`, and the offline container image. The binary SHA-256 remained `3fa2a4024f6d4e35ab99f2da7bbc43beeb160c6c9f1595a35ec77e4919287bb4`. A disposable clone restored the evidence/verdict/expected selection and removed the prior accepted ledger. The first setup assertion used the R339 review map key `py`; it failed before any target command. The one correction changed it to `python`, and the policy digest matched the declaration. Ordinary commands ran in the pinned container with `/kit/review.json` mounted read-only and the frozen binary bound at `/trial/tools/core`.

## Evidence and results

The complete baseline `step record` exited 0 with `recorded as accepted`. The [control driver](uls-compact-partial-container/controls.py) then changed `obs.step.complete` to false and changed the already validated compact `shared` object only to `status=partial` and one `mutation-incomplete` obligation, rebinding outer evidence, verdict and expected digests. Ordinary `step record` exited 1 with `partial or inconsistent shared receipt` and no ledger. Direct insertion of [R393's partial candidate](uls-python-fail-prefix/evidence/candidate.json), also with outer digests rebound, exited 1 with the same message and no ledger; this confirms non-interoperability without presenting it as a valid R365 invocation. Restored complete evidence exited 0 and wrote the ledger. Exact [decisions](uls-compact-partial-container/decisions.json) are retained. R365's archived [six v3 reader decisions](uls-compact-receipt/v3-matrix.json) still match; this run inspected them but did not replay them.

## Limits, cost and next gate

The control driver is 2,755 bytes of research apparatus and removes no product code, prior reader, caller or manual review. The compact object's source, test, call references and effect/load digests were not changed in the consistent-partial control; the reader's combined error string does not independently distinguish partial status from an inconsistent object. The scratch fixture peaked at 868 KiB and was removed after validated ownership, location, mounts and inactive container. Home had 232 GiB free; lesscode disposable cache was 1,616,948 KiB and shared target 11,485,932 KiB. A next bounded run must use an actual `step check` producer to emit partial evidence from an incomplete real attempt, then refuse record and guard with stale, missing-effect and mixed-attempt controls. It must count kit reconstruction, adapters and all changed callers. No production edit or push.

## COBESY check

Complete acceptance, two partial refusals, ledger absence, restored acceptance and the untested check/guard boundary are separate results. The owner contract is supported only at the tested record reader.
