# R397 · Native partial receipt on refused reviewed check

- Written and executed: 2026-12-18 UTC, approximately 16:53–17:03
- Status: bounded producer prototype passed; feature gate remains revise
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#native-partial-producer-overlay)
- Hypothesis: [frozen protocol](uls-native-partial-overlay/protocol.md), following [R396](65-live-compact-partial-stop.md)
- Type: preregistered feasibility prototype

## Decision

A scratch native overlay can attach an explicitly partial `uls-shared-v2` receipt to the private verdict of a refused reviewed check. The complete adapted Python check, ordinary record and committed guard still passed. The refused candidate still failed its public test and ordinary record refused without a ledger. This establishes a narrow producer mechanism for the owner-selected partial-check-evidence contract, not complete ordinary publication or original-distribution qualification. The feature gate remains **revise**.

## Hypothesis and falsification

R396 showed the frozen producer wrote only a refusal verdict. R397 added a branch after run judging that binds generated base and step run receipts by SHA-256, carries the current attempt ID and source/test digests, and leaves missing calls, loaded artifacts, ordered effects, mutation, failed test and protected repair open. A missing or unbound partial object, accepted adverse record, changed complete path or exceeded budget would reject the branch. None occurred in the bounded run; the selected refused branch produced a private partial object.

## Frozen inputs and method

The [protocol](uls-native-partial-overlay/protocol.md), [setup log](uls-native-partial-overlay/setup.log), [overlay source](uls-native-partial-overlay/overlay.py), [native diff](uls-native-partial-overlay/overlay.diff), [run script](uls-native-partial-overlay/run_live.sh) and [manifest](uls-native-partial-overlay/evidence/manifest.json) pin the reconstruction from the R341 kit and R365 compact overlays. The kit review digest was `e141bdc0cd068706b784cb20c51b339ce537a5c7fa14f1aa887e8a4d939e77f8`. The offline binary digest was `76e89badce3cfa7f25a251a21db476f2ff7ee58fa971af5e112401448dbd5cba`. The session's complete commit was `684ad96`; the unresolved fault commit was `eb6b57d`. The latter changed a source comment while retaining the protected cursor fault. Inputs were the adapted Python fixture and pinned container; no production checkout source or dependency was changed.

## Evidence and results

The [build](uls-native-partial-overlay/build.log) passed. Focused [nextest](uls-native-partial-overlay/nextest.log) passed 17/17 with 232 skipped. The [complete check](uls-native-partial-overlay/complete.check.log), [record](uls-native-partial-overlay/complete.record.log) and [committed guard](uls-native-partial-overlay/complete.guard.log) passed. The [refused check](uls-native-partial-overlay/partial.check.log) exited 1 because the project's test failed. Its selected private verdict has public result `refused` and `partial` with schema `uls-shared-v2`, status `partial`, matching attempt ID `820bf977`, both source digests, a common test digest and ten explicit open obligations. Calls are null and references empty. There is no ordinary `evidence.json` for this refused run. The ordinary [record attempt](uls-native-partial-overlay/partial.record.log) refused and wrote no ledger.

The [read-time research verifier](uls-native-partial-overlay/verify.py) accepted the retained partial and refused changed step-run source, a mixed attempt and false completeness; [decisions](uls-native-partial-overlay/decisions.json) record their reasons. These were verifier controls, not three ordinary reader executions. Six archived v3 reader decisions were inspected for equality in [v3 inspection](uls-native-partial-overlay/v3-inspection.json), not rerun. The [session bundle](uls-native-partial-overlay/evidence/session.bundle), [private results](uls-native-partial-overlay/evidence/private.tar.xz) and [job logs](uls-native-partial-overlay/evidence/jobs.tar.xz) retain both branches and the failed test.

The [code count](uls-native-partial-overlay/cost.json) is 32 Rust lines added in `check.rs` and three added/one removed in `verdict.rs`, including the changed verdict constructor. The overlay introduced a new helper and changed the selected check caller in the scratch source. No existing product path was replaced, so this is not a whole replacement saving. The private partial is not itself digest-sealed by the verdict, and the complete ordinary record builder cannot consume it.

## Limits and next gate

This is an adapted fixture with a supplied observer, not a fresh original-distribution attempt. It has no R365 call references, independent ordered effects or protected repair. The read-time controls do not establish ordinary reader refusal on this exact producer output. The partial is private and the failed branch has no `evidence.json`; an ordinary check evidence contract still needs a defined inspectable surface and tamper binding. Five-language transfer and full replacement cost remain open. The next bounded integration should use the original-distribution paired attempt, challenge stale source, missing effects and mixed attempts through the ordinary reader, and measure changed callers and maintained apparatus before considering the design gate.

Peak disposable scratch was 1,282,480 KiB under the 4 GiB cap. After validated cleanup, disposable lesscode cache was 1,616,948 KiB, retained frozen binary 39,099,344 bytes, and home had 231 GiB free; shared `native/target` remained 11,485,932 KiB. The binary is retained at `/home/mc/.cache/lesscode/uls-native-partial-overlay-318-evidence/core` until design-gate review. No push.

## COBESY check

The private producer success, refused ordinary publication and unrun full transfer are separate results. No public completeness or safety claim is inferred from the research verifier.
