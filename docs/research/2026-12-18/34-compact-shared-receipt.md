# R365 · Compact shared receipt on the Python invocation path

- Written and executed: 2026-12-18 UTC
- Status: bounded compression prototype passed; whole replacement cost open
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#compact-shared-receipt)
- Hypothesis: [frozen protocol](uls-compact-receipt/protocol.md)
- Type: preregistered

## Decision

The existing Python invocation carried a compact `uls-shared-v2` record through check, ordinary record and committed guard. Four altered records were refused after their outer hashes were rebound, and six archived v3 reader decisions matched the prior binary. The evidence shrank from R364's 25,917 bytes to 14,535 bytes by referring to the existing call arrays and hashing their loaded and ordered effect values. It remains 2,596 bytes larger than v3 and removes no prior code, so a net replacement benefit is unproved. The full feature gate remains **revise**.

## Hypothesis and falsification

A shared record should identify source, tests, loaded artifacts and effects without duplicating complete call arrays. The real Python check, record and guard must accept it, four altered records must not write a ledger, six v3 reader decisions must remain unchanged, and the evidence must be smaller than R364. Any failure or growth to R364's size would reject the compression claim.

## Frozen inputs and method

The pinned R341 automatic-replay kit supplied the same adapted Python `relative_seek` responsibility and reviewed observer as R364. In a disposable native copy, the [overlay](uls-compact-receipt/compact.py) replaced R364's duplicated event arrays with JSON pointers to each side's two existing calls and SHA-256 digests of canonical JSON for loaded identities and ordered effects. The [native diff](uls-compact-receipt/invocation-compact.diff) includes validation that reconstructs the expected shared record, resolves each pointer in the checked observation and recomputes its digest. V3 dispatch remains unchanged. The source and test fields come from the actual checked worker receipts. No production checkout was edited.

## Evidence and results

The [live log](uls-compact-receipt/live-py.log) shows missing and ambiguous predecessor refusals, one repair check at exit 0, record and guard at exit 0, and fresh and stale publication refusals. The [compact evidence](uls-compact-receipt/evidence/repair.evidence.json) identifies selected run `a621f002…`, language Python, two source hashes per side, the test digest and two call references per side. Each reference has paths and digests for loaded artifacts and effects; status is `complete` and open obligations are empty. The [Git bundle](uls-compact-receipt/session.bundle) and [private history](uls-compact-receipt/private.tar.xz) preserve the tested run.

The [altered-record results](uls-compact-receipt/controls/results.json) show exit 1 and no ledger for a changed shared source hash, a missing ordered event, a mixed attempt and an unknown version. The control rebound outer evidence and verdict hashes. Restored evidence accepted. The [v3 matrix](uls-compact-receipt/v3-matrix.json) matches the pinned R341 binary in six clean and committed adverse reader decisions, including exact output. Focused [nextest](uls-compact-receipt/nextest.log) passed 17 tests.

## Limits and cost

The compact evidence is 14,535 bytes, 11,382 fewer than R364 v4 and 2,596 more than archived v3. Compared with the R341 invocation source, the scratch overlay added 50 and replaced 4 Rust lines across two files; R364 added 32 and replaced 4. The overlay and control scripts are research apparatus. No existing product code or manual review was removed, and no new dependency was added. The [binary hash](uls-compact-receipt/core.sha256) identifies the retained 39,086,480-byte frozen binary under `~/.cache/lesscode/uls-compact-receipt-283-evidence/core`. Scratch excluding that binary peaked at 1,323,696 KiB. No push.

The JSON digest uses the current serde_json serialization of `Value`; a published format needs a specified canonical byte encoding across reader versions. The trial used one adapted Python slice and supplied observer. Partial obligations are encoded but no actual partial result passed a reader. Original full-distribution selection, independent effect discovery, JavaScript, TypeScript, Java and Rust transfer, and a whole replacement cost remain open. Further work should connect the compact contract to reviewed full-distribution scopes, preserving negative controls, before judging whether it replaces existing code.

## COBESY check

The measured byte reduction, complete run, four tampered records, six old decisions and remaining cost and transfer limits are explicit. The claim is restricted to this Python path and exact pinned readers.
