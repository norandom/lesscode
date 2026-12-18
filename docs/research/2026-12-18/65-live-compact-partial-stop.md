# R396 · Live compact partial check stopped before evidence

- Written and executed: 2026-12-18 UTC, around 15:45–15:50
- Status: complete ordinary path passed; partial check emission stopped
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#live-compact-partial-check)
- Hypothesis: [frozen protocol](uls-compact-live-partial/protocol.md), following [R395](64-compact-partial-record.md)
- Type: preregistered

## Decision

The frozen R365 producer and R339 kit reproduced an adapted Python **complete** `step check`, ordinary `record` and committed `guard`. A direct child of the protected cursor fault changed source bytes but left the fault unresolved. Its ordinary `step check` refused because the original test failed and wrote only a private refusal verdict, **no partial compact evidence**. The predeclared stop condition fired before record/guard and altered-record controls on that candidate. The owner-selected partial-check-evidence contract is not implemented by this frozen path. The full feature gate remains **revise**.

## Hypothesis and falsification

R395 showed the compact reader withholds partial records; this trial asked whether the ordinary producer emits a partial receipt when an adapted real Python check has unresolved behavior. The intended evidence was a versioned `shared` object with nonempty open obligations in the selected check result. If the check refused before emitting that object, the proposed contract would fail at the producer boundary. That happened.

## Frozen inputs and method

The [setup log](uls-compact-live-partial/setup.log) records the SHA-pinned archived kit reconstruction. The [manifest](uls-compact-live-partial/evidence/manifest.json) pins its review, observer, runner, frozen R365 binary and two disposable session commits. The kit review digest matched the R339 policy used in [R395](64-compact-partial-record.md). The [complete check command](uls-compact-live-partial/run_check.sh) ran on archived alternate repair `bc58c51` in the pinned offline container. The selected complete private evidence was `invocation-v4`, `shared.status=complete`, empty `open`, and both sides `complete=true`. Ordinary `step record` exited 0; a disposable commit `cd365eb` of its evidence, verdict and ledger passed committed `step guard`. A second branch started at protected fault `cb2539a` and committed only an appended comment in `more_itertools/more.py` as candidate `3469673`, leaving the cursor fault intact. Its check used the same declaration, kit, worker and binary.

## Evidence and results

The complete [check log](uls-compact-live-partial/check.stdout) ends `step trial: accepted`, followed by record `recorded as accepted` and guard `main: accepted`. The adverse [check log](uls-compact-live-partial/partial.stdout) reports `step trial: refused` because the project's tests did not pass on the step. Its private expected selection has `status=refused`, a public output difference in the handoff and a result directory containing `verdict.json` only. The [archived private results](uls-compact-live-partial/evidence/private.tar.xz), [job logs](uls-compact-live-partial/evidence/jobs.tar.xz) and complete [Git bundle](uls-compact-live-partial/evidence/session.bundle) retain both branches and the failed test. The [manifest](uls-compact-live-partial/evidence/manifest.json) states `partial_evidence_exists=false`. The selected partial receipt, record/guard refusal, changed-source/missing-effect/mixed-attempt/false-complete controls and fresh v3 replay were unexecuted under the stop rule. R365's archived six v3 reader decisions remain separate evidence.

## Limits, cost and next gate

This trial used the existing frozen binary and reconstructed kit; no product file, dependency or caller changed. Peak disposable output was 892,860 KiB, removed after validating owner, location, mounts and inactive commands. Retained evidence is 224 KiB. Home had 232 GiB free; lesscode disposable cache returned to 1,616,948 KiB and shared target stayed 11,485,932 KiB. The first cleanup assertion matched its own shell command, so cleanup was retried with active-container/core checks and succeeded; no experimental command was rerun. A new bounded native overlay would have to persist a checked partial receipt before a failed test discards it, and retain the refusal verdict, current source/test identity and missing effects as open obligations. That overlay needs adversarial rebindings and whole replacement cost before any gate review. No production edit or push.

## COBESY check

The complete path and the absent partial evidence are separate results. No reader refusal from R395 is attributed to a partial receipt this producer never wrote.
