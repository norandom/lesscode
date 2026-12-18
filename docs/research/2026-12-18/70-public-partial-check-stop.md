# R401 · Public partial check evidence, reader proof stopped

- Written and executed: 2026-12-18 UTC, around 17:08–17:13
- Status: adapted Python producer passed; reader proof stopped
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#public-partial-check-evidence)
- Hypothesis: [frozen protocol](uls-public-partial-overlay/protocol.md), following [R397](66-native-partial-overlay.md)
- Type: preregistered feasibility prototype

## Decision

A six-line scratch native overlay made a refused reviewed `step check` write a versioned **partial** object to its declared `evidence.json`. The public object exactly matched the private refusal verdict's partial object and both generated run receipt source/test digests. The same binary still accepted the adapted Python complete check, record and committed guard. The refused check exited 1, and its ordinary record call exited 1 without a ledger file. That record message was `there is no verdict; run step check`; it did **not** evaluate the partial object's status. The read-time ledger-hash verification script assumed a ledger file existed, failed before comparison, and exhausted the trial's one apparatus correction. Stop the reader claim here. The feature gate remains **revise**.

## Hypothesis, frozen inputs and method

R397's private partial was inspectable only inside selected private results. The [protocol](uls-public-partial-overlay/protocol.md) froze the R341 reviewed kit, R365 compact path, R397 overlay, one complete and one refused Python branch, ordinary publication calls and stop conditions. The first [setup](uls-public-partial-overlay/setup.sh) reconstructed the pinned source/kit but stopped at missing `K` for `uls-automatic/wire.py` before build or project execution. The dated protocol amendment and [failure note](uls-public-partial-overlay/setup-failure.log) record the sole correction. [Resumed setup](uls-public-partial-overlay/resume_setup.sh) applied the existing overlays and the [six-line public writer](uls-public-partial-overlay/overlay.py), then built in the pinned offline container. The [binary digest](uls-public-partial-overlay/core.sha256) was `5d449b6f93cba7c5833a6ee734a5e6f5bb5b81f7822a9a82c88067238498fefb`. No production checkout source or dependency changed.

## Evidence and results

The [build](uls-public-partial-overlay/build.log) passed and focused [nextest](uls-public-partial-overlay/test.log) passed 17/17 with 232 skipped. The [complete check](uls-public-partial-overlay/complete.check.log), [record](uls-public-partial-overlay/complete.record.log) and [guard](uls-public-partial-overlay/complete.guard.log) passed. The unresolved cursor fault's [check](uls-public-partial-overlay/partial.check.log) refused after its project test failed. The [public partial evidence](uls-public-partial-overlay/evidence/partial.evidence.json) has `receipt=step-partial-evidence-v1`, `status=partial`, the selected run `ef812a5c…`, both sides and ten open obligations. The [read-time verifier](uls-public-partial-overlay/verify.py) matched it to the private verdict and both generated receipts; its [result](uls-public-partial-overlay/verification.json) retains those facts. Calls remain null and references empty.

The [partial record](uls-public-partial-overlay/partial.record.log) exited [1](uls-public-partial-overlay/partial.record.exit) with `there is no verdict; run step check`. The branch had no ledger file before the record attempt, as the failed pre-hash read shows, and none after, as the [manifest](uls-public-partial-overlay/evidence/manifest.json) records. The failed hash comparison itself was not rerun. This is a refusal control, but **not** a status-specific partial reader control; the reader stopped earlier. No refused-branch guard was run. Six archived v3 decisions were inspected from R365, not rerun here. The [session bundle](uls-public-partial-overlay/evidence/session.bundle), [private results](uls-public-partial-overlay/evidence/private.tar.xz), [job logs](uls-public-partial-overlay/evidence/jobs.tar.xz) and public evidence retain the trial.

## Cost, limits and next gate

The [delta](uls-public-partial-overlay/public.diff) adds six lines in `check.rs` beyond R397, changes one check caller and adds no helper or dependency. R397 itself added 35 lines and removed one across `check.rs` and `verdict.rs`; neither overlay removes prior product code, so net replacement benefit is unmeasured. The public file is not independently digest-sealed, and the ordinary reader did not check its status on this refused attempt. Original-distribution selection, independently observed ordered effects, protected repair, other languages and whole replacement cost remain open. A next bounded C-group decision must specify how a refused check's public evidence is tied to the selected private verdict and how the ordinary reader rejects partial status after reaching that field, while preserving complete publication and earlier reader decisions. It must not infer that a fresh Python capture is needed from this adapted trial.

Peak disposable scratch was 1,282,448 KiB under the 4 GiB cap. It was removed after validated owner, path, mount and inactive-process checks. The new frozen binary (39,102,800 bytes) is retained at `/home/mc/.cache/lesscode/uls-public-partial-324-evidence/core` until design-gate review. With it and R397's binary retained, cache total is 1,693,328 KiB; disposable lesscode cache remains 1,616,948 KiB. Home has about 232 GiB free; shared `native/target` remains 11,485,932 KiB. No push.

## COBESY check

The public producer success, earlier reader refusal, failed verification script and unproven status-specific reader behavior are reported separately. No production acceptance or language qualification follows.
