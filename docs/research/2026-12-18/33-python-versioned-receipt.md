# R364 · Versioned shared receipt on the Python invocation path

- Written and executed: 2026-12-18 UTC
- Status: bounded Python invocation and reader prototype passed; cost and transfer open
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#python-versioned-receipt)
- Hypothesis: [frozen protocol and two apparatus corrections](uls-invocation-shared/protocol.md)
- Type: preregistered

## Decision

A scratch v4 producer derived a `uls-shared-v2` record from the checked Python worker receipts. The actual repair check passed, ordinary `step record` accepted it and committed `step guard` accepted it. Four altered records were refused after their outer evidence and selection hashes were rebound. Six archived v3 reader decisions matched the prior binary on exit and output. This passes a bounded producer and reader path for the adapted Python responsibility. The full feature gate remains **revise** because full-distribution selection, the other four languages, partial-obligation publication and replacement cost are open.

## Hypothesis and falsification

The existing Python invocation should produce a shared record containing the selected run, source and test identities, loaded artifacts and ordered effects. The reader should refuse changed source, missing effect, mixed attempt and unknown version without a ledger write, while preserving v3 decisions. A failed clean publication, accepted altered record, changed legacy outcome or absent worker evidence would stop the claim.

## Frozen inputs and method

The SHA-pinned R341 automatic-replay kit supplied the protected Python `relative_seek` history, reviewed policy, original reference and offline worker. The [v4 overlay](uls-invocation-shared/extend.py) modified only disposable native `invocation.rs` and its `observation.rs` call. Its [diffs](uls-invocation-shared/invocation-v4.diff) show 32 added and 4 replaced Rust lines across two files. The producer uses the existing checked worker rows: per-side source hashes, test digest, two loaded-identity maps, ordered events and calls, selected run and language. It emits `status: partial` with explicit open entries if a side lacks complete mutation or ordered effect/load evidence. The reader accepts v3 unchanged and reconstructs and requires an empty obligation set for v4 acceptance.

The first live attempt used the R341 routed kit on Python and stopped before execution at a reviewed observer hash mismatch. [Correction 1](uls-invocation-shared/protocol.md#apparatus-correction-1--2026-12-18-1315-utc) selected the kit pinned by the Python policy; the incorrect attempt is retained. The first legacy matrix changed a loose working evidence file; both guards correctly read committed bytes and accepted. [Correction 2](uls-invocation-shared/protocol.md#apparatus-correction-2--2026-12-18-1318-utc) committed the altered bytes in disposable copies before comparing readers. The production checkout was not edited.

## Evidence and results

The [live log](uls-invocation-shared/live-py-correct.log) records missing and ambiguous predecessor refusals, one repair check at exit 0, record at exit 0, guard at exit 0 and fresh and stale publication refusals. The [v4 evidence](uls-invocation-shared/evidence/repair.evidence.json) identifies the selected run `aacc8b02…`, language `python`, two source entries per side, one test digest, two calls per side, two loaded artifacts per call and 16 ordered events per call. Its status is `complete`, with `open: []`. The [verdict and selected attempt](uls-invocation-shared/evidence/repair.verdict.json) bind the same run. The [session bundle](uls-invocation-shared/session.bundle) and [private selection archive](uls-invocation-shared/private.tar.xz) preserve the tested history.

The [four altered-record results](uls-invocation-shared/controls/results.json) show exit 1 with no ledger for changed source, missing effect, mixed attempt and unknown version. The first three reported an inconsistent shared receipt; the unknown version reported a missing invocation. The control script rebound the outer evidence and verdict hashes for each case, so those refusals reached the v4 validator. Restoring the original bytes accepted again. The [v3 matrix](uls-invocation-shared/v3-matrix.json) compared the pinned R341 binary with the v4 binary: clean record and guard accepted, and committed changed evidence, missing evidence, changed verdict and changed source were refused by both with the same output. A loose working evidence change was accepted by both guards, which read the committed revision. The focused [nextest run](uls-invocation-shared/nextest.log) passed 17 tests.

## Limits and cost

The v4 evidence is 25,917 bytes versus 11,939 bytes for the archived v3 Python evidence, a 13,978-byte increase. The shared object duplicates calls and effects already in the invocation record. The overlay added 32 Rust lines and replaced 4; the 53-line Python overlay script, control scripts and retained receipts are research apparatus. No existing product code or manual review was removed, and no new dependency was added. The binary hash is [recorded](uls-invocation-shared/core.sha256); the frozen 39,082,672-byte scratch binary is retained at `~/.cache/lesscode/uls-invocation-shared-282-evidence/core`. Scratch excluding that binary peaked at 1,330,056 KiB. No push.

This path used an adapted, reviewed slice and a supplied observer. The shared record's loaded hashes still rely on the worker's assertion, and the control shows only one Python responsibility. The code has a partial-record branch, but this trial did not produce or validate an actual partial result. The next design revision should avoid duplicating event arrays and prove native scope and effect selection on original distributions before a full replacement claim. The five-language installed qualification, Java and Rust gaps, and separate owner phase approvals remain open.

## COBESY check

The prediction, the wrong-kit and loose-file failures, both corrections, clean path, adversarial records and unchanged v3 decisions are preserved. The claim is limited to the exact adapted Python case and reader versions tested.
